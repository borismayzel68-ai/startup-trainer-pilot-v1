(function(){
var L=window.NVL;if(!L)return;
var grid=document.getElementById('nv-grid'),detail=document.getElementById('nv-detail');if(!grid&&!detail)return;
var P=new URLSearchParams(location.search);
var st={q:'',dir:'all',stage:'all',trk:'all',doc:{},lens:'all',view:'cards'};
var CARDS=[],PEND=[];
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]});}
function low(s){return String(s||'').toLowerCase();}
function did(id){return L.lang==='ru'?id:String(id).replace('П','P');}
var LROLE={investor:'investor',clinic:'clinic',pharma:'pharma',dev:'developer',sci:'researcher'};
function inv(goal,card,role){if(goal==='submit')return L.pre+'/submit/'+(role==='researcher'?'?role=researcher':'');return L.pre+'/invitation/?goal='+goal+(card?'&card='+encodeURIComponent(card):'')+(role?'&role='+role:'');}
var FOCUS={investor:['ip','com'],clinic:['clin','reg'],pharma:['ip','reg'],dev:[],sci:['tech','clin']};
function sales(c){var s=(c.sales&&c.sales[L.lang])||{};return {h:s.headline||c.desc[L.lang],whom:s.whom||c.whom[L.lang],pain:s.pain||'',ben:(s.benefits||[]).slice(0,3),proof:s.proof||'',doubt:s.doubt||'',fmt:s.formats||[],cta:s.cta||''};}
function passport(c,open){var f=FOCUS[st.lens]||[];
 var fl=L.flags.map(function(x){var v=c.f5[x[0]];return '<li class="f-'+v+(f.indexOf(x[0])>=0?' foc':'')+'"><span>'+esc(x[1])+'</span><b>'+esc(L.lab[v])+'</b></li>';}).join('');
 var rel=L.rel[c.rel3];
 return '<details class="pass"'+(open?' open':'')+'><summary>'+esc(L.passport)+'</summary><ul class="flags">'+fl+'</ul>'+
 '<p class="res">'+esc(L.c_res)+': <b>'+esc(L.res[c.res5])+'</b>'+(rel!=='—'?' · '+esc(L.c_rel)+': <b>'+esc(rel)+'</b>':'')+'</p>'+
 (c.why?'<p class="why"><b>'+esc(L.c_why)+':</b> '+esc(c.why[L.lang])+'</p>':'')+
 valUp(c)+'<p class="m"><a href="'+L.pre+'/showcase/method/">'+esc(L.c_meth)+' →</a></p></details>';}
function valUp(c){var M=L.lsm,p=window.NVPLAN&&window.NVPLAN(c.f5,c.stage,c.dir);if(!M||!p)return '';
 var fl=function(a){return a.map(function(f){return '<span class="fc">'+esc(L.fmt[f]||f)+'</span>';}).join(' ');};
 var zn={};L.flags.forEach(function(x){zn[x[0]]=x[1];});
 var body=p.steps.length?'<ol>'+p.steps.slice(0,3).map(function(s,i){return '<li'+(i===0?' class="first"':'')+'><b>'+esc(zn[s.z])+':</b> '+esc(s.doc)+(s.st==='word'?' — '+esc(M.confirm):'')+(s.opens.length?'<span class="op">'+esc(M.opens)+': '+fl(s.opens)+'</span>':'')+'</li>';}).join('')+'</ol>':'<p>'+esc(M.card_done)+'</p>';
 return '<div class="valup" data-next="'+esc(p.steps[0]?p.steps[0].z:'')+'"><h4>'+esc(M.card_h)+'</h4>'+body+'<p class="m"><a href="'+L.pre+'/mvp/lsm/">'+esc(M.card_link)+' →</a></p></div>';}
function ctas(c,s){var lc=L.lens_cta[st.lens],r=LROLE[st.lens]||'';
 if(lc)return '<a class="btn b" data-cta="deal" href="'+inv(lc[0][0],lc[0][0]==='submit'?'':c.id,r)+'">'+esc(lc[0][1])+'</a><a class="btn o" data-cta="mat" href="'+(lc[1][0]==='lsmplan'?L.pre+'/mvp/lsm/?card='+encodeURIComponent(c.id)+'#selfcheck':inv(lc[1][0],c.id,r))+'">'+esc(lc[1][1])+'</a>';
 return '<a class="btn b" data-cta="deal" href="'+inv('pilot',c.id)+'">'+esc(s.cta||L.c_deal)+'</a><a class="btn o" data-cta="mat" href="'+inv('investor',c.id)+'">'+esc(L.c_mat)+'</a>';}
function lensLine(c){if(st.lens==='all'||!L.lens_line[st.lens])return '';var t='';
 if(st.lens==='investor')t=L.c_res+': '+L.res[c.res5]+(L.rel[c.rel3]!=='—'?' · '+L.c_rel+': '+L.rel[c.rel3]:'')+' · '+L.flags[0][1]+': '+L.lab[c.f5.ip]+' · '+L.flags[4][1]+': '+L.lab[c.f5.com];
 else if(st.lens==='clinic')t=L.c_pilot+': '+L.trk[c.track]+' · '+L.flags[2][1]+': '+L.lab[c.f5.clin]+' · '+L.flags[3][1]+': '+L.lab[c.f5.reg];
 else if(st.lens==='pharma')t=L.flags[0][1]+': '+L.lab[c.f5.ip]+' · '+L.flags[3][1]+': '+L.lab[c.f5.reg];
 else if(st.lens==='dev')t=L.c_next+': '+L.cheap[c.gap5||''];
 else if(st.lens==='sci')t=L.flags[1][1]+': '+L.lab[c.f5.tech]+' · '+L.flags[2][1]+': '+L.lab[c.f5.clin];
 return '<p class="lensl"><b>'+esc(L.lens_line[st.lens])+':</b> '+esc(t)+'</p>';}
function shareHTML(c,s){var X=L.fx||{};if(!X.share)return '';var u=location.origin+L.pre+'/card/?id='+encodeURIComponent(c.id),t=String(X.share_t||'').replace('{id}',c.id).replace('{h}',s.h||''),U=encodeURIComponent(u),T=encodeURIComponent(t);
 var a=function(h,n){return '<a href="'+h+'" target="_blank" rel="noopener">'+n+'</a>';};
 return '<p class="share" data-share="'+esc(c.id)+'"><span>'+esc(X.share)+'</span>'+a('https://t.me/share/url?url='+U+'&amp;text='+T,'Telegram')+a('https://wa.me/?text='+T+'%20'+U,'WhatsApp')+a('https://www.linkedin.com/sharing/share-offsite/?url='+U,'LinkedIn')+a('https://vk.com/share.php?url='+U+'&amp;comment='+T,'VK')+'<button type="button" data-copy="'+esc(u)+'">'+esc(X.copy)+'</button></p>';}
document.addEventListener('click',function(ev){var bt=ev.target.closest&&ev.target.closest('[data-copy]');if(!bt)return;var u=bt.getAttribute('data-copy'),X=L.fx||{};var ok=function(){bt.textContent=X.copied||'OK';};try{navigator.clipboard.writeText(u).then(ok,ok);}catch(e){ok();}});
function cardHTML(c,open){var s=sales(c);
 var fm=s.fmt.length?s.fmt:[];
 return '<li class="card" id="'+esc(c.id)+'" data-id="'+esc(c.id)+'">'+
 '<span class="id">'+esc(did(c.id))+' · '+esc(L.dir[c.dir])+'</span>'+
 '<h3>'+esc(s.h)+'</h3>'+
 '<p class="val"><b>'+esc(L.f_whom)+':</b> '+esc(s.whom)+'</p>'+
 (s.pain?'<p class="pain"><b>'+esc(L.f_pain)+':</b> '+esc(s.pain)+'</p>':'')+
 (s.ben.length?'<ul class="ben">'+s.ben.map(function(b){return '<li>'+esc(b)+'</li>';}).join('')+'</ul>':'')+
 (s.proof?'<p class="proof"><b>'+esc(L.f_proof)+':</b> '+esc(s.proof)+'</p>':'')+
 (s.doubt?'<p class="doubt"><b>'+esc(L.f_doubt)+':</b> '+esc(s.doubt)+'</p>':'')+
 (fm.length?'<p class="fmt"><b>'+esc(L.f_fmt)+':</b> '+fm.map(function(x){return '<span>'+esc(L.fmt[x]||x)+'</span>';}).join('')+'</p>':'')+
 '<p class="meta"><b>'+esc(L.c_pilot)+':</b> '+esc(L.trk[c.track])+' · <b>'+esc(L.c_stage)+':</b> '+esc(L.stage[c.stage])+'</p>'+
 lensLine(c)+
 '<p class="next"><b>'+esc(L.c_next)+':</b> '+esc(L.cheap[c.gap5||''])+'</p>'+shareHTML(c,s)+
 '<div class="act">'+ctas(c,s)+'</div>'+passport(c,open)+
 (open?'':'<p class="m"><a href="'+L.pre+'/card/?id='+encodeURIComponent(c.id)+'">'+esc(L.detail)+' →</a></p>')+'</li>';}
function match(c){
 if(st.dir!=='all'&&c.dir!==st.dir)return false;
 if(st.stage!=='all'&&c.stage!==st.stage)return false;
 if(st.trk!=='all'&&c.track!==st.trk)return false;
 for(var k in st.doc){if(st.doc[k]&&c.f5[k]!=='doc')return false;}
 if(st.q){var s=sales(c);var h=low([c.id,did(c.id),c.desc[L.lang],c.desc.ru,s.h,s.whom,s.pain,s.ben.join(' '),c.whom[L.lang],L.dir[c.dir],L.stage[c.stage],L.trk[c.track]].join(' '));
  var ws=low(st.q).split(/\s+/).filter(Boolean);for(var i=0;i<ws.length;i++){if(h.indexOf(ws[i])<0)return false;}}
 return true;}
function tableHTML(out){var th=L.th.map(function(t){return '<th scope="col">'+esc(t)+'</th>';}).join('');
 var rows=out.slice().sort(function(a,b){return parseInt(a.id.replace(/\D/g,''),10)-parseInt(b.id.replace(/\D/g,''),10);}).map(function(c){
 return '<tr><td>'+esc(did(c.id))+'</td><td>'+esc(sales(c).h)+'</td><td>'+esc(L.dir[c.dir])+'</td><td>'+esc(L.stage[c.stage])+'</td><td>'+esc(L.trk[c.track])+'</td>'+
 ['ip','tech','clin','reg','com'].map(function(k){return '<td class="f-'+c.f5[k]+'">'+esc(L.lab[c.f5[k]])+'</td>';}).join('')+
 '<td>'+esc(L.res[c.res5])+'</td><td>'+esc(L.rel[c.rel3])+'</td><td>'+esc(L.cheap[c.gap5||''])+'</td><td><a href="'+L.pre+'/card/?id='+encodeURIComponent(c.id)+'">'+esc(L.th_open)+'</a></td></tr>';}).join('');
 return '<table class="sum"><thead><tr>'+th+'</tr></thead><tbody>'+rows+'</tbody></table>';}
var cnt=document.getElementById('nv-count'),none=document.getElementById('nv-none'),tbl=document.getElementById('nv-table');
function render(){if(!grid)return;var out=CARDS.filter(match);
 grid.hidden=st.view!=='cards';tbl.hidden=st.view!=='table';document.getElementById('nv-tblnote').hidden=st.view!=='table';
 if(st.view==='cards')grid.innerHTML=out.map(function(c){return cardHTML(c,false);}).join('');else tbl.innerHTML=tableHTML(out);
 cnt.textContent=L.count.replace('{n}',out.length).replace('{t}',CARDS.length);none.hidden=out.length>0;
 grid.setAttribute('data-shown',out.length);tbl.setAttribute('data-shown',out.length);
 var ln=document.getElementById('nv-lensnote');ln.textContent=L.lens_note[st.lens]||'';ln.hidden=!L.lens_note[st.lens];
 var la=document.getElementById('nv-lensadd');la.hidden=!(st.lens==='dev'||st.lens==='sci');
 var lb=document.getElementById('nv-lensadd-btn');if(lb)lb.href=L.pre+'/submit/'+(st.lens==='sci'?'?role=researcher':'');}
function press(group,val){[].forEach.call(document.querySelectorAll('[data-g="'+group+'"]'),function(x){x.setAttribute('aria-pressed',x.getAttribute('data-v')===val?'true':'false');});}
function bindChips(group,key){[].forEach.call(document.querySelectorAll('[data-g="'+group+'"]'),function(b){b.addEventListener('click',function(){st[key]=b.getAttribute('data-v');press(group,st[key]);render();});});}
if(grid){
bindChips('dir','dir');bindChips('stage','stage');bindChips('trk','trk');bindChips('lens','lens');bindChips('view','view');
[].forEach.call(document.querySelectorAll('[data-g="doc"]'),function(b){b.addEventListener('click',function(){var k=b.getAttribute('data-v');st.doc[k]=!st.doc[k];b.setAttribute('aria-pressed',st.doc[k]?'true':'false');render();});});
var q=document.getElementById('nv-q');q.addEventListener('input',function(){st.q=q.value.trim();render();});
var hq=document.getElementById('nv-hq'),hf=document.getElementById('nv-hform');
if(hf)hf.addEventListener('submit',function(e){e.preventDefault();q.value=hq.value;st.q=hq.value.trim();render();document.getElementById('vitrina').scrollIntoView({behavior:'smooth'});});
if(hq)hq.addEventListener('input',function(){q.value=hq.value;st.q=hq.value.trim();render();});
document.getElementById('nv-reset').addEventListener('click',function(){var lens=st.lens,view=st.view;st={q:'',dir:'all',stage:'all',trk:'all',doc:{},lens:lens,view:view};q.value='';if(hq)hq.value='';
 ['dir','stage','trk'].forEach(function(g){press(g,'all');});[].forEach.call(document.querySelectorAll('[data-g=doc]'),function(x){x.setAttribute('aria-pressed','false');});render();});
var pb=document.getElementById('nv-pend-btn'),pbox=document.getElementById('nv-pend');
pb.addEventListener('click',function(){var open=pbox.hidden;pbox.hidden=!open;pb.textContent=open?L.pend_hide:L.pend_btn.replace('{n}',PEND.length);pb.setAttribute('aria-expanded',open?'true':'false');
 if(open&&!pbox.getAttribute('data-done')){pbox.querySelector('ul').innerHTML=PEND.map(function(p){return '<li><span><b>'+esc(did(p.id))+'</b> · '+esc(L.pend[p.status]||p.status)+'</span><a href="'+inv('request',p.id)+'">'+esc(L.pend_cta)+'</a></li>';}).join('');pbox.setAttribute('data-done','1');}});
}
fetch('/assets/cards.json').then(function(r){return r.json();}).then(function(d){CARDS=d.cards;PEND=d.pending;
 if(detail){var id=P.get('id')||'';var c=CARDS.filter(function(x){return x.id===id||did(x.id)===id;})[0];
  detail.innerHTML=c?'<ul class="grid-c one">'+cardHTML(c,true)+'</ul>':'<div class="cardnone" role="alert"><p><b>'+esc(L.card_none)+'</b></p><p class="btns"><a class="btn p" href="'+L.pre+'/submit/">'+esc(L.nf_btn)+'</a> <a class="btn o" href="'+L.pre+'/#vitrina">'+esc(String(L.card_back||'').replace(/^[←\s]+/,''))+'</a></p></div>';if(c)document.title=did(c.id)+' · '+sales(c).h+' — Nocvela';return;}
 pb.textContent=L.pend_btn.replace('{n}',PEND.length);
 if(P.get('q')){q.value=P.get('q');if(hq)hq.value=P.get('q');st.q=P.get('q');}
 ['dir','stage','trk','lens','view'].forEach(function(k){var v=P.get(k);if(v){st[k]=v;press(k,v);}});
 (P.get('doc')||'').split(',').filter(Boolean).forEach(function(k){st.doc[k]=true;var b=document.querySelector('[data-g=doc][data-v="'+k+'"]');if(b)b.setAttribute('aria-pressed','true');});
 render();
 if(location.hash){var el=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(el)el.scrollIntoView();}})
 .catch(function(){if(cnt)cnt.textContent='—';});
})();
