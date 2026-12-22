# tools/infra_data.py → src/infra.gen.js
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from infra_data import PARTS, LESSONS

lessons = []
for l in LESSONS:
    x = {k: l[k] for k in ["id", "title", "goal", "points", "code"]}
    x["lang"] = l.get("lang", "sh")
    x["quiz"] = [{k: q[k] for k in ("q", "choices", "why", "code") if k in q} | {"answer": 0} for q in l["quiz"]]
    lessons.append(x)
out = ["// 自動生成（tools/gen_infra.py）。編集は tools/infra_data.py で",
       "const INFRA_PARTS = " + json.dumps([{"key": k, "name": n, "ids": ids} for k, n, ids in PARTS], ensure_ascii=False) + ";",
       "const INFRA_LESSONS = " + json.dumps(lessons, ensure_ascii=False) + ";"]
(ROOT / "src" / "infra.gen.js").write_text("\n".join(out) + "\n")
print(len(lessons), "infra lessons")
