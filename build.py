#!/usr/bin/env python3
"""Build the course site without storing course content in this source repository."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urljoin, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / '_site'
DATA_FILES = {'course.json', 'assignments.json', 'games.json', 'final.json',
              'grading.json', 'assets/slides/manifest.json'}
MEDIA_SUFFIXES = {'.webp', '.png', '.jpg', '.jpeg', '.svg', '.gif', '.avif'}


def read_manifest() -> tuple[str, list[dict]]:
    manifest = json.loads((ROOT / 'content-manifest.json').read_text(encoding='utf-8'))
    if manifest.get('version') != 1:
        raise ValueError('Unsupported content manifest version')
    base_url = manifest['sourceBaseURL']
    if urlparse(base_url).scheme != 'https' or not base_url.endswith('/'):
        raise ValueError('Content origin must be an HTTPS directory URL')
    seen = set()
    records = manifest['files']
    if not isinstance(records, list) or not records:
        raise ValueError('The content manifest is empty')
    for item in records:
        path = item['path']
        parsed = PurePosixPath(path)
        if (not isinstance(path, str) or parsed.is_absolute() or '\\' in path
                or '..' in parsed.parts or parsed.as_posix() != path
                or path in seen):
            raise ValueError(f'Invalid or duplicate content path: {path}')
        allowed = path in DATA_FILES or (
            path.startswith('assets/') and parsed.suffix.lower() in MEDIA_SUFFIXES)
        if not allowed:
            raise ValueError(f'Content type is not permitted: {path}')
        digest = item['sha256']
        if (not isinstance(digest, str) or len(digest) != 64
                or any(c not in '0123456789abcdef' for c in digest)
                or not isinstance(item['bytes'], int) or item['bytes'] < 0):
            raise ValueError(f'Invalid content checksum or size: {path}')
        seen.add(path)
    if not DATA_FILES.issubset(seen):
        raise ValueError('The manifest is missing required course data files')
    return base_url, records


def relative_urls(value):
    """Convert origin-root URLs in original JSON to document-relative URLs."""
    if isinstance(value, str):
        return '.' + value if value.startswith('/') and not value.startswith('//') else value
    if isinstance(value, list):
        return [relative_urls(item) for item in value]
    if isinstance(value, dict):
        return {key: relative_urls(item) for key, item in value.items()}
    return value


def verify(item: dict, data: bytes) -> None:
    if len(data) != item['bytes'] or hashlib.sha256(data).hexdigest() != item['sha256']:
        raise ValueError(f"Content verification failed: {item['path']}; the origin must match this manifest")


def download(item: dict, base_url: str, timeout: float, attempts: int) -> bytes:
    url = urljoin(base_url, quote(item['path'], safe='/'))
    for attempt in range(1, attempts + 1):
        try:
            request = Request(url, headers={'User-Agent': 'SCM-Course-Pages-Builder/1.0',
                                            'Accept-Encoding': 'identity'})
            with urlopen(request, timeout=timeout) as response:
                if response.status != 200:
                    raise OSError(f'Unexpected HTTP status: {response.status}')
                data = response.read(item['bytes'] + 1)
            verify(item, data)
            return data
        except HTTPError as error:
            if error.code not in {408, 429} and not 500 <= error.code <= 599:
                raise RuntimeError(f"Cannot fetch {item['path']}: HTTP {error.code}") from error
            failure = error
        except (URLError, TimeoutError, OSError, ValueError) as error:
            failure = error
        if attempt == attempts:
            raise RuntimeError(f"Cannot fetch verified content {item['path']} after {attempts} attempts") from failure
        time.sleep(min(2 ** (attempt - 1), 8))
    raise AssertionError('Unreachable')


def build(source_dir: Path | None, workers: int, timeout: float, attempts: int) -> None:
    base_url, records = read_manifest()
    frontend = ROOT / 'frontend'
    if not (frontend / 'index.html').is_file():
        raise ValueError('The frontend entry point is missing')
    if OUTPUT.is_symlink():
        raise ValueError('Refusing to overwrite a symlink at _site')
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()
    try:
        for source in frontend.rglob('*'):
            if source.is_file():
                if source.is_symlink() or source.suffix not in {'.html', '.css', '.js', '.svg'}:
                    raise ValueError(f'Unexpected frontend file: {source.relative_to(frontend)}')
                destination = OUTPUT / source.relative_to(frontend)
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)
        (OUTPUT / '.nojekyll').touch()

        def materialize(item: dict) -> int:
            if source_dir is not None:
                data = (source_dir / item['path']).read_bytes()
                verify(item, data)
            else:
                data = download(item, base_url, timeout, attempts)
            # Check original bytes first; only the generated site gets rewritten JSON.
            if item['path'].endswith('.json'):
                data = (json.dumps(relative_urls(json.loads(data)), ensure_ascii=False,
                                   indent=2) + '\n').encode('utf-8')
            destination = OUTPUT / item['path']
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            return item['bytes']

        total = 0
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(materialize, item) for item in records]
            try:
                for count, future in enumerate(as_completed(futures), 1):
                    total += future.result()
                    if count % 100 == 0 or count == len(records):
                        print(f'Verified {count}/{len(records)} content files', flush=True)
            except Exception:
                for future in futures:
                    future.cancel()
                raise
        print(f'Built _site: {len(records)} verified content files, {total:,} source bytes; '
              'course data and media remain outside the tracked source tree.')
    except Exception:
        if OUTPUT.exists():
            shutil.rmtree(OUTPUT)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir', type=Path,
                        help='Read original, unmodified published dist files locally instead of downloading')
    parser.add_argument('--workers', type=int, default=6, choices=range(1, 9), metavar='1-8')
    parser.add_argument('--timeout', type=float, default=45)
    parser.add_argument('--attempts', type=int, default=3, choices=range(1, 6), metavar='1-5')
    args = parser.parse_args()
    if args.timeout <= 0 or args.timeout > 120:
        parser.error('--timeout must be between 0 and 120 seconds')
    source = args.source_dir.resolve() if args.source_dir else None
    try:
        build(source, args.workers, args.timeout, args.attempts)
    except Exception as error:
        print(f'Build failed: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
