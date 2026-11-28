/* b13 · боковой навигатор: мобильная модальная панель, колонка на компьютере, поиск, вид по роли (без прав) */
(function(){
var S=document.getElementById('nvside');if(!S)return;
var B=document.getElementById('nvs-back'),O=document.getElementById('nvs-open'),X=document.getElementById('nvs-x'),Q=document.getElementById('nvs-q'),E=document.getElementById('nvs-empty'),GL=document.getElementById('nvs-groups');
var mq=window.matchMedia('(min-width:1024px)'),body=document.body,last=null;
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v);}catch(e){return null;}}
function others(){return Array.prototype.filter.call(body.children,function(el){return el!==S&&el!==B&&el.tagName!=='SCRIPT';});}
function setInert(on){others().forEach(function(el){if(on){el.setAttribute('inert','');el.setAttribute('aria-hidden','true');}else{el.removeAttribute('inert');el.removeAttribute('aria-hidden');}});}
function isOpen(){return S.classList.contains('open');}
function openM(){last=document.activeElement;S.classList.add('open');S.setAttribute('role','dialog');S.setAttribute('aria-modal','true');B.hidden=false;O&&O.setAttribute('aria-expanded','true');setInert(true);body.style.overflow='hidden';setTimeout(function(){(Q||X).focus();},30);}
function closeM(){if(!isOpen())return;S.classList.remove('open');S.removeAttribute('role');S.removeAttribute('aria-modal');B.hidden=true;O&&O.setAttribute('aria-expanded','false');setInert(false);body.style.overflow='';(last&&last.focus?last:O).focus();}
function mode(){if(mq.matches){closeM();body.classList.add('nvs-on');}else{body.classList.remove('nvs-on');}}
O&&O.addEventListener('click',function(){isOpen()?closeM():openM();});
X.addEventListener('click',closeM);B.addEventListener('click',closeM);
(mq.addEventListener?mq.addEventListener('change',mode):mq.addListener(mode));
document.addEventListener('keydown',function(e){
 if(e.key==='Escape'){if(isOpen()){e.preventDefault();closeM();}else if(mq.matches&&S.contains(document.activeElement)){document.activeElement.blur();}}
 if(e.key==='Tab'&&isOpen()){var f=Array.prototype.filter.call(S.querySelectorAll('a[href],button,input'),function(x){return x.offsetParent!==null;});if(!f.length)return;var a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus();}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus();}}
});
function tog(btn,on){btn.setAttribute('aria-expanded',on?'true':'false');document.getElementById(btn.getAttribute('aria-controls')).hidden=!on;}
S.querySelectorAll('.nvs-gb').forEach(function(btn){btn.addEventListener('click',function(){tog(btn,btn.getAttribute('aria-expanded')!=='true');});});
/* текущая страница: раскрыть её группу */
var cur=S.querySelector('.nvs-i a[aria-current="page"]');if(cur){var g=cur.closest('.nvs-g');tog(g.querySelector('.nvs-gb'),true);}
function norm(s){return (s||'').toLowerCase().replace(/ё/g,'е');}
Q.addEventListener('input',function(){var q=norm(Q.value.trim()),any=false;
 S.querySelectorAll('.nvs-g').forEach(function(g){var gl=norm(g.querySelector('.nvs-gl').textContent),hit=false,btn=g.querySelector('.nvs-gb');
  g.querySelectorAll('.nvs-i').forEach(function(i){var m=!q||gl.indexOf(q)>=0||norm(i.textContent).indexOf(q)>=0;i.classList.toggle('nvs-hide',!m);if(m)hit=true;});
  g.classList.toggle('nvs-hide',!hit);if(q)tog(btn,hit);else tog(btn,false);if(hit)any=true;});
 E.hidden=any;});
/* вид по роли: только порядок групп */
var ORD={founder:['mine','grow','verify','solve','models','skills'],investor:['verify','models','grow','solve','skills','mine'],expert:['verify','skills','solve','models','grow','mine'],researcher:['skills','solve','grow','verify','models','mine'],buyer:['solve','grow','models','verify','skills','mine'],licensee:['grow','solve','verify','models','skills','mine']};
function role(r){var o=ORD[r];if(!o)return;o.forEach(function(k){var g=GL.querySelector('[data-g="'+k+'"]');if(g)GL.appendChild(g);});S.querySelectorAll('.nvs-chip').forEach(function(c){c.setAttribute('aria-pressed',c.getAttribute('data-role')===r?'true':'false');});ls('nv-roleview',r);}
S.querySelectorAll('.nvs-chip').forEach(function(c){c.addEventListener('click',function(){role(c.getAttribute('data-role'));});});
var rv=ls('nv-roleview');if(rv)role(rv);
mode();
})();
