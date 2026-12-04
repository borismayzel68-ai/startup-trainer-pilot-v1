(function(){
/* b15 П1/П2/П3 (док. 70 §3): черновик при сбое сети, шаг регуляторики по направлению, основание E по зоне, «Чего карта не доказывает», «Скопировать план» */
var L=window.NVL,C=window.NVFORM;if(!L||!L.lsm)return;var M=L.lsm;
var form=document.getElementById('nv-lsm');if(!form)return;
function el(n){return form.elements.namedItem(n);}
var out=document.getElementById('nv-lout'),send=document.getElementById('nv-lsend'),built=null;
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]});}
function qs(n){try{return new URLSearchParams(location.search).get(n)||'';}catch(e){return '';}}
var Z=L.flags.map(function(x){return x[0];}),ZN={};L.flags.forEach(function(x){ZN[x[0]]=x[1];});
var isTest=qs('test')==='1'||qs('card')===(C&&C.test_id);var tn=document.getElementById('nv-testnote');if(tn)tn.hidden=!isTest;
function state(){var st={title:el('title').value.trim(),stage:el('stage').value,dir:el('dir').value,z:{},d:{}};
 Z.forEach(function(k){var d=[].map.call(form.querySelectorAll('input[name=d_'+k+']:checked'),function(x){return +x.value;});var c=form.querySelector('input[name=c_'+k+']').checked;
  st.d[k]=d;st.z[k]=d.length?'doc':(c?'word':'nod');});return st;}
function fl(a){return a.length?a.map(function(f){return '<span class="fc">'+esc(L.fmt[f]||f)+'</span>';}).join(' '):'';}
function build(){var st=state(),p=window.NVPLAN(st.z,st.stage,st.dir);built={st:st,p:p};
 var map='<h3>'+esc(M.map_h)+'</h3><ul class="gmap">'+Z.map(function(k){return '<li class="f-'+st.z[k]+'" data-z="'+k+'"><span>'+esc(ZN[k])+'</span><b>'+esc(L.lab[st.z[k]])+'</b><small class="ev">'+esc(M.e_pre)+' '+esc(M.e_lab[st.z[k]])+'</small></li>';}).join('')+'</ul><p class="small evnote">'+esc(M.e_note)+'</p>';
 var now='<p class="now"><b>'+esc(M.now_h)+':</b> '+(p.now.length?fl(p.now):esc(M.now_none))+'</p>';
 var plan='';
 if(!p.steps.length)plan='<p class="done">'+esc(M.done)+'</p>';
 else plan='<h3>'+esc(M.plan_h)+'</h3><ol class="plan" id="nv-lplan">'+p.steps.map(function(s,i){
  return '<li class="'+(i===0?'first':'')+'" data-z="'+s.z+'">'+(i===0?'<em>'+esc(M.first)+'</em>':'')+'<b>'+esc(M.step)+' '+(i+1)+' · '+esc(ZN[s.z])+'</b><span class="doc">'+esc(s.doc)+(s.st==='word'?' — '+esc(M.confirm):'')+'</span><span class="op">'+esc(M.opens)+': '+(s.opens.length?fl(s.opens):esc(M.more))+'</span></li>';}).join('')+'</ol>'+
  '<p class="after"><b>'+esc(M.after_h)+':</b> '+fl(p.after)+'</p>';
 var np='<div class="npbox" id="nv-lnp"><h3>'+esc(M.np_h)+'</h3><ul>'+M.np.map(function(x){return '<li>'+esc(x)+'</li>';}).join('')+'</ul></div><p><button type="button" class="btn o" id="nv-lcopy">'+esc(M.copy)+'</button> <a class="btn s" id="nv-lpass" href="/mvp/lsm/project/?from=lsm">'+esc(M.to_pass)+'</a></p>';
 out.innerHTML=map+now+plan+np;out.hidden=false;send.hidden=false;
 try{/* b22.8: id проекта, чтобы кабинет не брал паспорт чужого проекта */var pv=null;try{pv=JSON.parse(sessionStorage.getItem('nvlsm')||'null');}catch(e){}var nt=function(x){return String(x||'').trim().toLowerCase().replace(/\s+/g,' ');};var pid=(pv&&pv.pid&&nt(pv.title)===nt(st.title))?pv.pid:('p-'+Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,8));sessionStorage.setItem('nvlsm',JSON.stringify({pid:pid,title:st.title,stage:st.stage,dir:st.dir,z:st.z}));}catch(e){}
 return built;}
function planText(){if(!built)return '';var st=built.st,p=built.p,o=[M.copy_h+(st.title?' · '+st.title:''),M.copy_st+': '+(st.stage||'—')+' · '+M.copy_dir+': '+((L.dir||{})[st.dir]||'—'),'',M.map_h+':'];
 Z.forEach(function(k){o.push('· '+ZN[k]+': '+L.lab[st.z[k]]+' ('+M.e_pre+' '+M.e_lab[st.z[k]]+')');});o.push(M.e_note,'');
 if(p.steps.length){o.push(M.plan_h+':');p.steps.forEach(function(s,i){o.push((i+1)+'. '+ZN[s.z]+': '+s.doc+(s.st==='word'?' — '+M.confirm:'')+(s.opens.length?' → '+M.opens+': '+s.opens.map(function(f){return L.fmt[f]||f;}).join(', '):''));});}else o.push(M.done);
 o.push('',M.np_h+':');M.np.forEach(function(x){o.push('· '+x);});return o.join('\n');}
out.addEventListener('click',function(ev){if(!ev.target||ev.target.id!=='nv-lcopy')return;var t=planText(),b=ev.target;
 function okc(){b.textContent=M.copied;setTimeout(function(){b.textContent=M.copy;},2500);}
 function fb(){var a=document.createElement('textarea');a.value=t;a.setAttribute('readonly','');a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();try{document.execCommand('copy');}catch(e){}a.remove();okc();}
 try{if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(okc,fb);else fb();}catch(e){fb();}});
document.getElementById('nv-lbuild').addEventListener('click',function(){build();out.scrollIntoView({behavior:'smooth',block:'nearest'});});
form.addEventListener('change',function(){if(built)build();});
document.getElementById('nv-lex').addEventListener('click',function(){var X=window.NVLSMEX;[].forEach.call(form.querySelectorAll('input[type=checkbox]'),function(b){if(b.id!=='nv-lconsent')b.checked=false;});el('title').value=X.title;el('stage').value=X.stage;el('dir').value=X.dir;
 Object.keys(X.d).forEach(function(k){X.d[k].forEach(function(i){var b=form.querySelector('input[name=d_'+k+'][value="'+i+'"]');if(b)b.checked=true;});});
 Object.keys(X.c).forEach(function(k){form.querySelector('input[name=c_'+k+']').checked=true;});build();});
form.addEventListener('reset',function(){built=null;setTimeout(function(){out.hidden=true;send.hidden=true;},0);});
// из «Добавить технологию»: статусы зон переносятся в самопроверку
if(qs('from')==='submit'){try{var s=JSON.parse(sessionStorage.getItem('nvlsm')||'null');if(s){if(s.title)el('title').value=s.title;if(s.stage)el('stage').value=s.stage;if(s.dir)el('dir').value=s.dir;
 Z.forEach(function(k){var v=(s.z||{})[k];if(v==='doc'){var b=form.querySelectorAll('input[name=d_'+k+']');b[b.length-1].checked=true;}else if(v==='word')form.querySelector('input[name=c_'+k+']').checked=true;});build();}}catch(e){}}
function stamp(){var d=new Date(),p=function(n){return(n<10?'0':'')+n;};return d.getFullYear()+p(d.getMonth()+1)+p(d.getDate());}
function r4(){var a=new Uint32Array(1);if(window.crypto&&crypto.getRandomValues)crypto.getRandomValues(a);else a[0]=Math.floor(Math.random()*1e9);return('000'+(a[0]%10000)).slice(-4);}
form.addEventListener('submit',function(ev){ev.preventDefault();var need=document.getElementById('nv-lneed');need.hidden=true;
 if(!built||!document.getElementById('nv-lconsent').checked){need.hidden=false;return;}
 var ct=window.NVContact?NVContact.get():'';if(ct===null)return;
 var b=build(),st=b.st,p=b.p;
 var zl=Z.map(function(k){return k+':'+st.z[k]+(st.d[k].length?'('+st.d[k].map(function(i){return M.docs[k][i];}).join('; ')+')':'');}).join(' | ');
 var lines=['[lsm_selfcheck v1]','applicant='+(qs('role')||'developer'),'title='+(st.title||'—'),'stage='+(st.stage||'—'),'dir='+(st.dir||'—'),'zones='+zl,
  'gaps='+p.steps.map(function(s){return s.z;}).join(','),'plan='+p.steps.map(function(s,i){return (i+1)+'.'+s.z+': '+s.doc+(s.opens.length?' → '+s.opens.join(','):'');}).join(' | '),
  'next='+(p.steps[0]?p.steps[0].z+': '+p.steps[0].doc:'none'),'formats_now='+p.now.join(','),'formats_after='+p.after.join(','),'comment='+document.getElementById('nv-lmsg').value.trim(),'consent_review=yes'];
 if(ct)lines.unshift('Контакт: '+ct,'consent_contact=yes');
 var tid=qs('card')||'new',goal=(C.goal_map&&C.goal_map.lsm)||'lsm_request',k='nvlead:'+tid+':'+goal,id;
 try{id=sessionStorage.getItem(k);if(!id){id='NV-'+stamp()+'-'+r4();sessionStorage.setItem(k,id);}}catch(e){id='NV-'+stamp()+'-'+r4();}
 var v={lead_id:id,technology_id:tid,goal:goal,role:'developer',requested_category:st.dir,source_page:location.pathname+location.search,message:lines.join('\n'),is_test:isTest?'yes':'no'};
 var body=new URLSearchParams();for(var e in C.entries){body.append(C.entries[e],v[e]==null?'':String(v[e]));}
 var btn=document.getElementById('nv-lsubmit');btn.disabled=true;btn.textContent=M.sending;
 var done=function(){if(window.NVDraft)NVDraft.clear();var ok=document.getElementById('nv-lok');ok.textContent=M.ok.replace('{id}',id);ok.hidden=false;btn.textContent=M.send;document.getElementById('nv-lnext').hidden=false;form.setAttribute('data-sent',id);};
 fetch(C.form_action,{method:'POST',mode:'no-cors',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:body.toString()}).then(done).catch(function(){btn.disabled=false;btn.textContent=M.send;var ok=document.getElementById('nv-lok');if(ok)ok.hidden=true;if(window.NVDraft)NVDraft.fail(btn,v);});});
})();
