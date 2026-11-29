(function(){
var R=window.NVRC,L=window.NVL;var sec=document.getElementById('nv-rcards');if(!R||!L||!sec)return;
var mode=sec.getAttribute('data-mode'),u=R.ui,pre=L.pre||'',lang=L.lang||'ru';
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
var ZN={};(L.flags||[]).forEach(function(f){ZN[f[0]]=f[1];});
/* Вариант А, п. 5: срок и стоимость следующего шага. Своих цифр нет: берём только запись самого посетителя из паспорта проекта
   (localStorage nv-proj-v1); без записи или без источника у цифры — «НЕТ ДАННЫХ». Тот же признак «цифра без источника», что в rul.js. */
function est(ls){var E=null;try{E=JSON.parse(sec.getAttribute('data-est')||'null');}catch(e){}var M=L.lsm;if(!E||!M||!ls||!ls.z)return '';
 var prio=(!ls.stage||(M.early||[]).indexOf(ls.stage)>=0)?M.prio_early:M.prio_late,z='',i;
 for(i=0;i<prio.length;i++){if(ls.z[prio[i]]!=='doc'){z=prio[i];break;}}
 if(!z)return '<div class="npbox" id="nv-est"><h3>'+esc(E.h)+'</h3><p>'+esc(E.nostep)+'</p></div>';
 var doc=(z==='reg'&&M.reg_dir&&M.reg_dir[ls.dir])||(L.cheap||{})[z]||((M.docs||{})[z]||[])[0]||'';
 var P=null;try{P=JSON.parse(localStorage.getItem('nv-proj-v1')||'null');}catch(e){}
 /*NV-TCHECK-RULES · единицы для проверки «цифра без источника» (не публичный текст)*/var UN=/(руб[а-яё]*|млн|млрд|тыс[а-яё]*|мес[а-яё]*|дн[а-яё]*|недел[а-яё]*|год[а-яё]*|лет|час[а-яё]*|eur|usd|rub)/gi;/*END-NV-TCHECK-RULES*/
 var due=(P&&P.rul&&/^\d{4}-\d{2}-\d{2}$/.test(String(P.rul.due||'')))?String(P.rul.due):'';
 var cost='',costFor='',nosrc=false,r,v;
 if(P&&Array.isArray(P.exp)){for(i=0;i<P.exp.length;i++){r=P.exp[i]||{};v=String(r.cost==null?'':r.cost).trim();
  if(!v||/^[\s\-‐-―.,_?!…]*$/.test(v)||/нет данных|no data|keine daten/i.test(v))continue;
  if(/\d/.test(v)&&!/[a-zа-яё]{3,}/i.test(v.replace(UN,''))){nosrc=true;continue;}
  cost=v.slice(0,200);costFor=String(r.h||r.x||'').slice(0,120);break;}}
 var termTxt=due?esc(due)+' <small>('+esc(E.own)+')</small>':esc(E.nd_term);
 var costTxt=cost?esc(cost)+' <small>('+esc(E.own)+(costFor?'; '+esc(E.cost_for)+': '+esc(costFor):'')+')</small>':esc(nosrc?E.nd_src:E.nd_cost);
 return '<div class="npbox" id="nv-est"><h3>'+esc(E.h)+'</h3><p><b>'+esc(E.step)+':</b> '+esc(ZN[z]||z)+' ('+esc(E.zone)+') — '+esc(doc)+'</p>'+
  '<ul class="zl"><li id="nv-est-term"><b>'+esc(E.term)+'</b> '+termTxt+'</li><li id="nv-est-cost"><b>'+esc(E.cost)+'</b> '+costTxt+'</li></ul>'+
  '<p class="note">'+esc(E.note)+'</p><p class="btns"><a class="btn s" href="'+pre+'/mvp/lsm/project/">'+esc(E.fill)+'</a> <a class="btn o" href="'+pre+'/invitation/?goal=lsm&amp;role=developer">'+esc(E.ask)+'</a></p></div>';}
if(mode==='kabinet'){var box=document.getElementById('nv-kab'),ls=null;try{ls=JSON.parse(sessionStorage.getItem('nvlsm')||'null');}catch(e){}
 if(ls&&ls.z){var li=(L.flags||[]).map(function(f){var v=ls.z[f[0]]||'nod';return '<li><b>'+esc(f[1])+'</b> '+esc((L.lab||{})[v]||v)+'</li>';}).join('');
  box.innerHTML='<p><b>'+esc(ls.title||u.k_untitled)+'</b>'+(ls.stage?' · '+esc((L.stage||{})[ls.stage]||ls.stage):'')+'</p><ul class="zl">'+li+'</ul><p class="btns"><a class="btn p" href="'+pre+'/mvp/lsm/?from=submit#selfcheck">'+esc(u.k_cont)+'</a><a class="btn s" href="'+pre+'/submit/?from=lsm">'+esc(u.k_sub)+'</a></p><p class="note">'+esc(u.k_note)+'</p>'+est(ls);}
 return;}
var M=R.modes[mode];if(!M)return;
fetch('/assets/cards.json').then(function(r){return r.json();}).then(function(D){
 var C=D.cards||[],zone='clin',shown=6;
 function pick(){var f=M.f;return C.filter(function(c){if(f==='all')return true;if(f==='gap')return c.f5&&c.f5[zone]!=='doc';var p=f.split(':');if(p[0]==='trk')return c.track===p[1]&&!(mode==='buyers'&&c.dir==='vet');if(p[0]==='doc')return c.f5&&c.f5[p[1]]==='doc';return true;});}
 function card(c){var s=(c.sales||{})[lang]||(c.sales||{}).ru||{};var id=encodeURIComponent(c.id);
  var q='?goal='+M.goal+'&role='+M.role+'&card='+id;
  var mid=mode==='experts'?'<p><b>'+esc(u.zone)+':</b> '+esc(ZN[zone]||zone)+'</p><p><b>'+esc(u.need)+':</b> '+esc((L.cheap||{})[zone]||'')+'</p>'
   :(s.whom?'<p><b>'+esc(L.c_for)+':</b> '+esc(s.whom)+'</p>':'')+'<p><b>'+esc(L.c_next)+':</b> '+esc((L.cheap||{})[c.gap5||'']||'')+'</p>';
  return '<article class="rcard" data-id="'+esc(c.id)+'"><span class="rid">'+esc(c.id)+' · '+esc((L.dir||{})[c.dir]||'')+' · '+esc((L.stage||{})[c.stage]||c.stage||'')+'</span><h4>'+esc(s.headline||c.id)+'</h4>'+mid+
   '<div class="ract"><a class="btn s" data-cta="rc" href="'+pre+'/invitation/'+q+'">'+esc(M.cta)+'</a><a class="lk" href="'+pre+'/card/?id='+id+'">'+esc(L.detail)+' →</a></div></article>';}
 var grid=document.getElementById('nv-rgrid'),more=document.getElementById('nv-rmore'),all=document.getElementById('nv-rall');
 function draw(){var P=pick();grid.innerHTML=P.length?P.slice(0,shown).map(card).join(''):'<p>'+esc(u.none)+'</p>';more.hidden=P.length<=shown;all.textContent=u.all;grid.setAttribute('data-n',P.length);}
 more.addEventListener('click',function(){shown+=6;draw();});
 if(mode==='experts'){var zb=document.getElementById('nv-rzones');zb.innerHTML=(L.flags||[]).map(function(f){var n=C.filter(function(c){return c.f5&&c.f5[f[0]]!=='doc';}).length;return '<button type="button" class="chip" data-z="'+f[0]+'" aria-pressed="'+(f[0]===zone)+'">'+esc(f[1])+'</button>';}).join('');
  zb.addEventListener('click',function(ev){var b=ev.target.closest('[data-z]');if(!b)return;zone=b.getAttribute('data-z');shown=6;[].forEach.call(zb.children,function(x){x.setAttribute('aria-pressed',String(x===b));});draw();});}
 draw();});
})();
