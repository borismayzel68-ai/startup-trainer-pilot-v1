(function(){
function ok(v){return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)||/^@[A-Za-z0-9_]{4,32}$/.test(v)||/^(https?:\/\/)?t\.me\/[A-Za-z0-9_]{4,32}$/i.test(v);}
/* fix_path_2811 (Y7): телефон не принимаем, но говорим об этом прямо */
var LGC=(document.documentElement.lang||'ru').slice(0,2),PH={ru:'Телефон мы не принимаем: куратор отвечает только по почте или в Telegram. Укажите адрес почты или Telegram (@имя).',en:'We do not accept phone numbers: the curator replies by email or Telegram only. Enter an email address or a Telegram handle (@name).',de:'Telefonnummern nehmen wir nicht an: der Kurator antwortet nur per E-Mail oder Telegram. Geben Sie eine E-Mail-Adresse oder einen Telegram-Namen (@name) an.'};
function isPhone(v){return /^[+(]?[\d][\d\s().\-]{3,}$/.test(v)&&v.replace(/\D/g,'').length>=5;}
var NEED0=null;
window.NVContact={get:function(){var i=document.getElementById('nv-contact'),c=document.getElementById('nv-pdconsent'),w=document.getElementById('nv-cneed');if(!i)return '';
 if(w&&NEED0===null)NEED0=w.textContent;
 var v=String(i.value||'').trim(),fs=i.closest?i.closest('fieldset'):null;if(!ok(v)||!c.checked){if(w){w.textContent=(!ok(v)&&isPhone(v))?(PH[LGC]||PH.ru):NEED0;w.hidden=false;}i.setAttribute('aria-invalid',ok(v)?'false':'true');if(fs)fs.classList.add('nv-bad');(ok(v)?c:i).focus();return null;}
 if(w)w.hidden=true;i.removeAttribute('aria-invalid');if(fs)fs.classList.remove('nv-bad');return v;},
 prefix:function(v,msg){return 'Контакт: '+v+'\nconsent_contact=yes'+(msg?'\n'+msg:'');}};
})();
/* b15 П1 (док. 70 §3, D-03): при сбое сети — не «принята», а честное сообщение и черновик заявки для скачивания.
   b15 П4: проверка формулировок прямо на странице (подсказка, отправку не блокирует, ничего не отправляет). */
(function(){
var LG=(document.documentElement.lang||'ru').slice(0,2);
var T={ru:{err:'Не отправлено: нет связи с сервером заявок, заявка не принята. Проверьте сеть и нажмите кнопку ещё раз — или скачайте черновик и отправьте его позже.',dl:'Скачать черновик заявки',head:'Черновик заявки Nocvela — НЕ ОТПРАВЛЕН',
 tc:'Проверьте формулировку',tcw:'Покупатель и эксперт верят документам, а не обещаниям: лучше назвать документ или измеренный результат.',
 why:{a:'обещание результата',b:'сравнение без источника',c:'абсолютная цифра без источника',d:'продукт не заменяет специалиста',e:'лечебное обещание',f:'кем и каким документом подтверждено?'}},
 en:{err:'Not sent: no connection to the request server, the request was not received. Check your connection and press the button again — or download a draft and send it later.',dl:'Download request draft',head:'Nocvela request draft — NOT SENT',
 tc:'Check the wording',tcw:'Buyers and experts trust documents, not promises: name a document or a measured result instead.',
 why:{a:'promise of a result',b:'comparison without a source',c:'absolute figure without a source',d:'a product does not replace a specialist',e:'treatment promise',f:'confirmed by whom and by which document?'}},
 de:{err:'Nicht gesendet: keine Verbindung zum Anfrageserver, die Anfrage ist nicht eingegangen. Verbindung prüfen und erneut senden — oder Entwurf herunterladen und später senden.',dl:'Anfrage-Entwurf herunterladen',head:'Nocvela-Anfrageentwurf — NICHT GESENDET',
 tc:'Formulierung prüfen',tcw:'Käufer und Fachleute vertrauen Dokumenten, nicht Versprechen: nennen Sie lieber ein Dokument oder ein gemessenes Ergebnis.',
 why:{a:'Ergebnisversprechen',b:'Vergleich ohne Quelle',c:'absolute Zahl ohne Quelle',d:'ein Produkt ersetzt keine Fachperson',e:'Heilversprechen',f:'von wem und mit welchem Dokument belegt?'}}};
var S=T[LG]||T.ru;
function rm(id){var x=document.getElementById(id);if(x)x.remove();}
window.NVDraft={clear:function(){rm('nv-err');rm('nv-draft');},
 fail:function(btn,v){this.clear();var m=document.createElement('p');m.id='nv-err';m.setAttribute('role','alert');m.className='warn';m.textContent=S.err;
  var d=document.createElement('button');d.id='nv-draft';d.type='button';d.className='btn o';d.textContent=S.dl;
  d.addEventListener('click',function(){var o=[S.head,new Date().toISOString(),''];['lead_id','goal','role','technology_id','requested_category','source_page'].forEach(function(k){if(v&&v[k])o.push(k+': '+v[k]);});o.push('',(v&&v.message)||'');
   var bl=new Blob([o.join('\n')],{type:'text/plain;charset=utf-8'}),u=URL.createObjectURL(bl),a=document.createElement('a');a.href=u;a.download=((v&&v.lead_id)||'nocvela')+'-draft.txt';document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(u);},1000);});
  btn.parentNode.insertBefore(m,btn.nextSibling);btn.parentNode.insertBefore(d,m.nextSibling);}};
/*NV-TCHECK-RULES: список формулировок, которые проверка ловит в тексте посетителя (не публичный текст сайта)*/
var RX=[[/гарант\S*|guarant\S*|garantier\S*|Garantie\S*/gi,'a'],[/уникальн\S*|\bunique\b|einzigartig\S*|нет аналогов|аналогов нет|не имеет аналогов|no (?:analogues?|competitors)|keine Konkurrenz/gi,'b'],
 [/\b100\s?%|сто процентов/gi,'c'],[/замен\S* (?:врача|эксперта|специалиста)|replaces? (?:a |the )?(?:doctor|expert|specialist)s?|ersetzt (?:den |die )?(?:Arzt|Ärztin|Experten|Fachperson)/gi,'d'],
 [/вылечива\S*|излечива\S*|исцел\S*|\bcures?\b|\bheilt\b/gi,'e'],[/проверено|проверенн\S*|протестировано|clinically proven|klinisch bewiesen/gi,'f']];
/*END-NV-TCHECK-RULES*/
function scan(t){var f=[];RX.forEach(function(r){var m=String(t||'').match(r[0]);if(m)m.forEach(function(w){f.push('«'+w+'» — '+S.why[r[1]]);});});return f;}
function box(el){var id=(el.id||el.name)+'-tcheck',b=document.getElementById(id);if(!b){b=document.createElement('div');b.id=id;b.className='nv-tcheck warn';b.setAttribute('aria-live','polite');b.hidden=true;el.parentNode.insertBefore(b,el.nextSibling);}return b;}
function chk(el){var f=scan(el.value),b=box(el);if(!f.length){b.hidden=true;b.textContent='';return;}
 b.innerHTML='';var h=document.createElement('b');h.textContent=S.tc+':';b.appendChild(h);var u=document.createElement('ul');f.forEach(function(x){var li=document.createElement('li');li.textContent=x;u.appendChild(li);});b.appendChild(u);var p=document.createElement('small');p.textContent=S.tcw;b.appendChild(p);b.hidden=false;}
function init(){[].forEach.call(document.querySelectorAll('#nv-form textarea,#nv-form input[type=text],#nv-form input:not([type]),#nv-lsm textarea,#nv-lsm input[name=title]'),function(el){if(el.id==='nv-contact')return;var tm;el.addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(function(){chk(el);},250);});});}
window.NVTextCheck={scan:scan};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
