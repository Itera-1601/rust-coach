import pathlib
s = pathlib.Path("src")
js = "\n".join((s/f).read_text() for f in ["lessons.js","lessons2.js","compare.js","app.js"])
html = (s/"template.html").read_text().replace("/*LESSONS*/", js)
pathlib.Path("dist/index.html").write_text(html)
print(len(html))
