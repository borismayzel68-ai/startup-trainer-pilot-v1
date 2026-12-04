/* b14 · правила плана LSM (b15 П2: для ухода и ветеринарии регуляторный шаг без класса медизделия) (методика паспорта): порядок зон по стадии, первый открытый — самый дешёвый следующий документ; форматы сделки — по зонам, которые покупатель формата смотрит первыми. */
(function(){
window.NVPLAN=function(f5,stage,dir){var M=window.NVL&&window.NVL.lsm;if(!M)return null;
 var prio=(!stage||M.early.indexOf(stage)>=0)?M.prio_early:M.prio_late,have={},steps=[],seen=[];
 prio.forEach(function(z){if(f5[z]==='doc')have[z]=true;});
 function ready(){return M.fmt_order.filter(function(f){return M.unlock[f].every(function(z){return have[z];});});}
 var now=ready();seen=now.slice();
 prio.forEach(function(z){if(f5[z]==='doc')return;have[z]=true;var r=ready(),op=r.filter(function(f){return seen.indexOf(f)<0;});seen=seen.concat(op);
  steps.push({z:z,st:f5[z]||'nod',doc:(z==='reg'&&M.reg_dir&&M.reg_dir[dir])||(window.NVL.cheap||{})[z]||M.docs[z][0],opens:op});});
 return {prio:prio,steps:steps,now:now,after:seen};};
})();
