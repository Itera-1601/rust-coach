# tools/handson_data.py → src/handson.gen.js を生成する
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from handson_data import PROJECTS, STAGES

full = {name: (ROOT / "handson" / name / "src" / "main.rs").read_text()
        for name in ["mygrep", "mysh", "myhttp", "myredis", "mygit"]}
names = dict(PROJECTS)
lessons = []
for s in STAGES:
    same = [x for x in STAGES if x["project"] == s["project"]]
    l = {
        "id": s["id"], "handson": True, "project": s["project"], "projectName": names[s["project"]],
        "stage": same.index(s) + 1, "stages": len(same),
        "title": s["title"], "goal": s["goal"], "points": s["points"], "code": s["code"],
        "play": False,
        "quiz": [{"q": q["q"], "choices": q["choices"], "answer": 0, "why": q["why"]} for q in s["quiz"]],
    }
    if s.get("compare"): l["compare"] = s["compare"]
    if s.get("full"): l["full"] = s["full"]
    lessons.append(l)

out = ["// 自動生成（tools/gen_handson.py）。編集は tools/handson_data.py で",
       "const HANDSON_FULL = " + json.dumps(full, ensure_ascii=False) + ";",
       "const HANDSON_PROJECTS = " + json.dumps(PROJECTS, ensure_ascii=False) + ";",
       "LESSONS.push(...(" + json.dumps(lessons, ensure_ascii=False, indent=1) + "));"]
(ROOT / "src" / "handson.gen.js").write_text("\n".join(out) + "\n")
print(len(lessons), "stages")
