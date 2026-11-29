#!/bin/bash
# usage: run_suites.sh <ROOT_DIR> <PORT> <OUTDIR> — прогон браузерных наборов по каталогу сборки (локальный сервер)
ROOT=$1; PORT=$2; OUT=$3; mkdir -p $OUT
(cd $ROOT && python3 -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1 & echo $! > $OUT/srv.pid)
sleep 1; cd /workspace/b15/qa; U=http://127.0.0.1:$PORT
run(){ n=$1; shift; echo "=== $n"; timeout 900 "$@" > $OUT/$n.log 2>&1; echo "exit $?"; grep -E "^(TOTAL|passed)|ИТОГО|TOTAL|FAIL" $OUT/$n.log | tail -6; }
run indep  python3 indep/indep_qa.py $U $OUT/fn_results.json
run p1p4   python3 p1p4/p1p4_test.py $U $OUT/p1p4.json
run b15_browser python3 b15_browser.py $U
run app_browser5 python3 app_browser5.py $U
run video_check python3 video_check.py $U loc_fn
run project_qa python3 project/project_qa.py $U loc_fn
run mission_check python3 mission_check.py $U loc_fn
run fs_all python3 fs_all.py $U loc_fn
run forbid python3 forbid_b15.py $ROOT
run static_qa python3 static_qa.py $ROOT
run app_qa python3 app_qa.py $ROOT
run scan_terms python3 scan_terms.py $ROOT
kill $(cat $OUT/srv.pid) 2>/dev/null
echo ALLDONE
