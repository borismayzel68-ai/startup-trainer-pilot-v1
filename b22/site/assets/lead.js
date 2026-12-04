(function(){
var C=window.NVFORM,L=window.NVL;if(!C||!L)return;
var form=document.getElementById('nv-form');if(!form)return;
var kind=form.getAttribute('data-kind');
/* fix_path_2811: обязательные поля, подсветка ошибок, передача паспорта */
var LG=(document.documentElement.lang||'ru').slice(0,2);
var FT={ru:{req:'Обязательное поле',role:'Выберите роль',goal:'Выберите цель',legend:'* — обязательные поля',
  p_h:'Паспорт проекта',p_has:'Сводка вашего паспорта ({n} знаков) вставлена в поле сообщения выше и уйдёт куратору вместе с заявкой. Её можно править. Ничего не отправляется, пока вы не нажмёте кнопку отправки.',
  p_big:'Паспорт слишком большой для формы ({n} знаков, предел {m}). В заявку он НЕ приложен. Скачайте файл и отправьте его куратору в ответ на его письмо — иначе куратор паспорт не увидит.',
  p_none:'Паспорт ещё не создан: в этом браузере он пуст, передавать нечего. Заявку можно отправить, но в ней не будет паспорта.',p_create:'Создать паспорт',p_example:'Открыть пример',p_ex:'Пример, данные вымышлены.',
  p_dl:'Скачать паспорт (JSON)',p_open:'Открыть паспорт',
  ok_att:'Сводка паспорта приложена к заявке ({n} знаков).',ok_big:'Паспорт к заявке НЕ приложен (слишком большой): скачайте файл и отправьте куратору в ответ на его письмо.',ok_none:'Паспорт к заявке не приложен: он пуст.',ok_del:'Паспорт к заявке НЕ приложен: вы удалили сводку из сообщения.'},
 en:{req:'Required field',role:'Choose your role',goal:'Choose a goal',legend:'* — required fields',
  p_h:'Project passport',p_has:'A summary of your passport ({n} characters) is placed in the message field above and goes to the curator with the request. You can edit it. Nothing is sent until you press the send button.',
  p_big:'The passport is too large for the form ({n} characters, limit {m}). It is NOT attached to the request. Download the file and send it to the curator in reply to their email — otherwise the curator will not see it.',
  p_none:'The passport has not been created yet: it is empty in this browser, so there is nothing to hand over. You can send the request, but it will not include a passport.',p_create:'Create a passport',p_example:'Open the example',p_ex:'Example, the data is fictional.',
  p_dl:'Download passport (JSON)',p_open:'Open the passport',
  ok_att:'The passport summary is attached to the request ({n} characters).',ok_big:'The passport is NOT attached (too large): download the file and send it to the curator in reply to their email.',ok_none:'No passport is attached: it is empty.',ok_del:'The passport is NOT attached: you removed the summary from the message.'},
 de:{req:'Pflichtfeld',role:'Wählen Sie Ihre Rolle',goal:'Wählen Sie ein Ziel',legend:'* — Pflichtfelder',
  p_h:'Projektpass',p_has:'Eine Zusammenfassung Ihres Passes ({n} Zeichen) steht im Nachrichtenfeld oben und geht mit der Anfrage an den Kurator. Sie können sie bearbeiten. Es wird nichts gesendet, bevor Sie auf Senden klicken.',
  p_big:'Der Pass ist zu groß für das Formular ({n} Zeichen, Grenze {m}). Er ist der Anfrage NICHT beigefügt. Laden Sie die Datei herunter und senden Sie sie dem Kurator als Antwort auf seine E-Mail — sonst sieht er den Pass nicht.',
  p_none:'Der Pass wurde noch nicht erstellt: Er ist in diesem Browser leer, es gibt nichts zu übergeben. Sie können die Anfrage senden, sie enthält dann keinen Pass.',p_create:'Pass erstellen',p_example:'Beispiel öffnen',p_ex:'Beispiel, die Daten sind erfunden.',
  p_dl:'Pass herunterladen (JSON)',p_open:'Pass öffnen',
  ok_att:'Die Pass-Zusammenfassung ist der Anfrage beigefügt ({n} Zeichen).',ok_big:'Der Pass ist NICHT beigefügt (zu groß): Datei herunterladen und dem Kurator als Antwort auf seine E-Mail senden.',ok_none:'Kein Pass beigefügt: er ist leer.',ok_del:'Der Pass ist NICHT beigefügt: Sie haben die Zusammenfassung aus der Nachricht entfernt.'}};
var FX=FT[LG]||FT.ru;
function fsOf(el){return el&&el.closest?el.closest('fieldset'):null;}
function star(el){if(!el||el.querySelector('.req'))return;var x=document.createElement('span');x.className='req';x.setAttribute('aria-hidden','true');x.textContent=' *';el.appendChild(x);}
function mark(el,txt){var f=fsOf(el);if(!f)return;f.classList.add('nv-bad');var c=f.querySelector('input,select,textarea');if(c&&el.tagName!=='FIELDSET')el.setAttribute('aria-invalid','true');
 if(!f.querySelector('.nv-ferr')){var p=document.createElement('p');p.className='warn nv-ferr';p.setAttribute('role','alert');p.textContent=txt||FX.req;f.appendChild(p);}}
function unmark(f){if(!f||!f.classList)return;f.classList.remove('nv-bad');[].forEach.call(f.querySelectorAll('.nv-ferr'),function(x){x.remove();});[].forEach.call(f.querySelectorAll('[aria-invalid]'),function(x){x.removeAttribute('aria-invalid');});}
function clearMarks(){[].forEach.call(form.querySelectorAll('.nv-bad'),unmark);}
form.addEventListener('input',function(e){unmark(fsOf(e.target));});form.addEventListener('change',function(e){unmark(fsOf(e.target));});
(function(){var lg=form.querySelector('input[name=srole]');if(lg){var f=fsOf(lg);star(f&&f.querySelector('legend'));}
 ['nv-title','nv-result','nv-dir'].forEach(function(id){if(kind==='submit2')star(form.querySelector('label[for='+id+']'));});
 var rl=form.querySelector('select[name=role]');if(rl){star(form.querySelector('label[for='+rl.id+']'));rl.setAttribute('aria-required','true');}
 if(kind==='submit2'){var cs=form.querySelector('[name=consent]');if(cs){var sp=cs.parentNode.querySelector('span');star(sp||cs.parentNode);}}
 var lgd=document.createElement('p');lgd.className='note req-note';lgd.textContent=FX.legend;var h=form.querySelector('fieldset');if(h)form.insertBefore(lgd,h);})();
var PASS=null;
function qs(n){try{return new URLSearchParams(location.search).get(n)||'';}catch(e){return '';}}
function stamp(){var d=new Date(),p=function(n){return(n<10?'0':'')+n;};return d.getFullYear()+p(d.getMonth()+1)+p(d.getDate());}
function r4(){var a=new Uint32Array(1);if(window.crypto&&crypto.getRandomValues)crypto.getRandomValues(a);else a[0]=Math.floor(Math.random()*1e9);return('000'+(a[0]%10000)).slice(-4);}
function leadId(card,goal){var k='nvlead:'+card+':'+goal;try{var x=sessionStorage.getItem(k);if(x)return x;x='NV-'+stamp()+'-'+r4();sessionStorage.setItem(k,x);return x;}catch(e){return 'NV-'+stamp()+'-'+r4();}}
var card=qs('card')||'',isTest=(card===C.test_id)||qs('test')==='1';
var tb=document.getElementById('nv-testnote');if(tb)tb.hidden=!isTest;
var cardEl=document.getElementById('nv-card');if(cardEl)cardEl.textContent=card||L.i_nocard;
var BUY=['fund','investor','clinic','pharma','corporate'];
var RG={fund:['demo','materials','option'],investor:['materials','option'],clinic:['materials','demo','request'],pharma:['materials','request','option'],corporate:['demo','request','option'],developer:['submit','passport','lsm','cabinet'],researcher:['data','submit','transfer'],expert:['expert'],other:['request','transfer','cabinet']};
if(kind==='lead'){
 var g=qs('goal'),role=form.querySelector('[name=role]'),note=document.getElementById('nv-rolenote'),dev=document.getElementById('nv-dev');
 var ALIAS={developer:'developer',startup:'developer',company:'developer'};
 if(qs('role')==='buyer'){[].forEach.call(role.options,function(o){if(o.value&&BUY.indexOf(o.value)<0&&o.value!=='other')o.hidden=true;});if(!g)g='demo';}
 else if(qs('role')){role.value=ALIAS[qs('role')]||qs('role');}
 else if(g==='passport'){role.value='developer';}
 function extras(){var keep=(RG[role.value]||[]).slice();if(g)keep.push(g);
  [].forEach.call(form.querySelectorAll('.gx'),function(l){var v=l.querySelector('input').value;l.hidden=keep.indexOf(v)<0&&!l.querySelector('input').checked;});
  var any=[].some.call(form.querySelectorAll('.gx'),function(l){return !l.hidden;});document.getElementById('nv-more').hidden=!any;}
 var gi=form.querySelector('input[name=goal][value="'+g+'"]');if(gi)gi.checked=true;
 function onRole(){if(dev)dev.hidden=role.value!=='developer'&&role.value!=='researcher';
  if(note){note.textContent=(L.role_note||{})[role.value]||'';note.hidden=!note.textContent;}
  var rg=RG[role.value]||[];
  if(!form.querySelector('input[name=goal]:checked')&&rg.length&&BUY.indexOf(role.value)>=0){var d=form.querySelector('input[name=goal][value="'+rg[0]+'"]');if(d)d.checked=true;}
  extras();}
 var msgEl=document.getElementById('nv-msg'),ph0=msgEl?msgEl.getAttribute('placeholder'):'';
 function onPh(){if(!msgEl)return;var P=(L.fx||{}).ph_role||{};msgEl.setAttribute('placeholder',P[role.value]||ph0);}
 var opt=document.getElementById('nv-opt');function onGoal(){var gc=form.querySelector('input[name=goal]:checked');if(opt)opt.hidden=!(gc&&(gc.value==='license'||gc.value==='option'));}
 form.addEventListener('change',function(ev){if(ev.target&&ev.target.name==='goal')onGoal();});
 role.addEventListener('change',onRole);role.addEventListener('change',onPh);onRole();onPh();onGoal();

 /* паспорт проекта → заявка: сводка текстом в поле сообщения; если не помещается — явная кнопка «Скачать» и честное предупреждение */
 var PK='nv-proj-v1',PMAX=6000,M0='[passport_summary v1]',M1='[/passport_summary]';
 var SECN={claims:'Утверждения и доказательства',rights:'Права',exp:'Эксперименты',actors:'Контрагенты',fin:'Финансы',data:'Данные',fc:'Прогнозы',reg:'Регуляторика',grant:'Гранты',rul:'Правило следующего шага',kill:'Стоп-вопрос'};
 function pst(){try{return JSON.parse(localStorage.getItem(PK)||'null');}catch(e){return null;}}
 function pfill(v){return v!==''&&v!==null&&v!==undefined&&v!==false;}
 function pbad(k,v){return /^(ev|level|est|price|rating)$/i.test(k)||/(^|[^A-Za-z0-9])E[0-4]([^A-Za-z0-9]|$)/.test(String(v));}
 function prow(o){return Object.keys(o).filter(function(k){return k!=='created'&&pfill(o[k])&&!pbad(k,o[k]);}).map(function(k){return k+'='+String(o[k]).replace(/\s+/g,' ');}).join(' | ');}
 function pnz(v){return pfill(v)?String(v).replace(/\s+/g,' '):'НЕТ ДАННЫХ';}
 function psum(st){var L=[M0];if(st._ex)L.push('пример (синтетика)');var g=st.grant||{},r=st.rul||{},e0=(st.exp||[])[0]||{};
  L.push('Тема: '+pnz(g.topic),'Стадия: '+pnz(g.stage),'Что нужно: '+pnz(r.goal),'Следующий шаг: '+pnz(r.act),'Срок шага: '+pnz(r.due),'Цена шага: '+pnz(r.cost||e0.cost));
  Object.keys(SECN).forEach(function(k){var v=st[k];if(!v)return;var rows=(Array.isArray(v)?v:[v]).map(prow).filter(Boolean);if(!rows.length)return;L.push('## '+SECN[k]);rows.forEach(function(r,i){L.push((Array.isArray(v)?(i+1)+'. ':'')+r);});});
  L.push(M1);return L.join('\n');}
 var pbox=null,pmsg=form.querySelector('[name=message]'),pst0,phas,ptext,pdel=false,pstate='none',plast='';
 function pload(){pst0=pst();phas=!!(pst0&&(pst0._u||pst0._ex));ptext=phas?psum(pst0):'';}pload();
 var LP=LG==='de'?'/de':LG==='en'?'/en':'',MK='nv-lead-msg-v1:'+location.pathname;
 function tpl(t,n){return t.replace('{n}',n).replace('{m}',PMAX);}
 function pdown(){var bl=new Blob([JSON.stringify(pst()||{},null,1)],{type:'application/json'}),u=URL.createObjectURL(bl),a=document.createElement('a');a.href=u;a.download='nocvela-passport.json';document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(u);},1000);}
 function pstrip(){if(!pmsg)return;var v=pmsg.value,i=v.indexOf(M0),j=v.indexOf(M1);if(i>=0&&j>i){pmsg.value=(v.slice(0,i)+v.slice(j+M1.length)).replace(/^\s+|\s+$/g,'');}}
 function pshow(on){
  var exn=document.getElementById('nv-passex');if(exn)exn.remove();
  if(!on){if(pbox)pbox.hidden=true;pstrip();pstate='off';return;}
  pload();
  if(!pbox){pbox=document.createElement('fieldset');pbox.id='nv-passbox';pbox.className='passbox';var anchorFs=fsOf(pmsg);anchorFs.parentNode.insertBefore(pbox,anchorFs.nextSibling);}
  pbox.hidden=false;pbox.innerHTML='';var h=document.createElement('legend');h.textContent=FX.p_h;pbox.appendChild(h);var t=document.createElement('p');t.id='nv-passnote';t.setAttribute('role','status');pbox.appendChild(t);
  var b=document.createElement('p');b.className='btns';pbox.appendChild(b);
  if(!phas){pstate='none';pstrip();t.textContent=FX.p_none;var o=document.createElement('a');o.className='btn o';o.id='nv-passnew';o.href=LP+'/mvp/lsm/project/';o.textContent=FX.p_create;b.appendChild(o);var o2=document.createElement('a');o2.className='btn o';o2.id='nv-passex-open';o2.href=LP+'/mvp/lsm/project/?example=1';o2.textContent=FX.p_example;b.appendChild(o2);return;}
  var d=document.createElement('button');d.type='button';d.id='nv-passdl';d.className='btn o';d.textContent=FX.p_dl;d.addEventListener('click',pdown);b.appendChild(d);
  if(ptext.length>PMAX){pstate='big';t.className='warn';t.textContent=tpl(FX.p_big,ptext.length);pstrip();return;}
  pstate='att';t.textContent=tpl(FX.p_has,ptext.length);
  if(pst0&&pst0._ex&&pmsg){var en=document.createElement('p');en.id='nv-passex';en.className='pnote';en.textContent=FX.p_ex;var af=fsOf(pmsg);af.parentNode.insertBefore(en,af);}
  if(pmsg){pmsg.removeAttribute('maxlength');var i0=pmsg.value.indexOf(M0),j0=pmsg.value.indexOf(M1);
   if(i0<0){pmsg.value=ptext+(pmsg.value?'\n\n'+pmsg.value:'');}
   else if(j0>i0&&plast&&plast!==ptext&&pmsg.value.slice(i0,j0+M1.length)===plast){pmsg.value=pmsg.value.slice(0,i0)+ptext+pmsg.value.slice(j0+M1.length);}
   plast=ptext;}
 }
 PASS={status:function(){if(!pbox||pbox.hidden)return '';if(pstate==='none')return FX.ok_none;if(pstate==='big')return FX.ok_big;
   if(pstate==='att'){var v=pmsg?pmsg.value:'';if(v.indexOf(M0)<0||v.indexOf(M1)<0)return FX.ok_del;return tpl(FX.ok_att,v.slice(v.indexOf(M0),v.indexOf(M1)+M1.length).length);}return '';}};
 function pchk(){var gc=form.querySelector('input[name=goal]:checked');pshow(!!(gc&&gc.value==='passport'));}
 form.addEventListener('change',function(ev){if(ev.target&&ev.target.name==='goal')pchk();});
 if(pmsg){try{var sv=localStorage.getItem(MK);if(sv&&!pmsg.value)pmsg.value=sv;}catch(e){}
  pmsg.addEventListener('input',function(){try{var v=pmsg.value,i=v.indexOf(M0),j=v.indexOf(M1);if(i>=0&&j>i)v=(v.slice(0,i)+v.slice(j+M1.length)).replace(/^\s+|\s+$/g,'');if(v)localStorage.setItem(MK,v);else localStorage.removeItem(MK);}catch(e){}});}
 pchk();window.addEventListener('storage',function(e){if(e.key===PK)pchk();});window.addEventListener('pageshow',function(){pchk();});document.addEventListener('visibilitychange',function(){if(!document.hidden)pchk();});
}
if(kind==='submit2'){var r=qs('role');var ri=form.querySelector('input[name=srole][value="'+r+'"]');if(ri)ri.checked=true;}
if(kind==='submit2'&&qs('from')==='lsm'){try{var ls=JSON.parse(sessionStorage.getItem('nvlsm')||'null');if(ls){var se=function(n,v){var x=form.querySelector('[name='+n+']');if(x&&v)x.value=v;};
 se('title',ls.title);se('stage',ls.stage);se('dir',ls.dir);['ip','tech','clin','reg','com'].forEach(function(k){se('doc_'+k,(ls.z||{})[k]);});form.setAttribute('data-from-lsm','1');}}catch(e){}}
var msgOk=document.getElementById('nv-ok'),need=document.getElementById('nv-need'),btn=form.querySelector('button[type=submit]');
function val(n){var e=form.querySelector('[name='+n+']');return e?String(e.value||'').trim():'';}
function checked(n){return [].map.call(form.querySelectorAll('input[name='+n+']:checked'),function(x){return x.value;});}
form.addEventListener('submit',function(e){e.preventDefault();need.hidden=true;
 var v={};
 if(kind==='lead'){var gs=form.querySelector('input[name=goal]:checked');var rl=val('role');
  clearMarks();if(!gs||!rl){if(!rl)mark(form.querySelector('[name=role]'),FX.role);if(!gs)mark(form.querySelector('input[name=goal]'),FX.goal);var fb=form.querySelector('.nv-bad select,.nv-bad input');need.hidden=false;if(fb)fb.focus();return;}
  v.goal=C.goal_map[gs.value]||gs.value;v.role=rl;v.technology_id=card||'none';v.requested_category=val('dir');v.message=val('message');
  if(gs.value==='license'||gs.value==='option'){v.message=['[rights_terms v1] запрос условий, не оферта','territory='+(val('territory')||'—'),'territory_text='+(val('territory_text')||'—'),'option_term='+(val('option_term')||'discuss')].join('\n')+(v.message?'\n'+v.message:'');}}
 else{var sr=checked('srole')[0]||'',dir=val('dir'),ti=val('title'),res=val('result');
  clearMarks();var okc=form.querySelector('[name=consent]').checked;
  if(!sr||!dir||!ti||!res||!okc){if(!sr)mark(form.querySelector('input[name=srole]'),FX.role);if(!ti)mark(form.querySelector('[name=title]'));if(!res)mark(form.querySelector('[name=result]'));if(!dir)mark(form.querySelector('[name=dir]'));if(!okc)mark(form.querySelector('[name=consent]'));
   var fb2=form.querySelector('.nv-bad input,.nv-bad select,.nv-bad textarea');need.hidden=false;if(fb2)fb2.focus();return;}
  var docs=['ip','tech','clin','reg','com'].map(function(k){return k+'='+(val('doc_'+k)||'nod');}).join(',');
  var lines=['[card_draft v1]','role='+sr,'title='+ti,'result='+res,'for_whom='+val('whom'),'pain='+val('pain'),
   'benefits='+[val('ben1'),val('ben2'),val('ben3')].filter(Boolean).join(' | '),'stage='+val('stage'),'pilot='+val('trk'),
   'formats='+checked('fmt').join(','),'docs='+docs,'consent_review=yes','publish='+((form.querySelector('[name=publish]:checked')||{}).value||'after_meeting'),'link='+val('link'),'comment='+val('message')];
  v.goal=C.goal_map.submit;v.role=(sr==='researcher'?'researcher':'developer')+':'+sr;v.technology_id=card||'new';v.requested_category=dir;v.message=lines.join('\n');}
 var ct=window.NVContact?NVContact.get():'';if(ct===null)return;var pstat=PASS?PASS.status():'';if(ct)v.message=NVContact.prefix(ct,v.message);
 v.lead_id=leadId(v.technology_id,v.goal);v.source_page=location.pathname+location.search;v.is_test=isTest?'yes':'no';
 var body=new URLSearchParams();for(var k in C.entries){body.append(C.entries[k],v[k]==null?'':String(v[k]));}
 btn.disabled=true;btn.textContent=L.i_sending;
 var done=function(){try{localStorage.removeItem(MK);}catch(e){}if(window.NVDraft)NVDraft.clear();msgOk.textContent=(kind==='lead'?L.i_ok:L.s2_ok).replace('{id}',v.lead_id);msgOk.hidden=false;var nn=document.getElementById('nv-next');if(nn)nn.hidden=false;
 if(pstat)msgOk.textContent+=' '+pstat;
 if(kind!=='lead'&&L.lsm){try{var zz={};['ip','tech','clin','reg','com'].forEach(function(k){zz[k]=val('doc_'+k)||'nod';});var pv=null;try{pv=JSON.parse(sessionStorage.getItem('nvlsm')||'null');}catch(e){}var nt=function(x){return String(x||'').trim().toLowerCase().replace(/\s+/g,' ');};var pid=(pv&&pv.pid&&nt(pv.title)===nt(val('title')))?pv.pid:('p-'+Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,8));sessionStorage.setItem('nvlsm',JSON.stringify({pid:pid,title:val('title'),stage:val('stage'),dir:val('dir'),z:zz}));}catch(e){}
  var nx=document.getElementById('nv-tolsm');if(nx)nx.hidden=false;}btn.textContent=kind==='lead'?L.i_send:L.s2_send;form.setAttribute('data-sent',v.lead_id);};
 fetch(C.form_action,{method:'POST',mode:'no-cors',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:body.toString()}).then(done).catch(function(){btn.disabled=false;btn.textContent=kind==='lead'?L.i_send:L.s2_send;msgOk.hidden=true;var nn=document.getElementById('nv-next');if(nn)nn.hidden=true;if(window.NVDraft)NVDraft.fail(btn,v);});
});
})();
