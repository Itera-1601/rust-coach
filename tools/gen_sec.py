# tools/sec_data.py → src/sec.gen.js
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from sec_data import PARTS, LESSONS, PROJECTS

names = {k: n for k, n, _ in PROJECTS}
full = {f: (ROOT / "handson-sec" / f"{f}.ts").read_text() for _, _, f in PROJECTS}
lessons = []
for l in LESSONS:
    x = {k: l[k] for k in ["id", "title", "goal", "points", "code"]}
    x["lang"] = l.get("lang", "sh")
    x["quiz"] = [{k: q[k] for k in ("q", "choices", "why", "code") if k in q} | {"answer": 0} for q in l["quiz"]]
    if l.get("handson"):
        same = [y for y in LESSONS if y.get("project") == l["project"]]
        x |= {"handson": True, "project": l["project"], "projectName": names[l["project"]],
              "stage": same.index(l) + 1, "stages": len(same), "full": l["full"]}
    lessons.append(x)
out = ["// 自動生成（tools/gen_sec.py）。編集は tools/sec_data.py で",
       "const SEC_PARTS = " + json.dumps([{"key": k, "name": n, "ids": ids} for k, n, ids in PARTS], ensure_ascii=False) + ";",
       "const SEC_HANDSON_FULL = " + json.dumps(full, ensure_ascii=False) + ";",
       "const SEC_LESSONS = " + json.dumps(lessons, ensure_ascii=False) + ";"]
(ROOT / "src" / "sec.gen.js").write_text("\n".join(out) + "\n")
print(len(lessons), "security lessons")
