#!/bin/bash
# b14 = live b13 (фаза 1) + фаза 2 + форма; затем «рабочая витрина» (app/build.py) перестраивает дерево
set -e
cd /workspace/b15
rm -rf preview
cp -a base_phase1 preview
python3 tools/b14_fix1.py preview
python3 tools/b14_phase2.py preview
python3 form_patch/apply_form_patch.py --root preview
python3 tools/b14_cards_fix.py
python3 tools/b14_result_fix.py
python3 tools/b15_v03.py
python3 app/build.py preview
python3 tools/b15_fold.py preview
echo nocvela-preview-2026-b15.surge.sh > preview/CNAME
echo "OK make_b15"
