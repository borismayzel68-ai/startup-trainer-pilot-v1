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
 /* b22.8: паспорт берём только если он привязан к этому же проекту (pid из самопроверки); без id или с чужим id — НЕТ ДАННЫХ, без подстановки */
 var other=!!P&&!(ls.pid&&P.pid&&String(P.pid)===String(ls.pid));if(other)P=null;
 /*NV-TCHECK-RULES · единицы для проверки «цифра без источника» (не публичный текст)*/var UN=/(руб[а-яё]*|млн|млрд|тыс[а-яё]*|мес[а-яё]*|дн[а-яё]*|недел[а-яё]*|год[а-яё]*|лет|час[а-яё]*|eur|usd|rub)/gi,URLH=/https?:\/\/[^\s\/]+\.[a-z]{2,}[^\s]*/i,EMP=/(не назначен|не определ|не указан|не назван|неизвестн|нет данных|отсутств|unknown|n\/a|no data|keine daten|unbekannt|nicht (zugewiesen|bekannt|benannt)|(^|[^а-яё])нет([^а-яё]|$)|^\s*(none|tbd|no|нет|-|—|\?)\s*$)/i;/*END-NV-TCHECK-RULES*/
 function okDate(d){var m=/^(\d{4})-(\d{2})-(\d{2})$/.exec(d);if(!m)return false;var y=+m[1],mo=+m[2],da=+m[3],t=new Date(Date.UTC(y,mo-1,da)),n=new Date(),n0=Date.UTC(n.getFullYear(),n.getMonth(),n.getDate());
  return t.getUTCFullYear()===y&&t.getUTCMonth()===mo-1&&t.getUTCDate()===da&&t.getTime()>=n0&&t.getTime()<=Date.UTC(n.getFullYear()+5,n.getMonth(),n.getDate());}
 var ownOk=!!(P&&P.rul&&/[a-zа-яё]{2,}/i.test(String(P.rul.own||''))&&!EMP.test(String(P.rul.own||'')));
 var due=(P&&P.rul&&ownOk&&okDate(String(P.rul.due||'').trim()))?String(P.rul.due).trim():'';
 var cost='',costFor='',nosrc=false,r,v,legacy=false;
 function cOk(r){var a0=String(r.ca==null?'':r.ca).trim();if(!/^(?:\d{1,3}(?:[  ]\d{3})+|\d{1,12})(?:[.,]\d{1,2})?$/.test(a0))return '';var a=a0.replace(/[\s\u00a0]/g,'').replace(',','.');if(!(parseFloat(a)>0))return '';
  if(['RUB','EUR','USD'].indexOf(r.cc)<0||['КП','счёт','договор','письмо','ссылка'].indexOf(r.cs)<0)return '';var t=String(r.ci||'').trim();
  if(r.cs==='ссылка'){if(!URLH.test(t)||!/^https?:\/\/[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}(?::\d{1,5})?(?:[\/?#][^\s@]*)?$/.test(t))return '';}
  else{var k=t.replace(/^(№|nr\.?|no\.?|n°|#)\s*/i,'');if(!/\d/.test(k)||!/^[A-Za-zА-Яа-яЁё0-9][\w\-\/.А-Яа-яЁё]{0,29}$/.test(k)||EMP.test(k))return '';}
  return a+' '+r.cc+' · '+r.cs+(r.cs==='ссылка'?' '+t:' №'+t.replace(/^(№|nr\.?|no\.?|n°|#)\s*/i,''));}
 /* b22.8: цена — по ключу «проект + номер работы» (wn), не по зоне. Все работы зоны с ценой показываются каждая со своим номером; первая не подставляется за все.
    Старая цена без номера берётся, только если в зоне ровно одна работа; иначе — не показывается (nd_wn). */
 var works=[],multiNoWn=false,okList=[];
 if(P&&Array.isArray(P.exp)){for(i=0;i<P.exp.length;i++){r=P.exp[i]||{};if(String(r.cz||'').split(' · ')[0].trim()===z)works.push([r,i]);}
  for(i=0;i<P.exp.length;i++){r=P.exp[i]||{};v=String(r.cost==null?'':r.cost);
  var rk=String(r.cz||'').split(' · ')[0].trim(),has=!!(String(r.ca||'').trim()||r.cc||r.cs||r.ci);
  if(!has){if(/\d/.test(v)&&!/нет данных|no data|keine daten/i.test(v))legacy=true;continue;}
  if(rk!==z)continue;
  var wn=String(r.wn==null?'':r.wn).trim();if(!/^\d{1,6}$/.test(wn)){if(works.length===1)wn='';else{multiNoWn=true;continue;}}
  var cs=cOk(r);if(!cs||!String(r.x||'').trim()){nosrc=true;continue;}
  okList.push({wn:wn,c:cs.slice(0,200),x:String(r.x||'').trim().slice(0,120)});}}
 if(okList.length){cost=okList.map(function(o){return (okList.length>1||o.wn?(E.wn||'работа')+' №'+o.wn+': ':'')+o.c;}).join(' | ');costFor=okList.map(function(o){return (o.wn?'№'+o.wn+' ':'')+o.x;}).join('; ');}
 if(!cost&&legacy)nosrc=true;
 var termTxt=due?esc(due)+' <small>('+esc(E.own)+')</small>':esc(E.nd_term);
 var costTxt=cost?esc(cost)+' <small>('+esc(E.own)+(costFor?'; '+esc(E.cost_for)+': '+esc(costFor):'')+')</small>'+(okList.length>1?' <small id="nv-est-multi">'+esc(E.multi||'')+'</small>':''):esc(other?(E.nd_proj||E.nd_cost):multiNoWn?(E.nd_wn||E.nd_src):nosrc?E.nd_src:E.nd_cost);
 if(other&&!due)termTxt=esc(E.nd_proj||E.nd_term);
 return '<div class="npbox" id="nv-est"><h3>'+esc(E.h)+'</h3><p><b>'+esc(E.step)+':</b> '+esc(ZN[z]||z)+' ('+esc(E.zone)+') — '+esc(doc)+'</p>'+
  '<ul class="zl"><li id="nv-est-term"><b>'+esc(E.term)+'</b> '+termTxt+'</li><li id="nv-est-cost"><b>'+esc(E.cost)+'</b> '+costTxt+'</li></ul>'+
  '<p class="note">'+esc(E.note)+'</p><p class="btns"><a class="btn s" href="'+pre+'/mvp/lsm/project/?from=lsm">'+esc(E.fill)+'</a> <a class="btn o" href="'+pre+'/invitation/?goal=lsm&amp;role=developer">'+esc(E.ask)+'</a></p></div>';}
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
