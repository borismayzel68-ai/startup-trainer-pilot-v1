/* Паспорт проекта. Работает в браузере, данные только в localStorage, ничего не отправляет. */
(function(){
var K='nv-proj-v1', root=document.getElementById('nv-proj'); if(!root) return;
function E(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
function p2(n){return ('0'+n).slice(-2);}
function today(){var d=new Date();return d.getFullYear()+'-'+p2(d.getMonth()+1)+'-'+p2(d.getDate());}
function locDate(iso){var d=new Date(iso);if(isNaN(d))return String(iso||'').slice(0,10);return d.getFullYear()+'-'+p2(d.getMonth()+1)+'-'+p2(d.getDate());}
/* правки ввода: пустое, пробел, «-», «нет» — не значение; ИИ не отмечает независимость и не подписывает факт (66b: проверяет человек) */
function filled(v){v=String(v==null?'':v).trim();return !!v&&!/^[\s\-\u2010-\u2015.,_?!\u2026]*$/.test(v)&&!/^(нет|не|нету|нет данных|н\/д|none|no|n\/a)$/i.test(v);}
/*NV-TCHECK-RULES · слова-признаки для поиска упоминаний ИИ в тексте посетителя (не публичный текст)*/var AI=/(^|[^а-яёa-z])(ии|ai|[a-z]*gpt[a-z0-9.-]*|llm|нейросет[а-яё]*|бот|ассистент[а-яё]*|модель|chatbot|bot|assistant)([^а-яёa-z]|$)/i;/*END-NV-TCHECK-RULES*/
function human(v){return filled(v)&&!AI.test(String(v));}
/*NV-TCHECK-RULES · единицы для проверки «цифра без источника» (не публичный текст)*/var UNITS=/(руб[а-яё]*|млн|млрд|тыс[а-яё]*|мес[а-яё]*|дн[а-яё]*|недел[а-яё]*|год[а-яё]*|лет|час[а-яё]*|eur|usd|rub)/gi;/*END-NV-TCHECK-RULES*/
function nd(v){return String(v==null?'':v).trim().toLowerCase().replace(/\s+/g,' ');}
function nowIso(){return new Date().toISOString();}
var COLS={
 claims:[['t','Утверждение','text'],['src','Чем подтверждено','sel',['','только слова','есть документ']],['doc','Какой документ','text'],['ind','Независимый источник','sel',['нет','да']],['who','Кто отметил независимость (роль)','text']],
 rights:[['a','Что','sel',['код ПО','данные','патент или заявка','ноу-хау','регистрационное удостоверение','товарный знак','договор с клиникой']],['o','У кого права','sel',['','юрлицо проекта','вуз или институт','сотрудник лично','третья сторона','неизвестно']],['d','Документ о передаче или владении','sel',['нет','есть документ']]],
 exp:[['wn','№ работы','ro'],['h','Гипотеза','text'],['x','Самый дешёвый опровергающий шаг','text'],['c','Критерий: ДА, если… / НЕТ, если…','text'],['np','Чего ДА не доказывает','text'],['cost','Срок и пояснение к стоимости (текстом; в расчёт цены не идёт)','text'],['ca','Цена шага: сумма числом, больше нуля','text'],['cc','Валюта цены','sel',['','RUB','EUR','USD']],['cs','Основание цены','sel',['','КП','счёт','договор','письмо','ссылка']],['ci','Номер документа или адрес ссылки','text'],['cz','К какому шагу плана относится цена','sel',['','ip · Права','tech · Техника','clin · Клиника','reg · Регуляторика','com · Продажи']],['due','Контрольная веха','date'],['ind','Данные проверки ≠ данные обучения','sel',['неприменимо','да','нет']],['r','Результат','sel',['нет результата','ДА','НЕТ','не решающий']]],
 actors:[['k','Кто','sel',['покупатель','клиника-площадка','производитель','лицензиат','грантовый оператор','партнёр']],['n','Организация (без персональных данных)','text'],['why','Почему именно она','text'],['s','Письменный шаг','text'],['due','Срок','date'],['ans','Ответ','sel',['нет ответа','письменный ответ получен','отказ']],['ad','Документ ответа (номер или ссылка)','text']],
 fin:[['p','Допущение (снизу вверх)','text'],['b','Базовый','num'],['w','Осторожный','num'],['src','Источник','text']],
 data:[['n','Набор данных','text'],['src','Откуда','text'],['r','Право на использование','sel',['нет документа','согласие или договор есть']],['pd','Персональные или медицинские данные','sel',['нет','да']],['st','Где хранятся','sel',['неизвестно','в РФ','вне РФ']],['dp','Обезличены','sel',['нет','да']],['u','Для чего','sel',['обучение','проверка','обучение и проверка']]],
 fc:[['step','Шаг (из программы экспериментов)','text'],['f','Прогноз до решения','text'],['dec','Дата решения','date'],['res','Факт','sel',['нет факта','подтвердил','опроверг','не решающий']],['doc','Документ факта (номер или ссылка)','text'],['sig','Кто подтвердил факт (роль)','text']]
};
var EMPTY=function(){return {claims:[],rights:[],exp:[],actors:[],fin:[],data:[],fc:[],reg:{p:'',sw:'',body:'',drug:'',pd:'',ans:'нет',ansdoc:''},grant:{stage:'',topic:''},rul:{goal:'',lim:'',act:'',own:'',due:'',out:'',stop:'',fact:'',rev:false},kill:{q:'',pain:''},reg_hash:{}};};
var EX=function(){return {
 claims:[{t:'Точность распознавания выше, чем у врача',src:'только слова',doc:'',ind:'нет',who:''},{t:'Есть клиника, готовая к пилоту',src:'есть документ',doc:'',ind:'нет',who:''},{t:'Модель работает на снимках другого аппарата',src:'есть документ',doc:'Отчёт внешней лаборатории (синтетика)',ind:'да',who:''},{t:'Права на код у компании',src:'есть документ',doc:'Договор об отчуждении (синтетика)',ind:'да',who:'куратор Nocvela'}],
 rights:[{a:'код ПО',o:'вуз или институт',d:'нет'},{a:'данные',o:'третья сторона',d:'нет'},{a:'патент или заявка',o:'юрлицо проекта',d:'есть документ'}],
 exp:[{h:'Врачи будут пользоваться подсказкой в потоке работы',x:'Показ на 20 обезличенных снимках у двух врачей',c:'',np:'',cost:'НЕТ ДАННЫХ',due:'2026-11-20',ind:'нет',r:'нет результата'},{h:'Модель работает на снимках другого аппарата',x:'Прогон на внешнем наборе',c:'ДА, если ошибка не выше заданной командой; НЕТ, если выше',np:'Не доказывает пользу для пациента',cost:'НЕТ ДАННЫХ',due:'2026-12-20',ind:'да',r:'НЕТ'}],
 actors:[{k:'клиника-площадка',n:'Клиника А (синтетика)',why:'Есть нужный аппарат',s:'Письмо о намерении провести пилот',due:'2026-12-10',ans:'нет ответа'}],
 fin:[{p:'Покупатели в первый год',b:'',w:'',src:'НЕТ ДАННЫХ'},{p:'Лицензий на покупателя',b:'',w:'',src:'НЕТ ДАННЫХ'}],
 data:[{n:'Снимки пилота',src:'Клиника А (синтетика)',r:'нет документа',pd:'да',st:'вне РФ',dp:'нет',u:'обучение и проверка'}],
 fc:[{step:'Прогон на внешнем наборе',f:'Ошибка останется в пределах критерия',dec:'2026-11-01',res:'опроверг',doc:'',sig:'',created:'2026-11-10T10:00:00Z'}],
 reg:{p:'диагностика',sw:'да',body:'нет',drug:'нет',pd:'да',ans:'нет',ansdoc:''},grant:{stage:'Прототип',topic:'цифровое здоровье'},
 rul:{goal:'Письменный ответ клиники о пилоте',lim:'Нет права на данные пилота',act:'Получить договор на данные',own:'',due:'2026-11-15',out:'Подписанный договор',stop:'Если клиника откажет письменно — пересмотр площадки',fact:'Внешний прогон дал НЕТ',rev:false},
 kill:{q:'',pain:'Подсказка врачу по снимку'},reg_hash:{},_ex:1};};
var st; try{st=JSON.parse(localStorage.getItem(K))||null;}catch(e){st=null;} if(!st) st=EMPTY();
if(st.rul&&st.rul.rev&&st.rul.rev_for==null)st.rul.rev_for=st.rul.fact;
/* b22.8: постоянный номер работы (wn). Цена шага = ключ «проект (pid) + номер работы», не зона. Старым строкам номер даётся сам, только если у строки нет цены или она единственная в своей зоне; иначе — после правки строки человеком. */
function zk(r){return String(r&&r.cz||'').split(' · ')[0].trim();}function priced(r){return !!(String(r.ca||'').trim()||r.cc||r.cs||r.ci);}
function nextWn(){var m=0;(st.exp||[]).forEach(function(r){var n=+r.wn;if(n>m)m=n;});return m+1;}
function migWn(){(st.exp||[]).forEach(function(r){if(!r||r.wn)return;var z=zk(r),n=(st.exp||[]).filter(function(x){return x&&zk(x)===z;}).length;if(!priced(r)||!z||n===1)r.wn=nextWn();});}
if(Array.isArray(st.exp))migWn();
function strip(o){var c=JSON.parse(JSON.stringify(o));delete c.reg_hash;delete c._ex;delete c._u;return c;}
function userData(){return !!st._u&&JSON.stringify(strip(st))!==JSON.stringify(strip(EMPTY()));}
var ASK='В паспорте есть ваши данные. Заменить их? Сначала можно скачать паспорт кнопкой «Скачать паспорт (JSON)».';
function save(){try{localStorage.setItem(K,JSON.stringify(st));}catch(e){}}
function cell(key,i,c,v){var id=key+'-'+i+'-'+c[0],a=' data-k="'+key+'" data-i="'+i+'" data-c="'+c[0]+'" id="'+id+'" aria-label="'+E(c[1])+'"';
 if(c[2]==='sel') return '<select'+a+'>'+c[3].map(function(o){return '<option'+(o===v?' selected':'')+' value="'+E(o)+'">'+E(o||'—')+'</option>';}).join('')+'</select>';
 if(c[2]==='date') return '<input type="date"'+a+' value="'+E(v)+'">';
 if(c[2]==='ro') return '<output'+a+'>'+(v?'№'+E(v):'—')+'</output>';
 if(c[2]==='num') return '<input type="number" step="any" min="0"'+a+' value="'+E(v)+'">';
 return '<input type="text" maxlength="300"'+a+' value="'+E(v)+'">';}
function table(key){var cols=COLS[key],rows=st[key];
 var h='<div class="ptw"><table class="ptab" data-t="'+key+'"><thead><tr>'+cols.map(function(c){return '<th scope="col">'+E(c[1])+'</th>';}).join('')+'<th></th></tr></thead><tbody>';
 rows.forEach(function(r,i){h+='<tr>'+cols.map(function(c){return '<td data-l="'+E(c[1])+'">'+cell(key,i,c,r[c[0]]==null?'':r[c[0]])+'</td>';}).join('')+'<td><button type="button" class="btn o pdel" data-del="'+key+'" data-i="'+i+'" aria-label="Удалить строку">×</button></td></tr>';});
 return h+'</tbody></table></div><button type="button" class="btn s padd" data-add="'+key+'">+ строка</button>';}
function chip(cls,t){return '<span class="pchip '+cls+'">'+E(t)+'</span>';}
function overdue(d,done){return d && !done && d<today();}
/* ---------- логика по каждой функции ---------- */
function L1(){var out=[],iss=[];st.claims.forEach(function(r,i){var lab,cls;
 if(!filled(r.t)){return;}
 if(r.src==='есть документ'&&filled(r.doc)){lab='есть документ';cls='ok';}
 else if(r.src==='есть документ'){lab='только слова';cls='w';iss.push('Утверждение «'+r.t+'»: отмечено «есть документ», но документ не назван — метка остаётся «только слова».');}
 else if(r.src==='только слова'){lab='только слова';cls='w';}
 else {lab='нет данных';cls='n';}
 var ind='';
 if(r.ind==='да'){ if(lab!=='есть документ') iss.push('«'+r.t+'»: независимость без документа не учитывается.'); else if(!filled(r.who)){iss.push('«'+r.t+'»: независимость не отмечена человеком — не учитывается.');} else if(!human(r.who)){iss.push('«'+r.t+'»: независимость отмечена ИИ («'+r.who+'») — не учитывается, отмечает человек.');} else ind=' · независимый источник (отметил: '+r.who+')';}
 out.push('<li>'+chip(cls,lab)+' '+E(r.t)+E(ind)+'</li>');});
 if(!st.claims.some(function(r){return filled(r.t);}))iss.push('Реестр пуст: добавьте хотя бы одно утверждение о технологии.');
 return {html:'<ul class="plist" id="nv-p1-out">'+out.join('')+'</ul>',iss:iss,block:[]};}
function L2(){var r=st.reg,h=[],iss=[],q=[];
 if(!r.p){return {html:'<p class="pnote">Выберите назначение продукта.</p>',iss:['Назначение продукта не указано — регуляторный маршрут не построить.'],block:[]};}
 var hyp;
 if(r.drug==='да') hyp='ГИПОТЕЗА: лекарственный препарат — путь через доклинические и клинические исследования и регистрацию по закону об обращении лекарственных средств.';
 else if(r.p==='не медицинское') hyp='ГИПОТЕЗА: не медицинское изделие, если в описании и рекламе нет медицинского назначения. Регистрация медизделия, вероятно, не нужна; нужна письменная позиция о назначении.';
 else hyp='ГИПОТЕЗА: медицинское изделие'+(r.sw==='да'?' (программное обеспечение как медизделие по критериям Росздравнадзора)':'')+'. Регистрация в РФ — по ПП РФ № 1684 от 30.11.2024. Класс (1, 2а, 2б, 3) определяет специалист.';
 q.push('Какое назначение продукта указать в документах и на сайте?');
 if(r.sw==='да') q.push('Является ли программа медицинским изделием при этом назначении?');
 if(r.body&&r.body!=='нет') q.push('Как контакт с телом ('+r.body+') влияет на класс?');
 if(r.pd==='да') q.push('Какие требования к обработке медицинских данных (152-ФЗ) действуют для пилота?');
 q.push('Какие испытания нужны до подачи и какой порядок шагов?');
 var letter='Здравствуйте!\n\nПрошу письменную позицию по продукту.\nНазначение: '+r.p+'.\nПрограммное обеспечение: '+(r.sw||'—')+'. Контакт с телом: '+(r.body||'—')+'. Лекарственное средство: '+(r.drug||'—')+'. Медицинские данные: '+(r.pd||'—')+'.\n\nВопросы:\n'+q.map(function(x,i){return (i+1)+'. '+x;}).join('\n')+'\n\nСпасибо.';
 if(r.ans!=='получен письменно') iss.push('Письменного ответа специалиста нет — регуляторная позиция остаётся гипотезой.');
 else if(!r.ansdoc) iss.push('Ответ специалиста отмечен, но документ не указан.');
 h.push('<p class="phyp" id="nv-p2-hyp">'+E(hyp)+'</p><p class="pnote">Вывод делает специалист. Письмо отправляет человек; сайт ничего не отправляет.</p><h4>Вопросы специалисту</h4><ol id="nv-p2-q">'+q.map(function(x){return '<li>'+E(x)+'</li>';}).join('')+'</ol><label class="t" for="nv-p2-letter">Черновик письма специалисту</label><textarea id="nv-p2-letter" readonly rows="8">'+E(letter)+'</textarea><button type="button" class="btn o" data-copy="nv-p2-letter">Скопировать черновик</button>');
 return {html:h.join(''),iss:iss,block:[]};}
function L3(){var b=[],iss=[],out=[];st.rights.forEach(function(r){var bl=false,lab,cls;
 if(!r.o||r.o==='неизвестно'){bl=true;b.push('Права на «'+r.a+'»: владелец неизвестен.');}
 else if(r.o!=='юрлицо проекта'&&r.d!=='есть документ'){bl=true;b.push('Права на «'+r.a+'» у: '+r.o+', документа о передаче нет.');}
 if(bl){lab='блокер до перевода денег';cls='b';}else if(r.d==='есть документ'){lab='закрыто документом';cls='ok';}else{lab='у юрлица проекта, документа нет';cls='w';iss.push('Права на «'+r.a+'» у юрлица проекта, но документ о владении не указан.');}
 out.push('<li>'+chip(cls,lab)+' '+E(r.a)+' — '+E(r.o||'—')+'</li>');});
 if(!st.rights.length)iss.push('Карта прав пуста: укажите, у кого код, данные, патент и удостоверение.');
 return {html:'<ul class="plist" id="nv-p3-out">'+out.join('')+'</ul><p class="pnote">Найденный блокер подтверждает юрист.</p>',iss:iss,block:b};}
/*NV-TCHECK-RULES · проверка структурной цены (не публичный текст)*/var NVEMP=/(не указан|неизвестн|нет данных|отсутств|не назван|unknown|n\/a|(^|[^а-яё])нет([^а-яё]|$))/i;/*END-NV-TCHECK-RULES*/
function NVC(r){var a0=String(r.ca==null?'':r.ca).trim();if(!a0&&!r.cc&&!r.cs&&!r.ci&&!r.cz)return '';var a=a0.replace(/[\s\u00a0]/g,'').replace(',','.');
 if(!/^(?:\d{1,3}(?:[  ]\d{3})+|\d{1,12})(?:[.,]\d{1,2})?$/.test(a0)||!(parseFloat(a)>0))return 'цена: сумма должна быть числом больше нуля (до 12 цифр, пробел только между тысячами).';
 if(!r.cc)return 'цена: не выбрана валюта.';if(['RUB','EUR','USD'].indexOf(r.cc)<0)return 'цена: валюта должна быть из списка RUB, EUR, USD.';if(!r.cs)return 'цена: не выбрано основание (КП, счёт, договор, письмо, ссылка).';if(['КП','счёт','договор','письмо','ссылка'].indexOf(r.cs)<0)return 'цена: основание должно быть из списка.';
 var i=String(r.ci||'').trim();
 if(r.cs==='ссылка'){if(!/^https?:\/\/[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}(?::\d{1,5})?(?:[\/?#][^\s@]*)?$/.test(i))return 'цена: нужна ссылка с адресом сайта.';}
 else{var k=i.replace(/^(№|nr\.?|no\.?|n°|#)\s*/i,'');if(!/\d/.test(k)||!/^[A-Za-zА-Яа-яЁё0-9][\w\-\/.А-Яа-яЁё]{0,29}$/.test(k)||NVEMP.test(k))return 'цена: у основания нет номера документа (одно слово или число, без текста).';}
 if(!r.cz)return 'цена: не выбран шаг плана, к которому она относится.';return '';}
function L4(){var iss=[],b=[],out=[];st.exp.forEach(function(r){if(!r.h&&!r.x)return;var s,cls='n';
 if(!filled(r.c)){iss.push('«'+(r.h||r.x)+'»: нет критерия ДА/НЕТ — шаг не запускать.');}
 if(!filled(r.np)) iss.push('«'+(r.h||r.x)+'»: не указано, чего ДА не доказывает.');
 if(!filled(r.cost)) iss.push('«'+(r.h||r.x)+'»: стоимость и срок — укажите источник или «НЕТ ДАННЫХ».');
 else if(!/нет данных/i.test(r.cost)&&/\d/.test(r.cost)&&!/[a-zа-яё]{3,}/i.test(String(r.cost).replace(UNITS,''))) iss.push('«'+(r.h||r.x)+'»: у стоимости и срока нет источника — допишите источник или «НЕТ ДАННЫХ».');
 if(priced(r)&&!r.wn)iss.push('«'+(r.h||r.x)+'»: у цены нет номера работы (старая запись, в зоне несколько работ) — в кабинете она не показывается. Измените любое поле строки, чтобы присвоить номер.');
 var nc=NVC(r);if(nc)iss.push('«'+(r.h||r.x)+'»: '+nc);
 if(r.ind==='нет') iss.push('«'+(r.h||r.x)+'»: проверка на тех же данных, что обучение, не считается независимой.');
 if(r.r==='НЕТ'){s='критерий остановки сработал: остановка и пересмотр';cls='b';b.push('«'+(r.h||r.x)+'»: результат НЕТ — остановить шаг и пересмотреть план.');}
 else if(r.r==='ДА'){if(!filled(r.c)||r.ind==='нет'){s='ДА не засчитан: '+(!filled(r.c)?'нет критерия':'проверка на тех же данных');cls='w';}else{s='ДА: следующий шаг';cls='ok';}}
 else if(r.r==='не решающий'){s='не решающий: состояние не меняется';cls='w';}
 else if(overdue(r.due,false)){s='веха просрочена';cls='b';iss.push('«'+(r.h||r.x)+'»: веха '+r.due+' прошла, результата нет.');}
 else {s='ждёт результата';}
 out.push('<li>'+chip(cls,s)+' '+E(r.h||r.x)+(r.due?' · веха '+E(r.due):'')+'</li>');});
 return {html:'<ul class="plist" id="nv-p4-out">'+out.join('')+'</ul>',iss:iss,block:b};}
var NEED={reg:'клиника-площадка',ip:'лицензиат',com:'покупатель',man:'производитель',gr:'грантовый оператор'};
function L5(){var iss=[],have={},out=[];st.actors.forEach(function(r){have[r.k]=1;var s=r.ans==='письменный ответ получен'?(filled(r.ad)?['ok','есть письменный ответ']:['w','ответ отмечен, документ не указан']):r.ans==='отказ'?['b','отказ — нужен другой кандидат']:overdue(r.due,false)?['b','срок прошёл']:['w','ждём ответа'];
 if(!r.s) iss.push((r.n||r.k)+': нет письменного шага.');
 if(!filled(r.n)) iss.push(r.k+': не названа организация.');
 if(!filled(r.why)) iss.push((r.n||r.k)+': не указано, почему именно она.');
 if(r.ans==='письменный ответ получен'&&!filled(r.ad)) iss.push((r.n||r.k)+': ответ отмечен, но документ ответа не указан.');
 out.push('<li>'+chip(s[0],s[1])+' '+E(r.k)+' · '+E(r.n||'—')+(r.s?' · шаг: '+E(r.s):'')+'</li>');});
 if(st.actors.length<3) iss.push('Кандидатов '+st.actors.length+' — нужно не меньше 3.');
 var sug=[];if(st.reg.p&&st.reg.p!=='не медицинское'&&!have['клиника-площадка'])sug.push('клиника-площадка (для пилота и регуляторных испытаний)');
 if(!have['покупатель'])sug.push('покупатель (кто платит за результат)');
 if(st.rights.some(function(r){return r.a==='патент или заявка'&&r.d==='есть документ';})&&!have['лицензиат'])sug.push('лицензиат (есть оформленный патент или заявка)');
 if(st.grant.stage&&!have['грантовый оператор'])sug.push('грантовый оператор (см. подбор грантов)');
 return {html:'<ul class="plist" id="nv-p5-out">'+out.join('')+'</ul>'+(sug.length?'<p class="pnote" id="nv-p5-sug">Кого добавить по вашему паспорту: '+E(sug.join('; '))+'.</p>':''),iss:iss,block:[]};}
function L6(){var iss=[],rows=st.fin.filter(function(r){return filled(r.p);});if(!rows.length)return {html:'<p class="pnote">Добавьте допущения: например, число покупателей и единиц на покупателя.</p>',iss:['Финансовой модели нет.'],block:[]};
 var b=1,w=1,ok=true,miss=[];rows.forEach(function(r){var x=parseFloat(r.b),y=parseFloat(r.w);if(isNaN(x)||isNaN(y)){ok=false;miss.push(r.p+': нет числа');}else{b*=x;w*=y;}
  if(!filled(r.src)||/НЕТ ДАННЫХ/i.test(r.src)){ok=false;miss.push(r.p+': нет источника');}
  if((!isNaN(x)&&x<0)||(!isNaN(y)&&y<0)){ok=false;miss.push(r.p+': отрицательное значение — допущение не может быть меньше нуля');}
  if(!isNaN(x)&&!isNaN(y)&&y>x) iss.push(r.p+': осторожное значение больше базового.');});
 miss.forEach(function(m){iss.push(m);});
 var fmt=function(n){return n.toLocaleString('ru-RU',{maximumFractionDigits:2});};
 var h=ok?'<p id="nv-p6-res">'+chip('ok','расчёт обоснован')+' Базовый: <b>'+fmt(b)+'</b> · осторожный: <b>'+fmt(w)+'</b> (произведение допущений; один и тот же ввод — один и тот же результат)</p>':'<p id="nv-p6-res">'+chip('b','расчёт не обоснован')+' Итог не показываем, пока у каждой цифры нет источника.</p>';
 return {html:h+'<p class="pnote">Расчёт снизу вверх. Оценка рынка «сверху вниз» здесь не принимается.</p>',iss:iss,block:ok?[]:['Финансовый расчёт без источника у цифр.']};}
function L7(){var b=[],iss=[],out=[];st.data.forEach(function(r){var nm=filled(r.n)?r.n:'';if(!nm&&!(filled(r.src)||r.pd==='да'||r.st==='вне РФ'||r.r==='согласие или договор есть'))return;if(!nm){iss.push('Набор данных без названия — назовите его.');nm='набор без названия';}var bad=[];
 if(r.r!=='согласие или договор есть'){bad.push('нет права на использование');}
 if(r.pd==='да'&&r.st!=='в РФ'){bad.push('персональные данные хранятся '+(r.st==='вне РФ'?'вне РФ':'неизвестно где'));}
 if(r.pd==='да'&&r.dp!=='да'){iss.push(nm+': медицинские данные не обезличены.');}
 if(r.u==='обучение и проверка') iss.push(nm+': один набор для обучения и проверки — проверка не независимая.');
 bad.forEach(function(x){b.push(nm+': '+x+'.');});
 out.push('<li>'+chip(bad.length?'b':'ok',bad.length?'блокер':'есть право')+' '+E(nm)+(bad.length?' — '+E(bad.join('; ')):'')+'</li>');});
 if(st.reg.pd==='да'&&!st.data.some(function(r){return filled(r.n);}))iss.push('В разделе 2 отмечены медицинские данные пациентов, а наборов данных здесь нет — опишите источник, право и место хранения.');
 return {html:'<ul class="plist" id="nv-p7-out">'+out.join('')+'</ul><p class="pnote">ГИПОТЕЗА по 152-ФЗ; вывод делает юрист.</p>',iss:iss,block:b};}
var GR=[['УМНИК','Идея','молодые исследователи, научная идея'],['Студенческий стартап','Идея','студенты, первый продукт'],['Старт','Прототип','малая компания, от прототипа к продукту'],['Развитие','Клиническая стадия','компания с продуктом, развитие производства и продаж'],['Коммерциализация','Есть продажи','выход продукта на рынок, производство']];
var STG=['Идея','Исследование','Прототип','Доклиника','Клиническая стадия','Есть продажи'];
function L8(){var g=st.grant;if(!g.stage)return {html:'<p class="pnote">Выберите стадию.</p>',iss:['Стадия не выбрана — гранты не подобрать.'],block:[]};
 var si=STG.indexOf(g.stage),m=GR.filter(function(x){var gi=STG.indexOf(x[1]);return Math.abs(gi-si)<=1;});
 return {html:'<ul class="plist" id="nv-p8-out">'+m.map(function(x){return '<li>'+chip('w','сверить условия')+' Фонд содействия инновациям · «'+E(x[0])+'» — '+E(x[2])+' · <a href="https://fasie.ru/" rel="noopener" target="_blank">официальный сайт</a></li>';}).join('')+'</ul><p class="pnote">Условия, сроки приёма и суммы смотрите только на официальной странице программы. Сверка списка с официальным сайтом 26.11.2026 не проведена: сайт не открылся.</p>',iss:['Условия программ сверить с официальной страницей перед подачей.'],block:[]};}
function lockText(r){return nd(r.step)+'\u0001'+String(r.f||'')+'\u0001'+String(r.dec||'');}
function L9(){var iss=[],pairs=0,seen={},seenF={},out=[];st.fc.forEach(function(r){if(!filled(r.f))return;var s,cls='n';
 if(!r.created) r.created=nowIso();
 var reg2=st.reg_hash['@'+r.created],reg1=st.reg_hash[r.step+'|'+r.created],locked=!!(reg2||reg1);
 var changed=reg2?reg2!==hash(lockText(r)):(reg1?reg1!==hash(r.f):false);
 var cday=locDate(r.created),late=r.dec&&cday>=r.dec;
 if(changed){s='прогноз изменён после фиксации — отклонено';cls='b';iss.push('«'+(r.step||'—')+'»: шаг, прогноз или дата решения отличаются от зафиксированных.');}
 else if(late){s='прогноз записан не раньше решения — не учитывается';cls='b';iss.push('«'+r.f+'»: прогноз записан '+cday+', решение '+r.dec+' — пара не считается.');}
 else if(!r.dec){s='нет даты решения — пара не считается';cls='w';iss.push('«'+r.f+'»: не указана дата решения — нельзя проверить, что прогноз записан до решения.');}
 else if(r.res==='не решающий'){s='факт не решающий — пара не считается';cls='w';}
 else if(r.res==='подтвердил'||r.res==='опроверг'){var dk=nd(r.doc),fk=nd(r.step)+'|'+nd(r.f);
   if(!filled(r.doc)||!filled(r.sig)){s='факт ждёт документа и подписи человека';cls='w';iss.push('«'+r.f+'»: факт без документа или подписи — в ожидании.');}
   else if(!human(r.sig)){s='подпись ИИ не принимается — факт подтверждает человек';cls='w';iss.push('«'+r.f+'»: факт подписан ИИ («'+r.sig+'») — нужна подпись человека.');}
   else if(seen[dk]){s='этот документ уже учтён — повтор не считается';cls='w';}
   else if(seenF[fk]){s='этот прогноз уже учтён — повтор не считается';cls='w';}
   else {seen[dk]=1;seenF[fk]=1;pairs++;s='пара учтена: прогноз '+(r.res==='подтвердил'?'совпал':'не совпал');cls='ok';}}
 else s='ждёт факта';
 out.push('<li>'+chip(cls,s)+' '+E(r.step||'—')+': '+E(r.f)+(locked?' · зафиксирован':'')+'</li>');});
 return {html:'<p id="nv-p9-pairs">Пар «прогноз ↔ факт»: <b>'+pairs+'</b></p><ul class="plist" id="nv-p9-out">'+out.join('')+'</ul><button type="button" class="btn s" id="nv-p9-lock">Зафиксировать прогнозы</button><p class="pnote">Фиксация сохраняет отпечаток шага, прогноза и даты решения; правка или переименование после фиксации отклоняются.</p>',iss:iss,block:[]};}
function hash(s){var h=2166136261;for(var i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619);}return (h>>>0).toString(16);}
function L10(){var r=st.rul,iss=[],b=[];['goal','act','own','due','out','stop'].forEach(function(k){if(!r[k])iss.push({goal:'Цель',act:'Следующее действие',own:'Владелец шага',due:'Срок',out:'Внешний результат',stop:'Правило остановки'}[k]+': не заполнено.');});
 if(overdue(r.due,false)) b.push('Шаг «'+(r.act||'—')+'» просрочен (срок '+r.due+').');
 if(filled(r.fact)&&!(r.rev&&r.rev_for===r.fact)) b.push('Новый факт «'+r.fact+'» — запись нужно пересмотреть.');
 st.exp.forEach(function(x){if(x.r==='НЕТ'&&!r.rev)iss.push('Эксперимент «'+(x.h||x.x)+'» дал НЕТ — пересмотрите цель и следующее действие.');});
 var com=[];st.exp.forEach(function(x){if(x.due||x.r==='НЕТ')com.push([x.due||'','веха: '+(x.h||x.x),x.r==='НЕТ'?['b','НЕТ: остановка и пересмотр']:x.r==='ДА'?['ok','ДА']:x.r==='не решающий'?['w','не решающий']:null]);});st.actors.forEach(function(x){if(x.s||x.due)com.push([x.due||'',('шаг: '+(x.n||x.k)+' — '+(x.s||'')),x.ans==='отказ'?['b','отказ']:x.ans==='письменный ответ получен'?(filled(x.ad)?['ok','есть письменный ответ']:['w','ответ без документа']):null]);});if(r.due)com.push([r.due,'действие: '+r.act,null]);
 com.sort(function(a,c){return (a[0]||'9')<(c[0]||'9')?-1:1;});
 return {html:'<h4>Обязательства и сроки</h4><ul class="plist" id="nv-p10-out">'+com.map(function(c){return '<li>'+(c[2]?chip(c[2][0],c[2][1]):chip(!c[0]?'w':overdue(c[0],false)?'b':'w',!c[0]?'срок не назначен':overdue(c[0],false)?'просрочено':'в срок'))+' '+E(c[0]||'—')+' · '+E(c[1])+'</li>';}).join('')+'</ul>',iss:iss,block:b};}
function L11(all){var k=st.kill,iss=[];if(!k.q)iss.push('Нет ответа на вопрос «что докажет, что вы неправы».');if(!k.pain)iss.push('Не названа одна боль, которую решает продукт.');
 var miss=[];st.claims.forEach(function(r){if(r.t&&!(r.src==='есть документ'&&r.doc))miss.push('документ к утверждению «'+r.t+'»');});
 if(st.reg.ans!=='получен письменно')miss.push('письменная позиция специалиста по регуляторике');
 st.rights.forEach(function(r){if(r.d!=='есть документ')miss.push('документ о правах на «'+r.a+'»');});
 st.data.forEach(function(r){if(r.n&&r.r!=='согласие или договор есть')miss.push('право на данные «'+r.n+'»');});
 return {html:'<h4>Каких документов не хватает</h4><ol id="nv-p11-miss">'+miss.map(function(x){return '<li>'+E(x)+'</li>';}).join('')+'</ol><p class="pnote">Решение о сделке или инвестиции принимает человек. Сайт показывает, что блокирует решение.</p>',iss:iss,block:[]};}
var SEC=[[1,'Реестр утверждений и доказательств','Что сказано и чем подтверждено. Метка не поднимается без документа.',L1,'claims'],[2,'Регуляторный маршрут','Гипотеза о пути в РФ, вопросы и черновик письма специалисту.',L2,'reg'],[3,'Карта прав','У кого код, данные, патент и удостоверение. Блокеры до перевода денег.',L3,'rights'],[4,'Программа экспериментов','Самый дешёвый опровергающий шаг, критерий остановки, контрольные вехи.',L4,'exp'],[5,'Покупатели, клиники, производители, лицензиаты','Кандидаты, причина и письменный шаг. Ответ фиксируется как документ.',L5,'actors'],[6,'Финансовый расчёт','Снизу вверх, у каждой цифры источник.',L6,'fin'],[7,'Данные и права на них','Источник, право, хранение, обезличивание, разделение обучения и проверки.',L7,'data'],[8,'Подбор грантов','Программы под стадию со ссылкой на официальный сайт.',L8,'grant'],[9,'Прогноз ↔ факт','Прогноз записывается до решения; факт учитывается по документу и подписи.',L9,'fc'],[10,'Состояние проекта и обязательства','Цель, ограничение, действие, владелец, срок, правило остановки.',L10,'rul'],[11,'Общие проверки','Вопрос «что докажет, что вы неправы», одна боль, список недостающих документов.',L11,'kill']];
function form(key){
 if(COLS[key]) return table(key);
 var f=function(id,lab,type,v,opts){var a=' data-o="'+key+'" data-c="'+id+'" id="nv-'+key+'-'+id+'"';var inp=type==='sel'?'<select'+a+'>'+opts.map(function(o){return '<option'+(o===v?' selected':'')+' value="'+E(o)+'">'+E(o||'—')+'</option>';}).join('')+'</select>':type==='chk'?'<input type="checkbox"'+a+(v?' checked':'')+'>':type==='date'?'<input type="date"'+a+' value="'+E(v)+'">':'<input type="text" maxlength="300"'+a+' value="'+E(v)+'">';return '<label class="pf"><span>'+E(lab)+'</span>'+inp+'</label>';};
 var o=st[key];
 if(key==='reg') return '<div class="pgrid">'+f('p','Назначение','sel',o.p,['','не медицинское','диагностика','лечение','мониторинг','профилактика или реабилитация'])+f('sw','Это программа','sel',o.sw,['','да','нет'])+f('body','Контакт с телом','sel',o.body,['','нет','кратковременный','длительный','имплантируемый'])+f('drug','Лекарственное средство','sel',o.drug,['','нет','да'])+f('pd','Медицинские данные пациентов','sel',o.pd,['','нет','да'])+f('ans','Ответ специалиста','sel',o.ans,['нет','получен письменно'])+f('ansdoc','Документ ответа','text',o.ansdoc)+'</div>';
 if(key==='grant') return '<div class="pgrid">'+f('stage','Стадия','sel',o.stage,[''].concat(STG))+f('topic','Тема','sel',o.topic,['','цифровое здоровье','медизделие','лекарства и биотех','другое'])+'</div>';
 if(key==='rul') return '<div class="pgrid">'+f('goal','Цель','text',o.goal)+f('lim','Что ограничивает','text',o.lim)+f('act','Следующее действие','text',o.act)+f('own','Владелец (роль)','text',o.own)+f('due','Срок','date',o.due)+f('out','Внешний результат (документ)','text',o.out)+f('stop','Правило остановки','text',o.stop)+f('fact','Новый факт','text',o.fact)+f('rev','Пересмотр после факта выполнен','chk',o.rev)+'</div>';
 if(key==='kill') return '<div class="pgrid">'+f('q','Что докажет, что вы неправы?','text',o.q)+f('pain','Одна боль — одно решение','text',o.pain)+'</div>';}
function render(){var h='';SEC.forEach(function(s){h+='<section class="psec" id="fn'+s[0]+'"><details'+(s[0]<=2?' open':'')+'><summary><b>'+s[0]+'. '+E(s[1])+'</b> <span class="pst" id="nv-pst'+s[0]+'"></span><span class="psub">'+E(s[2])+'</span></summary><div class="pform">'+form(s[4])+'</div><div class="pout" id="nv-pout'+s[0]+'" aria-live="polite"></div></details></section>';});
 document.getElementById('nv-psecs').innerHTML=h;calc();}
function calc(){var allB=[],allI=[];SEC.forEach(function(s){var r=s[3]();document.getElementById('nv-pout'+s[0]).innerHTML=r.html+(r.block.length?'<ul class="pblk">'+r.block.map(function(x){return '<li>⛔ '+E(x)+'</li>';}).join('')+'</ul>':'')+(r.iss.length?'<ul class="piss">'+r.iss.map(function(x){return '<li>⚠️ '+E(x)+'</li>';}).join('')+'</ul>':'');
 document.getElementById('nv-pst'+s[0]).innerHTML=r.block.length?chip('b','блокеров: '+r.block.length):r.iss.length?chip('w','пробелов: '+r.iss.length):chip('ok','готово к проверке человеком');
 r.block.forEach(function(x){allB.push([s[0],x]);});r.iss.forEach(function(x){allI.push([s[0],x]);});});
 var sum=document.getElementById('nv-psum');
 sum.innerHTML='<p><b id="nv-pnb">'+allB.length+'</b> блокеров · <b id="nv-pni">'+allI.length+'</b> пробелов</p>'+(allB.length?'<h3>Что блокирует решение</h3><ul class="pblk">'+allB.map(function(x){return '<li><a href="#fn'+x[0]+'">'+x[0]+'</a> · '+E(x[1])+'</li>';}).join('')+'</ul>':'')+(allB[0]||allI[0]?'<p class="pnext"><b>Следующий шаг:</b> '+E((allB[0]||allI[0])[1])+'</p>':'<p class="pnext">Блокеров нет — передайте паспорт куратору на проверку.</p>');
 save();}
root.addEventListener('input',onch);root.addEventListener('change',onch);
function onch(ev){var t=ev.target,k=t.getAttribute('data-k'),o=t.getAttribute('data-o'),c=t.getAttribute('data-c');
 if(k){var row=st[k][+t.getAttribute('data-i')];row[c]=t.value;if(k==='fc'&&!row.created)row.created=nowIso();if(k==='exp'&&!row.wn){row.wn=nextWn();var oc=document.getElementById('exp-'+t.getAttribute('data-i')+'-wn');if(oc)oc.textContent='№'+row.wn;}st._u=1;calc();}
 else if(o){st[o][c]=t.type==='checkbox'?t.checked:t.value;
  if(o==='rul'&&c==='rev')st.rul.rev_for=t.checked?st.rul.fact:null;
  if(o==='rul'&&c==='fact'&&st.rul.rev&&st.rul.rev_for!==st.rul.fact){st.rul.rev=false;st.rul.rev_for=null;var cb=document.getElementById('nv-rul-rev');if(cb)cb.checked=false;}
  st._u=1;calc();}}
document.addEventListener('click',function(ev){var t=ev.target,a=t.getAttribute('data-add'),d=t.getAttribute('data-del'),cp=t.getAttribute('data-copy');
 if(a){st._u=1;var r={};COLS[a].forEach(function(c){r[c[0]]=c[2]==='sel'?c[3][0]:'';});if(a==='fc')r.created=nowIso();if(a==='exp')r.wn=nextWn();st[a].push(r);render();var det=document.querySelector('#fn'+(SEC.filter(function(s){return s[4]===a;})[0][0])+' details');if(det)det.open=true;}
 else if(d){st._u=1;st[d].splice(+t.getAttribute('data-i'),1);render();}
 else if(cp){var x=document.getElementById(cp);x.select();try{navigator.clipboard.writeText(x.value);}catch(e){document.execCommand('copy');}t.textContent='Скопировано';}
 else if(t.id==='nv-p9-lock'){st.fc.forEach(function(r){if(filled(r.f)){if(!r.created)r.created=nowIso();var key='@'+r.created;if(!st.reg_hash[key]&&!st.reg_hash[r.step+'|'+r.created])st.reg_hash[key]=hash(lockText(r));}});calc();}
 else if(t.id==='nv-pex'){if(userData()&&!window.confirm(ASK))return;st=EX();migWn();render();document.getElementById('nv-psum').scrollIntoView({block:'start'});}
 else if(t.id==='nv-pnew'){if(userData()&&!window.confirm(ASK))return;st=EMPTY();render();}
 else if(t.id==='nv-pexp'){var bl=new Blob([JSON.stringify(st,null,1)],{type:'application/json'});var u=URL.createObjectURL(bl),l=document.createElement('a');l.href=u;l.download='nocvela-passport.json';document.body.appendChild(l);l.click();l.remove();}
 else if(t.id==='nv-pprint'){document.querySelectorAll('#nv-psecs details').forEach(function(x){x.open=true;});window.print();}});
/* мост для разбора текста и переноса из LSM (intake.js) */
window.NVPROJ={get:function(){return st;},set:function(n){st=n;st._u=1;if(Array.isArray(st.exp))migWn();render();}};
render();
if(/[?&]example=1/.test(location.search)){st=EX();migWn();render();}
})();
