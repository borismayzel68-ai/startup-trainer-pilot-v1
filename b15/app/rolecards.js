(function(){
var R=window.NVRC,L=window.NVL;var sec=document.getElementById('nv-rcards');if(!R||!L||!sec)return;
var mode=sec.getAttribute('data-mode'),u=R.ui,pre=L.pre||'',lang=L.lang||'ru';
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
var ZN={};(L.flags||[]).forEach(function(f){ZN[f[0]]=f[1];});
if(mode==='kabinet'){var box=document.getElementById('nv-kab'),ls=null;try{ls=JSON.parse(sessionStorage.getItem('nvlsm')||'null');}catch(e){}
 if(ls&&ls.z){var li=(L.flags||[]).map(function(f){var v=ls.z[f[0]]||'nod';return '<li><b>'+esc(f[1])+'</b> '+esc((L.lab||{})[v]||v)+'</li>';}).join('');
  box.innerHTML='<p><b>'+esc(ls.title||u.k_untitled)+'</b>'+(ls.stage?' · '+esc((L.stage||{})[ls.stage]||ls.stage):'')+'</p><ul class="zl">'+li+'</ul><p class="btns"><a class="btn p" href="'+pre+'/mvp/lsm/?from=submit#selfcheck">'+esc(u.k_cont)+'</a><a class="btn s" href="'+pre+'/submit/?from=lsm">'+esc(u.k_sub)+'</a></p><p class="note">'+esc(u.k_note)+'</p>';}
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
