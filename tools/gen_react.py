# tools/react_data.py + tools/en_dict.py → src/react.gen.js
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from react_data import PARTS, LESSONS
from en_dict import D

lessons = []
for l in LESSONS:
    x = {k: l[k] for k in ["id", "part", "doc", "title", "goal", "points", "code"]}
    x["quiz"] = [dict(q, answer=0) for q in l["quiz"]]
    if l.get("play") is False: x["play"] = False
    lessons.append(x)
out = ["// 自動生成（tools/gen_react.py）。編集は tools/react_data.py と tools/en_dict.py で",
       "const REACT_PARTS = " + json.dumps([{"key": k, "name": v} for k, v in PARTS], ensure_ascii=False) + ";",
       "const REACT_LESSONS = " + json.dumps(lessons, ensure_ascii=False) + ";",
       "const EN_DICT = " + json.dumps(D, ensure_ascii=False) + ";"]
(ROOT / "src" / "react.gen.js").write_text("\n".join(out) + "\n")
print(len(lessons), "react lessons,", len(D), "words")
