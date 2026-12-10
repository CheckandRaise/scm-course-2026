# 供应链管理课程网站

[GitHub Pages 网站](https://checkandraise.github.io/scm-course-2026/) · [原课程网站](https://scm-course-yin-2026.silly-lime-1689.chatgpt.site/)

仓库保存网页界面、Python 构建脚本和 SHA256 文件清单，不提交课件媒体、包含学生分组姓名的 JSON 正文或原始 PDF/PPTX。

向 `main` 推送或手动运行 **Publish course website**，脚本会从原课程网站下载并校验内容，在忽略提交的 `_site/` 中生成完整网页，再由官方 Pages actions 部署。成功后自动删除本次上传的 Pages artifact，已发布网站继续运行；删除失败会明确报错。异常情况下 artifact 最多保留一天。

网页使用相对路径及 hash 路由，例如 [第13周课件](https://checkandraise.github.io/scm-course-2026/#read/13/34)。阅读进度、草稿和游戏记录保存在访问者自己的浏览器。

本地验证（Python 3.10+，无第三方依赖）：

```sh
python3 build.py --source-dir /absolute/path/to/original/dist
python3 -m http.server --directory _site 8000
```

省略 `--source-dir` 会在线下载；本地来源必须是与清单匹配、未改写 JSON 路径的原始发布目录。更新课程内容时同步更新清单；文件不匹配时构建会停止。不要将 `_site/` 或下载内容加入版本控制。
