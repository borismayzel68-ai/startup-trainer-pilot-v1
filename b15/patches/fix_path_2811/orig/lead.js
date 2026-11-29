(function(){
var C=window.NVFORM,L=window.NVL;if(!C||!L)return;
var form=document.getElementById('nv-form');if(!form)return;
var kind=form.getAttribute('data-kind');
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
  if(!gs||!rl){need.hidden=false;return;}
  v.goal=C.goal_map[gs.value]||gs.value;v.role=rl;v.technology_id=card||'none';v.requested_category=val('dir');v.message=val('message');
  if(gs.value==='license'||gs.value==='option'){v.message=['[rights_terms v1] запрос условий, не оферта','territory='+(val('territory')||'—'),'territory_text='+(val('territory_text')||'—'),'option_term='+(val('option_term')||'discuss')].join('\n')+(v.message?'\n'+v.message:'');}}
 else{var sr=checked('srole')[0]||'',dir=val('dir'),ti=val('title'),res=val('result');
  if(!sr||!dir||!ti||!res||!form.querySelector('[name=consent]').checked){need.hidden=false;return;}
  var docs=['ip','tech','clin','reg','com'].map(function(k){return k+'='+(val('doc_'+k)||'nod');}).join(',');
  var lines=['[card_draft v1]','role='+sr,'title='+ti,'result='+res,'for_whom='+val('whom'),'pain='+val('pain'),
   'benefits='+[val('ben1'),val('ben2'),val('ben3')].filter(Boolean).join(' | '),'stage='+val('stage'),'pilot='+val('trk'),
   'formats='+checked('fmt').join(','),'docs='+docs,'consent_review=yes','publish='+((form.querySelector('[name=publish]:checked')||{}).value||'after_meeting'),'link='+val('link')];
  v.goal=C.goal_map.submit;v.role=(sr==='researcher'?'researcher':'developer')+':'+sr;v.technology_id=card||'new';v.requested_category=dir;v.message=lines.join('\n');}
 var ct=window.NVContact?NVContact.get():'';if(ct===null)return;if(ct)v.message=NVContact.prefix(ct,v.message);
 v.lead_id=leadId(v.technology_id,v.goal);v.source_page=location.pathname+location.search;v.is_test=isTest?'yes':'no';
 var body=new URLSearchParams();for(var k in C.entries){body.append(C.entries[k],v[k]==null?'':String(v[k]));}
 btn.disabled=true;btn.textContent=L.i_sending;
 var done=function(){if(window.NVDraft)NVDraft.clear();msgOk.textContent=(kind==='lead'?L.i_ok:L.s2_ok).replace('{id}',v.lead_id);msgOk.hidden=false;
 if(kind!=='lead'&&L.lsm){try{var zz={};['ip','tech','clin','reg','com'].forEach(function(k){zz[k]=val('doc_'+k)||'nod';});sessionStorage.setItem('nvlsm',JSON.stringify({title:val('title'),stage:val('stage'),dir:val('dir'),z:zz}));}catch(e){}
  var nx=document.getElementById('nv-tolsm');if(nx)nx.hidden=false;}btn.textContent=kind==='lead'?L.i_send:L.s2_send;form.setAttribute('data-sent',v.lead_id);};
 fetch(C.form_action,{method:'POST',mode:'no-cors',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:body.toString()}).then(done).catch(function(){btn.disabled=false;btn.textContent=kind==='lead'?L.i_send:L.s2_send;msgOk.hidden=true;if(window.NVDraft)NVDraft.fail(btn,v);});
});
})();
