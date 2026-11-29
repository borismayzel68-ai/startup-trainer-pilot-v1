#!/usr/bin/env python3
"""Вставляет фильтр противоречий в app/intake.js между маркерами NV-REFINE. Единственный источник:
tools/intake_rules/contradiction.js (сверка SHA-256). Комментарии убираются (во внутреннем коде нет внутренних пометок),
код оборачивается в отдельную область видимости; пишет qa/refine_manifest.json. Повторный запуск даёт тот же файл."""
import re,hashlib,json,sys,os
ROOT='/workspace/b15'
SRC=ROOT+'/tools/intake_rules/contradiction.js'
EXPECT='855500e360df95e077a6c272403b18bb1f5ef17eb88f1216895efe3797af4308'
UP={'repo':'borismayzel68-ai/startup-trainer-pilot-v1','branch':'claude/issue-114-20261128-0804','commit':'4936e6079bcd5f48e17605e0eaaee46dbdd4c26e','path':'tools/intake_rules/contradiction.js'}
sh=lambda b: hashlib.sha256(b).hexdigest()
raw=open(SRC,'rb').read(); assert sh(raw)==EXPECT,('SHA источника не совпал',sh(raw))
c=raw.decode('utf-8')
c=re.sub(r'/\*[\s\S]*?\*/','',c)
c=re.sub(r'(?m)^\s*//[^\n]*\n','',c)
c=re.sub(r'(?m)(?<=[;{}])[ \t]+//[^\n]*$','',c)
c=re.sub(r"(?m)^'use strict';\n",'',c)
c=re.sub(r'\n{2,}','\n',c).strip()
# строки со словарями единиц/денежных слов — служебные признаки разбора, не публичный текст: те же маркеры, что у остальных словарей проверки
KEYS=('const UNIT_TOK =','const MULT =','/^(руб|р$','const t = norm(text)')
c='\n'.join(('/*NV-TCHECK-RULES · единицы и числа в тексте посетителя (не публичный текст)*/'+l+'/*END-NV-TCHECK-RULES*/') if any(k in l for k in KEYS) else l for l in c.split('\n'))
assert '//' not in re.sub(r"'[^'\n]*'",'',c), 'остался комментарий'
memo="var _an=analyze,_m=new Map();analyze=function(t){var k=String(t);if(_m.has(k))return _m.get(k);var r=_an(t);if(_m.size>4000)_m.clear();_m.set(k,r);return r;};"
block="var NVREF=(function(){'use strict';var module={exports:{}};\n"+c+"\n"+memo+"\nreturn module.exports;})();"
p=ROOT+'/app/intake.js'; s=open(p,encoding='utf-8').read()
i=s.index('/*NV-REFINE-BEGIN*/')+len('/*NV-REFINE-BEGIN*/'); j=s.index('/*NV-REFINE-END*/')
s=s[:i]+block+s[j:]
open(p,'w',encoding='utf-8').write(s)
man={'upstream':UP,'upstream_sha256':EXPECT,'block_sha256':sh(block.encode()),'app_intake_sha256':sh(s.encode()),
 'app_rul_sha256':sh(open(ROOT+'/app/rul.js','rb').read()),'generator':'tools/b15_refine.py'}
json.dump(man,open(ROOT+'/qa/refine_manifest.json','w'),ensure_ascii=False,indent=1)
print('ok b15_refine',man['block_sha256'][:16],man['app_intake_sha256'][:16])
