# tools/ts_data.py → src/ts.gen.js
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from ts_data import PARTS, LESSONS

KEEP = ["id", "title", "goal", "points", "code", "compare"]
lessons = []
for l in LESSONS:
    x = {k: l[k] for k in KEEP if k in l}
    x["lang"] = l.get("lang", "ts")
    x["quiz"] = [{k: q[k] for k in ("q", "choices", "why", "code") if k in q} | {"answer": 0} for q in l["quiz"]]
    lessons.append(x)
out = ["// 自動生成（tools/gen_ts.py）。編集は tools/ts_data.py で",
       "const TS_PARTS = " + json.dumps([{"key": k, "name": n, "ids": ids} for k, n, ids in PARTS], ensure_ascii=False) + ";",
       "const TS_LESSONS = " + json.dumps(lessons, ensure_ascii=False) + ";"]
(ROOT / "src" / "ts.gen.js").write_text("\n".join(out) + "\n")
print(len(lessons), "ts lessons")
