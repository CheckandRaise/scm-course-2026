import {renderGrading} from './grading.js?v=grading-20261029';
const escapeHtml=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const number=n=>String(n).padStart(2,'0');
export function renderFinalPage(data,grading){
 const topics=data.topics;
 return `<div class="final-heading"><div><div class="eyebrow">THE FINAL PROJECT · 2026</div><h1>七个问题，七种供应链视角。</h1><p>${escapeHtml(data.intro)}</p></div><div class="final-top-actions"><div class="final-heading-count"><strong>07</strong><span>研究话题<br>7 组 · 28 位同学</span></div><a class="final-grading-link" href="#final/grading">评分标准 <strong>100分</strong> ↘</a></div></div>
 <section class="final-gallery" aria-label="七个期末作业话题与小组成员"><div class="final-slices">${topics.map(topic=>`<article class="final-slice"><img class="final-topic-image" src="${escapeHtml(topic.image)}" alt="" loading="${topic.id<3?'eager':'lazy'}"><div class="final-slice-shade"></div><div class="final-slice-content"><span class="final-topic-number">${number(topic.id)}</span><div class="final-title-area"><h2>${escapeHtml(topic.title)}</h2></div><div class="final-slice-bottom"><p class="final-topic-subtitle">${escapeHtml(topic.subtitle)}</p><span class="final-members-label">小组成员</span><ul class="final-members">${topic.members.map(name=>`<li>${escapeHtml(name)}</li>`).join('')}</ul><span class="final-topic-action">查看话题 <span>↗</span></span></div></div><button class="final-topic-open" data-final-topic="${topic.id}" aria-label="查看话题${topic.id}：${escapeHtml(topic.title)}；成员：${escapeHtml(topic.members.join('、'))}"></button></article>`).join('')}</div></section>
 <div class="final-gallery-caption"><span class="final-swipe-hint">左右滑动，查看全部 7 个话题</span><span>点击任一话题查看调查方向 · 背景图为 AI 情境示意</span></div>
 <section class="final-delivery" aria-labelledby="finalDeliveryTitle"><div class="section-header"><h2 id="finalDeliveryTitle">选择你的展示方式<small>CHOOSE ONE FORMAT</small></h2><span class="final-equal">二选一 · 相同评价标准</span></div><div class="final-delivery-grid">${data.delivery.map((delivery,i)=>`<article class="final-delivery-card"><span class="final-format-number">0${i+1}</span><div><h3>${escapeHtml(delivery.title)}</h3><strong>${escapeHtml(delivery.duration)}</strong><p>${escapeHtml(delivery.text)}</p></div></article>`).join('')}</div></section>
 ${renderGrading(grading)}
 <section class="final-requirements" aria-labelledby="finalRequirementsTitle"><div class="section-header"><h2 id="finalRequirementsTitle">把问题讲清楚，把结论讲扎实<small>PROJECT BRIEF</small></h2></div><div class="final-requirement-grid">${data.requirements.map((requirement,i)=>`<article><span>${number(i+1)}</span><h3>${escapeHtml(requirement.title)}</h3><p>${escapeHtml(requirement.text)}</p></article>`).join('')}</div><div class="final-notes"><h3>提交说明</h3><ul>${data.notes.map(note=>`<li>${escapeHtml(note)}</li>`).join('')}</ul></div></section><dialog id="finalTopicDialog" class="final-topic-dialog" aria-labelledby="finalDialogTitle"></dialog>`;
}
export function bindFinalPage(data){
 const dialog=document.getElementById('finalTopicDialog');
 document.querySelectorAll('[data-final-topic]').forEach(button=>button.addEventListener('click',()=>{
  const topic=data.topics.find(item=>item.id===Number(button.dataset.finalTopic));
  if(!topic)return;
  dialog.innerHTML=`<div class="final-dialog-layout"><div class="final-dialog-image"><img src="${escapeHtml(topic.image)}" alt="话题${topic.id}的AI情境示意背景"><span>TOPIC ${number(topic.id)}</span></div><div class="final-dialog-copy"><button class="final-dialog-close" aria-label="关闭话题详情">×</button><div class="eyebrow">${escapeHtml(topic.eyebrow)}</div><h2 id="finalDialogTitle">${escapeHtml(topic.title)}</h2><p class="final-dialog-subtitle">${escapeHtml(topic.subtitle)}</p><div class="final-dialog-rule"></div><h3>调查切入点与参考案例</h3><p class="final-dialog-prompt">${escapeHtml(topic.prompt)}</p><h3>本组成员</h3><ul class="final-dialog-members">${topic.members.map(name=>`<li>${escapeHtml(name)}</li>`).join('')}</ul><p class="final-dialog-note">从本话题下聚焦一家企业、一种产品或一段供应链，提出一个明确的问题。参考企业与案例并非指定选题。</p></div></div>`;
  dialog.querySelector('.final-dialog-close').onclick=()=>dialog.close();
  dialog.showModal();
 }));
 dialog.addEventListener('click',event=>{if(event.target===dialog)dialog.close()});
}
