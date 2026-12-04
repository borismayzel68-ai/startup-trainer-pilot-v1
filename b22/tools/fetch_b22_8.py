"""Импорт сборки b22.8 с публичного тестового стенда Surge (только GET) в b22/site/ со сверкой по SHA256SUMS_b22_8.txt.
Запуск: python3 b22/tools/fetch_b22_8.py  (из корня репозитория). Выход 0 только при совпадении всех файлов."""
import hashlib, pathlib, sys, time, urllib.request, urllib.error
ROOT = pathlib.Path(__file__).resolve().parents[1]
MAN = ROOT / "tools" / "SHA256SUMS_b22_8.txt"
OUT = ROOT / "site"
BASE = "https://nocvela-preview-2026-b15.surge.sh/"
def get(rel):
    url = BASE + (rel[:-len("index.html")] if rel.endswith("index.html") else rel)
    req = urllib.request.Request(url, headers={"User-Agent": "nocvela-b22-import/1.0"})
    for i in range(6):
        try:
            with urllib.request.urlopen(req, timeout=30) as r: return r.read()
        except urllib.error.HTTPError as e:
            if rel == "404.html" and e.code == 404: return e.read()  # Surge отдаёт 404.html с кодом 200
            err = e
        except Exception as e: err = e
        time.sleep(2 * (i + 1))
    raise SystemExit(f"FAIL {rel}: {err}")
bad = 0; n = 0
for line in MAN.read_text(encoding="utf-8").splitlines():
    h, rel = line.split(None, 1); rel = rel.strip(); n += 1
    data = get(rel)
    if hashlib.sha256(data).hexdigest() != h: print("MISMATCH", rel); bad += 1; continue
    p = OUT / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)
print(f"files={n} ok={n-bad} mismatch={bad}")
sys.exit(1 if bad else 0)
