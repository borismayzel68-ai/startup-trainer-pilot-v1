// Исполняет оригинальные contact.js + lead.js в Node VM; DOM — заглушка, fetch подменён (сети нет). Только синтетика.
const fs=require('fs'),vm=require('vm');
const [,, root, withConsent, unique]=process.argv;
const rd=f=>fs.readFileSync(root+'/'+f,'utf8');
function mkEl(o){const e=Object.assign({hidden:false,style:{},classList:{add(){},remove(){}},value:'',checked:false,textContent:'',
 setAttribute(){},removeAttribute(){},getAttribute(k){return this.attrs&&this.attrs[k]||null},addEventListener(k,f){(this.h=this.h||{})[k]=f},
 querySelector(){return null},querySelectorAll(){return []},insertBefore(){},appendChild(){},remove(){},closest(){return null},
 parentNode:{querySelector(){return null},appendChild(){},querySelectorAll(){return[]},insertBefore(){}},focus(){},options:[]},o||{});return e;}
const F={title:'T-SYN',result:'R-SYN',dir:'d1',message:unique,whom:'',pain:'',ben1:'',ben2:'',ben3:'',stage:'',trk:'',link:'https://example.test/x'};
const els={};
const form=mkEl({attrs:{'data-kind':'submit2'},
 querySelector(s){let m;if((m=/^\[name=(\w+)\]$/.exec(s)))return m[1]==='consent'?mkEl({checked:true}):mkEl({value:F[m[1]]||''});
  if(/srole/.test(s)&&/checked/.test(s))return null;return null;},
 querySelectorAll(s){if(/input\[name=srole\]:checked/.test(s))return[mkEl({value:'developer'})];return[];}});
els['nv-form']=form;els['nv-contact']=mkEl({value:'syn@example.test'});els['nv-pdconsent']=mkEl({checked:withConsent==='1'});
['nv-ok','nv-need','nv-cneed'].forEach(i=>els[i]=mkEl());
form.querySelector0=form.querySelector;
const btnEl=mkEl();const oq=form.querySelector;
form.querySelector=function(s){if(s==='button[type=submit]')return btnEl;return oq.call(this,s);};
const calls=[];
const win={NVFORM:{form_action:'https://example.test/formResponse',test_id:'x',goal_map:{submit:'submit'},
 entries:{lead_id:'e1',technology_id:'e2',goal:'e3',role:'e4',requested_category:'e5',message:'e6',source_page:'e7',is_test:'e8'}},
 NVL:new Proxy({},{get:(t,k)=>String(k)}),addEventListener(){},crypto:{getRandomValues(a){a[0]=1}}};
const doc={querySelectorAll:()=>[],querySelector:()=>null,documentElement:{lang:'ru'},getElementById:i=>els[i]||null,createElement:()=>mkEl(),body:mkEl(),addEventListener(){},hidden:false};
const ctx={window:win,document:doc,location:{pathname:'/submit/',search:''},URLSearchParams,Uint32Array,Date,Math,JSON,String,
 localStorage:{getItem:()=>null,setItem(){},removeItem(){}},sessionStorage:{getItem:()=>null,setItem(){},removeItem(){}},
 fetch:(u,o)=>{calls.push({u,o});return Promise.resolve();},console};
ctx.self=win;Object.assign(win,{document:doc,location:ctx.location,localStorage:ctx.localStorage,sessionStorage:ctx.sessionStorage});
Object.assign(ctx,{NVFORM:win.NVFORM,NVL:win.NVL,crypto:win.crypto,addEventListener(){}});ctx.window=ctx;vm.createContext(ctx);
for(const f of['contact.js','lead.js'])vm.runInContext(rd(f),ctx,{filename:f});
form.h.submit({preventDefault(){}});
setTimeout(()=>{const out={calls:calls.length};if(calls.length){const b=new URLSearchParams(calls[0].o.body);out.method=calls[0].o.method;out.mode=calls[0].o.mode;out.fields=[...b.keys()].length;out.message=b.get('e6');out.is_test=b.get('e8');out.source_page=b.get('e7');}
 console.log(JSON.stringify(out));},20);
