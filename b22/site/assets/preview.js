(function(){
var L=window.NVL,f=document.getElementById('nv-form'),b=document.getElementById('nv-pvbody');if(!L||!f||!b||f.getAttribute('data-kind')!=='submit2')return;
var X=L.fx||{};
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
function v(n){var e=f.querySelector('[name='+n+']');return e?String(e.value||'').trim():'';}
function draw(){
 var h='',d=v('dir'),st=v('stage');
 if(d||st)h+='<p>'+(d?'<span class="pp">'+esc((L.dir||{})[d]||d)+'</span>':'')+(st?'<span class="pp">'+esc((L.stage||{})[st]||st)+'</span>':'')+'</p>';
 var r=v('result');h+=r?'<h4>'+esc(r)+'</h4>':'<h4 class="ph">'+esc(X.pv_ph||'')+'</h4>';
 if(v('whom'))h+='<p><b>'+esc(L.f_whom)+':</b> '+esc(v('whom'))+'</p>';
 if(v('pain'))h+='<p><b>'+esc(L.f_pain)+':</b> '+esc(v('pain'))+'</p>';
 var bn=['ben1','ben2','ben3'].map(v).filter(Boolean);if(bn.length)h+='<ul>'+bn.map(function(x){return '<li>'+esc(x)+'</li>';}).join('')+'</ul>';
 var fm=[].map.call(f.querySelectorAll('input[name=fmt]:checked'),function(x){return (L.fmt||{})[x.value]||x.value;});
 if(fm.length)h+='<p><b>'+esc(L.f_fmt)+':</b> '+fm.map(esc).join(' · ')+'</p>';
 h+='<ul class="z">'+(L.flags||[]).map(function(z){var s=v('doc_'+z[0])||'nod';return '<li data-z="'+z[0]+'"><b>'+esc(z[1])+'</b> '+esc((L.lab||{})[s]||s)+'</li>';}).join('')+'</ul>';
 b.innerHTML=h;}
f.addEventListener('input',draw);f.addEventListener('change',draw);draw();
})();
