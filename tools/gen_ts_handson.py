# tools/ts_handson_data.py → src/ts_handson.gen.js
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from ts_handson_data import PROJECTS, STAGES

full = {n: (ROOT / "handson-ts" / f"{n}.ts").read_text() for n in ["mygrep", "mysh", "myhttp", "myredis", "mygit"]}
names = dict(PROJECTS)
lessons = []
for s in STAGES:
    same = [x for x in STAGES if x["project"] == s["project"]]
    l = {"id": s["id"], "handson": True, "project": s["project"], "projectName": names[s["project"]],
         "stage": same.index(s) + 1, "stages": len(same), "lang": "ts",
         "title": s["title"], "goal": s["goal"], "points": s["points"], "code": s["code"],
         "quiz": [{k: q[k] for k in ("q", "choices", "why", "code") if k in q} | {"answer": 0} for q in s["quiz"]]}
    for k in ("compare", "full"):
        if s.get(k): l[k] = s[k]
    lessons.append(l)
out = ["// 自動生成（tools/gen_ts_handson.py）。編集は tools/ts_handson_data.py で",
       "const TS_HANDSON_FULL = " + json.dumps(full, ensure_ascii=False) + ";",
       "const TS_HANDSON_PROJECTS = " + json.dumps(PROJECTS, ensure_ascii=False) + ";",
       "TS_LESSONS.push(...(" + json.dumps(lessons, ensure_ascii=False) + "));"]
(ROOT / "src" / "ts_handson.gen.js").write_text("\n".join(out) + "\n")
print(len(lessons), "ts handson stages")
