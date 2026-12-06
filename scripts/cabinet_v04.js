
{
'use strict';
const S=JSON.parse(document.getElementById('srv').textContent);
const C=JSON.parse(document.getElementById('case').textContent);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=iso=>{const d=new Date(iso);return isNaN(d)?'':d.toLocaleString('ru-RU',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'});};
const $=id=>document.getElementById(id);
const categories=S.categories;
const manager=S.kind==='manager';
const base='/api/cabinet/project/'+encodeURIComponent(S.project_id)+'/questions';
const KP='nocvela.cabinet.v04:';
const mine=KP+encodeURIComponent(S.tenant)+':'+S.user+':'+encodeURIComponent(S.project_id)+':';
const accountPrefix=KP+encodeURIComponent(S.tenant)+':'+S.user+':';
let storageOK=true,questions=S.questions,editing=null,feedback='',busy=false;
// Чужие черновики (другой аккаунт/организация на этом браузере) не показываются и удаляются.
try{Object.keys(localStorage).filter(k=>k.startsWith(KP)&&!k.startsWith(accountPrefix)).forEach(k=>localStorage.removeItem(k));}catch{storageOK=false;}
const dkey=id=>mine+id;
function getDraft(id){try{const r=localStorage.getItem(dkey(id));if(r===null)return null;const d=JSON.parse(r);return d&&['answer','url','label'].every(k=>typeof d[k]==='string')?d:null;}catch{return null;}}
function setDraft(id,d){try{localStorage.setItem(dkey(id),JSON.stringify(d));storageOK=true;}catch{storageOK=false;}}
function clearDraft(id){try{localStorage.removeItem(dkey(id));}catch{}}
function clearAccountDrafts(){try{Object.keys(localStorage).filter(k=>k.startsWith(accountPrefix)).forEach(k=>localStorage.removeItem(k));}catch{}}
async function api(path,body){
 try{
  const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':S.csrf},body:JSON.stringify(body)});
  let j={};try{j=await r.json();}catch{}
  return {ok:r.ok,status:r.status,json:j};
 }catch{return {ok:false,status:0,json:{error:'Нет связи с сервером. Черновик сохранён в этом браузере; повторите отправку.'}};}
}
function put(card){const i=questions.findIndex(q=>q.id===card.id);if(i>=0)questions[i]=card;else questions.push(card);}
async function act(qid,action,body,okMsg){
 if(busy)return;busy=true;
 const q=questions.find(x=>x.id===qid);
 const r=await api(base+'/'+qid+'/'+action,{...body,expected_version:q.version});
 busy=false;
 if(r.ok){put(r.json.question);if(action==='answer'){clearDraft(qid);editing=null;}feedback=okMsg;}
 else if(r.status===409&&r.json.question){put(r.json.question);feedback='Вопрос уже изменён. Показана актуальная версия; ваш черновик сохранён, действие не повторено. Проверьте и отправьте снова.';}
 else feedback=(r.json&&r.json.error)||('Ошибка '+r.status+'. Черновик сохранён.');
 render();
}
const statusText={waiting:'Ждёт ответа основателя',review:'На проверке у фонда',closed:'Принято / закрыто'};
const catAnchor=c=>c==='Общий вопрос'?'f-s':'fact-'+categories.indexOf(c);
function render(){
 const waiting=questions.filter(q=>q.status==='waiting');
 const review=questions.filter(q=>q.status==='review');
 const clarify=waiting.filter(q=>q.return_note).length;
 const n=manager?review.length:waiting.length;
 let title,info,owner;
 if(waiting.length&&review.length){
  owner='Обе стороны';
  title=manager?'Проверить переданные ответы':'Ответить на открытые вопросы';
  info=`Основатель: ${waiting.length} в ожидании ответа (из них уточнений: ${clarify}). Менеджер: ${review.length} на проверке.`;
 }else if(waiting.length){
  owner='Основатель';
  title=manager?'Ожидаем ответы основателя':clarify?'Ответить на вопросы и уточнения':'Ответить на вопросы менеджера';
  info=`В ожидании ответа: ${waiting.length}. Из них уточнений: ${clarify}.`;
 }else if(review.length){
  owner='Инвест-менеджер';
  title=manager?'Проверить ответы':'Ожидаем проверки менеджера';
  info=`На проверке у фонда: ${review.length}.`;
 }else{
  owner='Инвест-менеджер';
  title=manager?'Определить дальнейший шаг':'Ожидаем дальнейший шаг менеджера';
  info=questions.length?'Все вопросы закрыты.':'Вопросов пока нет.';
 }
 $('next').innerHTML=`<div class="when">${esc(owner)}<small>Текущее действие · тестовая среда</small></div><div><div class="lab">Следующий шаг</div><h3>${esc(title)}</h3><div style="font-size:14px;color:#53607e">${esc(info)} Инвестиционный этап не изменён.</div></div><a class="btn p" href="#q-s">К вопросам</a>`;
 $('q-notice').innerHTML=`<div><b>${manager?'Ответы на проверке':'Требуют вашего ответа'}: <span id="q-count">${n}</span></b><div style="font-size:13px;color:#d2daf0">${manager?'Рассмотрите ответы и доказательства.':'Ответьте прямо в карточке вопроса.'}</div></div>`;
 $('q-hint').textContent=(manager?'Создавайте вопросы, проверяйте ответы.':'Ответьте на вопрос, при необходимости добавьте ссылку на документ.')+' Только вымышленные данные.';
 const keepNew=$('q-text')?{t:$('q-text').value,c:$('q-category').value,d:$('q-due').value}:null;
 $('q-compose').innerHTML=manager?`<form id="new-question"><h3>Задать вопрос</h3><label for="q-category">Привязка к разделу</label><select id="q-category">${categories.map(c=>`<option>${esc(c)}</option>`).join('')}</select><label for="q-text">Вопрос</label><textarea id="q-text" required maxlength="2000" placeholder="Что нужно уточнить?"></textarea><label for="q-due">Срок ответа (необязательно)</label><input id="q-due" type="date"><button class="btn p" type="submit">Добавить вопрос</button><div class="error" id="q-new-error" role="alert"></div></form>`:'';
 if(keepNew&&$('q-text')){$('q-text').value=keepNew.t;$('q-category').value=keepNew.c;$('q-due').value=keepNew.d;}
 $('qs').innerHTML=questions.length?questions.map(q=>{
  const id='Q'+q.id,dr=getDraft(q.id);
  const form=!manager&&(q.status==='waiting'||(q.status==='review'&&editing===q.id));
  const due=q.due?` · Срок: ${esc(q.due.split('-').reverse().join('.'))}`:'';
  const stale=dr&&dr.base!==undefined&&dr.base!==q.version?'<div class="sample-note">Черновик создан для более ранней версии вопроса; проверьте его перед отправкой.</div>':'';
  const body=`<div class="statusline"><span class="st ${q.status==='waiting'?'wait':q.status==='review'?'review':'ok'}">${esc(statusText[q.status])}</span><a class="context" href="#${catAnchor(q.category)}">${esc(q.category)}</a></div><h3>${esc(q.text)}</h3><div class="meta">${esc(id)} · ${esc(fmt(q.created))}${due}</div>${q.status!=='closed'&&q.return_note?`<div class="answer"><b>Уточнение менеджера:</b> ${esc(q.return_note)}</div>`:''}${form?`<form data-answer="${q.id}"><label for="a-${q.id}">Ваш ответ</label><textarea id="a-${q.id}" name="answer" required maxlength="5000" placeholder="Ответьте по существу">${esc(dr?dr.answer:q.answer)}</textarea><label for="l-${q.id}">Название доказательства (необязательно)</label><input id="l-${q.id}" name="label" maxlength="200" placeholder="Например: протокол испытаний" value="${esc(dr?dr.label:q.label)}"><label for="u-${q.id}">Ссылка HTTPS (необязательно)</label><input id="u-${q.id}" name="url" type="url" maxlength="2000" placeholder="https://example.com/report.pdf" value="${esc(dr?dr.url:q.url)}"><div class="sample-note">Не загружает файлы и не проверяет достоверность документа. Черновик хранится в этом браузере (на общем компьютере приватность не гарантируется).</div>${stale}<button class="btn p" type="submit">Передать ответ</button><div class="error" role="alert"></div></form>`:q.answer?`<div class="answer">${esc(q.answer)}${q.url?`<div><a href="${esc(q.url)}" target="_blank" rel="noopener noreferrer">${esc(q.label||'Ссылка на доказательство')}</a> <span class="sample-note">(не проверено)</span></div>`:''}</div>`:''}${q.status==='review'?(manager?`<div class="row"><button type="button" class="btn p" data-accept="${q.id}">Принять ответ</button><button type="button" class="btn" data-return="${q.id}">Запросить уточнение</button></div><form data-return-form="${q.id}" hidden><label for="r-${q.id}">Что уточнить?</label><textarea id="r-${q.id}" name="note" required maxlength="2000"></textarea><button type="submit" class="btn">Вернуть на уточнение</button><div class="error" role="alert"></div></form>`:editing===q.id?'':`<div class="row"><button class="btn" type="button" data-edit="${q.id}">${dr?'Продолжить редактирование черновика':'Редактировать ответ'}</button></div>`):''}`;
  return `<article class="q" data-id="${q.id}" data-status="${esc(q.status)}" data-version="${q.version}">${q.status==='closed'?`<details><summary>${esc(q.text)} · Принято</summary>${body}</details>`:body}</article>`;
 }).join(''):'<p class="empty">Вопросов пока нет.</p>';
 const attached=questions.filter(q=>q.answer&&q.url);
 $('docs').innerHTML=[...C.docs.map(([n,d])=>`<div class="doc"><div>${esc(n)}</div><span class="st${d?' ok':''}">${d?esc(d):'Пример'}</span></div>`),...attached.map(q=>`<div class="doc attached-doc" data-question="${q.id}"><div><a href="${esc(q.url)}" target="_blank" rel="noopener noreferrer">${esc(q.label||'Ссылка на доказательство')}</a><div class="sample-note">Q${q.id} · ${esc(q.category)} · документ не проверен</div></div><span class="st ${q.status==='closed'?'ok':q.status==='review'?'review':'wait'}">${q.status==='closed'?'Ответ принят':q.status==='review'?'На проверке':'На уточнении'}</span></div>`)].join('');
 $('q-feedback').textContent=feedback+(storageOK?'':' · Хранилище браузера недоступно: черновики только до перезагрузки.');
 const compose=$('new-question');
 if(compose)compose.addEventListener('submit',async e=>{e.preventDefault();if(busy)return;const text=$('q-text').value.trim();if(!text){$('q-new-error').textContent='Введите вопрос.';return;}busy=true;const r=await api(base,{text,category:$('q-category').value,due:$('q-due').value});busy=false;if(r.ok){put(r.json.question);feedback='Вопрос добавлен.';render();}else{$('q-new-error').textContent=(r.json&&r.json.error)||'Ошибка '+r.status;}});
 document.querySelectorAll('[data-answer]').forEach(form=>{
  const qid=Number(form.dataset.answer);
  form.addEventListener('submit',e=>{e.preventDefault();const f=new FormData(form);const answer=String(f.get('answer')).trim(),url=String(f.get('url')).trim(),label=String(f.get('label')).trim();const err=form.querySelector('.error');if(!answer){err.textContent='Введите ответ.';return;}if(url&&!/^https:\/\//i.test(url)){err.textContent='Укажите действительную HTTPS-ссылку.';return;}if(label&&!url){err.textContent='Добавьте ссылку или уберите название.';return;}act(qid,'answer',{answer,url,label},'Ответ передан менеджеру на проверку.');});
  form.addEventListener('input',()=>{const f=new FormData(form);const q=questions.find(x=>x.id===qid);setDraft(qid,{base:q.version,answer:String(f.get('answer')??''),url:String(f.get('url')??''),label:String(f.get('label')??'')});$('q-feedback').textContent=storageOK?'Черновик сохранён в этом браузере.':'Хранилище недоступно: черновик только до перезагрузки.';});
 });
 document.querySelectorAll('[data-edit]').forEach(b=>b.onclick=()=>{editing=Number(b.dataset.edit);render();});
 document.querySelectorAll('[data-accept]').forEach(b=>b.onclick=()=>act(Number(b.dataset.accept),'accept',{},'Ответ принят.'));
 document.querySelectorAll('[data-return]').forEach(b=>b.onclick=()=>{const form=document.querySelector(`[data-return-form="${b.dataset.return}"]`);form.hidden=!form.hidden;});
 document.querySelectorAll('[data-return-form]').forEach(form=>form.addEventListener('submit',e=>{e.preventDefault();const note=String(new FormData(form).get('note')).trim();if(!note){form.querySelector('.error').textContent='Укажите, что именно нужно уточнить.';return;}act(Number(form.dataset.returnForm),'clarify',{note},'Вопрос возвращён основателю.');}));
}
$('who-role').textContent=manager?'Инвест-менеджер':'Основатель';
$('logout-form').addEventListener('submit',clearAccountDrafts);
document.title='Кабинет · '+S.project_id;$('pname').textContent='Проект '+S.project_id;$('psub').textContent=C.intro;$('upd').textContent=fmt(C.updated);
$('route').innerHTML=C.steps.map(([n,d,s])=>`<li class="${s===1?'done':s===2?'now':''}"><span class="dot"></span>${esc(n)}<small>${esc(d)}</small></li>`).join('');
$('subjD').textContent=S.project_id+' · документы';
$('facts').innerHTML=C.facts.map(([t,v,s,d],i)=>`<div class="fact" id="fact-${i}"><small>${esc(t)}</small><b>${esc(v)}</b><small>Источник: ${esc(s)}${d?' · '+esc(d):''}</small></div>`).join('');
$('chat').innerHTML=C.msgs.map(m=>`<div class="msg${m.f?'':' me'}">${esc(m.t)}<div class="meta">${m.f?'Инвестиционный менеджер':'Вы'} · ${esc(fmt(m.at))}</div></div>`).join('');
$('needs').innerHTML=C.needs.map(n=>`<span class="chip">${esc(n)}</span>`).join('');
$('opps').innerHTML=C.opps.map(([n,p,on])=>`<div class="opp"><h3>${esc(n)}</h3><p>${esc(p)}</p><span class="st">Не активировано</span></div>`).join('');
render();
}

