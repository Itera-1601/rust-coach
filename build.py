import pathlib, subprocess, sys
# ハンズオン教材を生成してから、全部を index.html にまとめる
subprocess.run([sys.executable, "tools/gen_handson.py"], check=True)
subprocess.run([sys.executable, "tools/gen_react.py"], check=True)
subprocess.run([sys.executable, "tools/gen_ts.py"], check=True)
subprocess.run([sys.executable, "tools/gen_ts_handson.py"], check=True)
subprocess.run([sys.executable, "tools/gen_infra.py"], check=True)
subprocess.run([sys.executable, "tools/gen_sec.py"], check=True)
s = pathlib.Path("src")
files = ["lessons.js", "lessons2.js", "versus.js", "handson.gen.js", "react.gen.js", "ts.gen.js", "ts_handson.gen.js", "infra.gen.js", "sec.gen.js", "compare.js", "glossary.js", "app.js"]
js = "\n".join((s / f).read_text() for f in files)
html = (s / "template.html").read_text().replace("/*LESSONS*/", js)
pathlib.Path("index.html").write_text(html)
print(len(html))
