// Rust 10分 — アプリ本体（タブ：Rust / TS・Node / React）
(function () {
  // ===== Rust トラック =====
  const RUST_PARTS = [
    { name: "基礎", ids: [1, 2, 3, 4, 5, 101] },
    { name: "所有権", ids: [6, 7, 8, 9, 10, 102] },
    { name: "データ設計", ids: [11, 12, 13, 14, 15, 103] },
    { name: "実用", ids: [16, 17, 18, 19, 20, 21, 104] },
    { name: "CLIを作る", ids: [22, 23, 24, 25, 26, 27, 28, 105] },
    { name: "Webサーバーを作る", ids: [29, 30, 31, 32, 33, 34, 35, 36, 106] },
    ...HANDSON_PROJECTS.map(([key, name]) => ({
      name, handson: true, ids: LESSONS.filter(l => l.project === key).map(l => l.id)
    }))
  ];
  const rustById = {};
  for (const l of LESSONS) {
    if (COMPARE[l.id] && !l.compare) l.compare = COMPARE[l.id];
    if (BUGS[l.id]) l.bug = BUGS[l.id];
    if (EXTRA_QUIZ[l.id] && l.quiz.length === 3) l.quiz.push(EXTRA_QUIZ[l.id]);
    rustById[l.id] = l;
  }
  const RUST_ORDERED = RUST_PARTS.flatMap(p => p.ids.map(id => rustById[id]));
  RUST_ORDERED.forEach((l, i) => l.day = i + 1);

  // ===== React トラック =====
  const reactById = {};
  REACT_LESSONS.forEach(l => { l.lang = "js"; reactById[l.id] = l; });
  const REACT_PARTS2 = REACT_PARTS.map(p => ({ name: p.name, ids: REACT_LESSONS.filter(l => l.part === p.key).map(l => l.id) }));
  const REACT_ORDERED = REACT_PARTS2.flatMap(p => p.ids.map(id => reactById[id]));
  REACT_ORDERED.forEach((l, i) => l.day = i + 1);

  // ===== TS・Node トラック =====
  const tsById = {};
  TS_LESSONS.forEach(l => { tsById[l.id] = l; });
  const TS_PARTS2 = [
    ...TS_PARTS.map(p => ({ name: p.name, ids: p.ids })),
    ...TS_HANDSON_PROJECTS.map(([key, name]) => ({
      name, handson: true, ids: TS_LESSONS.filter(l => l.handson && l.project === key).map(l => l.id)
    }))
  ];
  const TS_ORDERED = TS_PARTS2.flatMap(p => p.ids.map(id => tsById[id]));
  TS_ORDERED.forEach((l, i) => l.day = i + 1);

  // ===== インフラ トラック =====
  const infraById = {};
  INFRA_LESSONS.forEach(l => { infraById[l.id] = l; });
  const INFRA_PARTS2 = INFRA_PARTS.map(p => ({ name: p.name, ids: p.ids }));
  const INFRA_ORDERED = INFRA_PARTS2.flatMap(p => p.ids.map(id => infraById[id]));
  INFRA_ORDERED.forEach((l, i) => l.day = i + 1);
  const secById = {};
  SEC_LESSONS.forEach(l => { secById[l.id] = l; });
  const SEC_PARTS2 = SEC_PARTS.map(p => ({ name: p.name, ids: p.ids }));
  const SEC_ORDERED = SEC_PARTS2.flatMap(p => p.ids.map(id => secById[id]));
  SEC_ORDERED.forEach((l, i) => l.day = i + 1);

  const TRACKS = {
    rust: { id: "rust", name: "Rust", key: "rust10:v1", lessons: RUST_ORDERED, parts: RUST_PARTS, byId: rustById,
            goal: "CLIツールとWebサーバーを書けるようになる" },
    ts: { id: "ts", name: "TS・Node", key: "rust10:ts:v1", lessons: TS_ORDERED, parts: TS_PARTS2, byId: tsById,
          goal: "Node でAPIを作り、Docker・CI・デプロイ・リリースまで一人でできるようになる" },
    react: { id: "react", name: "React", key: "rust10:react:v1", lessons: REACT_ORDERED, parts: REACT_PARTS2, byId: reactById,
             bilingual: true, goal: { ja: "公式ドキュメント（react.dev）の Learn を一通り理解する", en: "Understand all of Learn on react.dev" } },
    infra: { id: "infra", name: "インフラ", key: "rust10:infra:v1", lessons: INFRA_ORDERED, parts: INFRA_PARTS2, byId: infraById,
             goal: "Docker・Kubernetes・CI/CD・運用で、現場のデプロイ環境を理解して回せるようになる" },
    sec: { id: "sec", name: "セキュリティ", key: "rust10:sec:v1", lessons: SEC_ORDERED, parts: SEC_PARTS2, byId: secById,
           goal: "安全なコードを書き、レビューで穴に気づき、事故が起きたら対応できるようになる" },
  };
  const TAB_ORDER = ["rust", "ts", "react", "infra", "sec"];
  const pref = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const setPref = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  let T = TRACKS[pref("rust10:tab")] || TRACKS.rust;
  if (T.soon) T = TRACKS.rust;
  let lang = pref("rust10:lang") === "en" ? "en" : "ja";
  const isEn = () => T.bilingual && lang === "en";
  // 日英の値 {ja, en} を、今の言語で取り出す
  const tx = x => (x && typeof x === "object" && !Array.isArray(x) && "ja" in x) ? x[isEn() ? "en" : "ja"] : x;
  const ui = (ja, en) => isEn() ? en : ja;

  // ---- 用語辞典 ----
  const TERMS = GLOSSARY.map((g, i) => ({ ...g, i }));
  const reEsc = x => x.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const aliases = [];
  TERMS.forEach(g => g.k.forEach(k => aliases.push([k, g.i])));
  aliases.sort((a, b) => b[0].length - a[0].length);
  const aliasMap = new Map(aliases);
  const TERM_RE = new RegExp(aliases.map(([k]) =>
    /^\w/.test(k) && /\w$/.test(k) && /^[\x00-\x7f]+$/.test(k)
      ? `(?<![A-Za-z0-9_])${reEsc(k)}(?![A-Za-z0-9_])` : reEsc(k)).join("|"), "g");

  // root の中の本文に出てくる用語を、画面ごとに最初の1回だけタップできるようにする
  function linkTerms(root, used) {
    if (!root) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: n => n.parentElement.closest("pre, .term, button, .chips, h2, .tag")
        ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT
    });
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    for (const node of nodes) {
      const text = node.nodeValue;
      let m, last = 0, frag = null;
      TERM_RE.lastIndex = 0;
      while ((m = TERM_RE.exec(text))) {
        const gi = aliasMap.get(m[0]);
        if (gi === undefined || used.has(gi)) continue;
        used.add(gi);
        frag = frag || document.createDocumentFragment();
        frag.append(text.slice(last, m.index));
        const sp = document.createElement("span");
        sp.className = "term"; sp.dataset.term = gi; sp.textContent = m[0];
        frag.append(sp);
        last = m.index + m[0].length;
      }
      if (frag) { frag.append(text.slice(last)); node.replaceWith(frag); }
    }
  }

  const $sheet = document.createElement("div");
  $sheet.id = "sheet"; $sheet.hidden = true;
  document.body.append($sheet);
  $sheet.addEventListener("click", e => {
    const t = e.target.closest("[data-term]");
    if (t) return showTerm(+t.dataset.term);
    if (e.target.closest("[data-close]")) $sheet.hidden = true;
  });
  function showTerm(i) {
    const g = TERMS[i], l = rustById[g.first];
    const row = (k, v) => v ? `<div class="sh-r"><i>${k}</i><span>${v}</span></div>` : "";
    $sheet.innerHTML = `<div class="sh-bg" data-close></div>
      <div class="sh"><div class="sh-h"><b>${g.t}</b><button class="icon" data-close aria-label="閉じる">✕</button></div>
      <p>${g.d}</p>${row("TS", g.ts)}${row("Ruby", g.rb)}
      ${l ? `<p class="sh-f">初出：Day ${l.day}「${l.title}」</p>` : ""}</div>`;
    $sheet.hidden = false;
  }

  const INTERVALS = [1, 3, 7, 14, 30];

  // ---- 保存（トラックごと）----
  const mem = {};
  function load() {
    try { const s = localStorage.getItem(T.key); if (s) return JSON.parse(s); } catch (e) {}
    return mem[T.key] || { done: {}, q: {}, streak: 0, lastDay: null };
  }
  function save() {
    mem[T.key] = S;
    try { localStorage.setItem(T.key, JSON.stringify(S)); } catch (e) {}
  }
  let S = load();
  function switchTrack(id) {
    T = TRACKS[id]; setPref("rust10:tab", id);
    if (!T.soon) S = load();
    run = null; home();
  }

  const dayNum = (d = new Date()) => Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / 86400000);
  const today = () => dayNum();

  // ---- ハイライト ----
  const KW = /^(fn|let|mut|pub|struct|enum|impl|trait|for|in|if|else|match|loop|while|return|break|continue|use|mod|const|static|as|ref|move|async|await|where|type|self|Self|crate|super|dyn|true|false|unsafe)$/;
  const TY = /^(i8|i16|i32|i64|i128|isize|u8|u16|u32|u64|u128|usize|f32|f64|bool|char|str|String|Vec|Option|Result|Some|None|Ok|Err|Box|Rc|Arc|Mutex|HashMap)$/;
  const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  function hl(code) {
    const re = /(\/\/[^\n]*)|(r#"[\s\S]*?"#|"(?:\\.|[^"\\])*")|('(?:\\.|[^'\\])'(?!\w))|('[a-z_]+)|(#\[[^\]]*\])|(\b\d[\d_]*(?:\.\d+)?\b)|([A-Za-z_][A-Za-z0-9_]*!?)/g;
    let out = "", last = 0, m;
    while ((m = re.exec(code))) {
      out += esc(code.slice(last, m.index));
      const t = esc(m[0]);
      if (m[1]) out += `<span class="c">${t}</span>`;
      else if (m[2] || m[3]) out += `<span class="s">${t}</span>`;
      else if (m[4]) out += `<span class="lt">${t}</span>`;
      else if (m[5]) out += `<span class="at">${t}</span>`;
      else if (m[6]) out += `<span class="n">${t}</span>`;
      else if (m[7].endsWith("!")) out += `<span class="mac">${t}</span>`;
      else if (KW.test(m[7])) out += `<span class="k">${t}</span>`;
      else if (TY.test(m[7]) || /^[A-Z]/.test(m[7])) out += `<span class="t">${t}</span>`;
      else out += t;
      last = re.lastIndex;
    }
    return out + esc(code.slice(last));
  }
  const JS_KW = /^(const|let|var|function|return|import|export|default|from|if|else|for|of|in|new|class|extends|async|await|try|catch|throw|switch|case|break|typeof|this|true|false|null|undefined)$/;
  function hlJs(code) {
    const re = /(\/\/[^\n]*)|('(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\])*`)|(<\/?[A-Za-z][\w.]*|\/?>)|(\b\d+(?:\.\d+)?\b)|([A-Za-z_$][\w$]*)/g;
    let out = "", last = 0, m;
    while ((m = re.exec(code))) {
      out += esc(code.slice(last, m.index));
      const t = esc(m[0]);
      if (m[1]) out += `<span class="c">${t}</span>`;
      else if (m[2]) out += `<span class="s">${t}</span>`;
      else if (m[3]) out += `<span class="mac">${t}</span>`;
      else if (m[4]) out += `<span class="n">${t}</span>`;
      else if (JS_KW.test(m[5])) out += `<span class="k">${t}</span>`;
      else if (/^use[A-Z]/.test(m[5])) out += `<span class="lt">${t}</span>`;
      else if (/^[A-Z]/.test(m[5])) out += `<span class="t">${t}</span>`;
      else out += t;
      last = re.lastIndex;
    }
    return out + esc(code.slice(last));
  }
  // 設定ファイルやシェル：コメントだけ色を付ける
  const hlPlain = (c, lang) => esc(c).split("\n").map(line => {
    if (/^\s*(#|\/\/)/.test(line)) return `<span class="c">${line}</span>`;
    const cm = line.match(/^(.*?\S)(\s+#\s.*)$/);   // 行末のコメント
    let body = cm ? cm[1] : line, tail = cm ? `<span class="c">${cm[2]}</span>` : "";
    if (lang === "yaml") body = body.replace(/^(\s*-?\s*)([\w.\-/]+)(:)(?=\s|$)/, '$1<span class="k">$2</span>$3');
    if (lang === "dockerfile") body = body.replace(/^([A-Z]+)(?=\s)/, '<span class="k">$1</span>');
    return body + tail;
  }).join("\n");
  const codeBlock = (c, lang) => `<pre class="code"><code>${lang === "js" || lang === "ts" ? hlJs(c) : ["sh", "json", "yaml", "dockerfile", "hcl"].includes(lang) ? hlPlain(c, lang) : hl(c)}</code></pre>`;

  // ---- 英単語タップ（英語モード）----
  function wrapWords(root) {
    if (!root) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: n => n.parentElement.closest("pre, code, .w, button") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT
    });
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    for (const node of nodes) {
      const text = node.nodeValue, re = /[A-Za-z]+(?:'[a-z]+)?/g;
      let m, last = 0, frag = null;
      while ((m = re.exec(text))) {
        const key = m[0].toLowerCase();
        if (!EN_DICT[key]) continue;
        frag = frag || document.createDocumentFragment();
        frag.append(text.slice(last, m.index));
        const sp = document.createElement("span");
        sp.className = "w"; sp.dataset.w = key; sp.textContent = m[0];
        frag.append(sp);
        last = m.index + m[0].length;
      }
      if (frag) { frag.append(text.slice(last)); node.replaceWith(frag); }
    }
  }
  function showWord(w) {
    $sheet.innerHTML = `<div class="sh-bg" data-close></div>
      <div class="sh"><div class="sh-h"><b>${esc(w)}</b><button class="icon" data-close aria-label="閉じる">✕</button></div>
      <p>${esc(EN_DICT[w])}</p></div>`;
    $sheet.hidden = false;
  }
  // 行頭が "+" の行を「追加した行」としてハイライト
  const markedBlock = (c, lang) => {
    const h = lang === "ts" ? hlJs : hl;
    return `<pre class="code marked"><code>${c.split("\n").map(line =>
      line.startsWith("+") ? `<span class="add">${h(line.slice(1)) || " "}</span>`
                           : `<span class="ln">${h(line) || " "}</span>`).join("")}</code></pre>`;
  };
  const playUrl = c => "https://play.rust-lang.org/?version=stable&mode=debug&edition=2021&code=" + encodeURIComponent(c);

  // ---- 状態の計算 ----
  const isDone = id => !!S.done[id];
  const nextLesson = () => T.lessons.find(l => !isDone(l.id));
  const doneCount = () => T.lessons.filter(l => isDone(l.id)).length;
  const doneToday = () => Object.values(S.done).filter(d => d === today()).length;
  function currentStreak() {
    if (!S.lastDay) return 0;
    return today() - S.lastDay <= 1 ? S.streak : 0;
  }
  function dueReviews(excludeId, max = 2) {
    const t = today(), list = [];
    for (const l of T.lessons) {
      if (!isDone(l.id) || l.id === excludeId) continue;
      l.quiz.forEach((q, i) => {
        const id = l.id + "-" + i, st = S.q[id];
        if (st && st.due <= t) list.push({ lesson: l, q, id, due: st.due, box: st.box });
      });
    }
    list.sort((a, b) => a.box - b.box || a.due - b.due);
    return list.slice(0, max);
  }
  function grade(id, ok) {
    const st = S.q[id] || { box: 0, due: today() };
    if (ok) { st.box = Math.min(st.box + 1, INTERVALS.length - 1); st.due = today() + INTERVALS[st.box]; }
    else { st.box = 0; st.due = today() + 1; }
    S.q[id] = st;
  }

  // ---- 画面 ----
  const $app = document.getElementById("app");
  const view = html => { $app.innerHTML = html; window.scrollTo(0, 0); };

  function tabs() {
    return `<nav class="tabs">${TAB_ORDER.map(id => `<button class="${T.id === id ? "on" : ""}" data-tab="${id}">${TRACKS[id].name}</button>`).join("")}</nav>`;
  }

  function header() {
    const right = T.bilingual
      ? `<button class="txt" data-act="lang">${isEn() ? "日本語" : "English"}</button>`
      : T.id === "rust" ? `<button class="txt" data-act="glossary">用語集</button>` : "";
    return `<header class="top"><h1>Code <b>10分</b></h1><div>${right}<button class="icon" data-act="settings" aria-label="設定">⋯</button></div></header>${tabs()}`;
  }

  function home() {
    if (T.soon) {
      view(`${header()}<div class="hero"><div class="tag">準備中</div><h2>TS・Node は次の更新で追加します</h2>
        <p>TypeScript の中級 → Node.js → ハンズオン（grep / Shell / HTTPサーバー / Redis / Git を TS で作る）の順で作成中です。</p></div>`);
      return;
    }
    const nx = nextLesson(), dc = doneCount(), dt = doneToday(), st = currentStreak();
    const reviews = dueReviews(null, 99).length;
    const mins = nx && nx.handson ? 10 : 7;
    let hero;
    if (!nx) hero = `<div class="hero"><div class="tag">${ui("完走", "Finished")}</div><h2>${ui(`全${T.lessons.length}レッスン完了！`, `You finished all ${T.lessons.length} lessons!`)}</h2><p>${ui("復習は毎日ここから続けられます。", "You can review here every day.")}</p>${reviews ? `<button class="btn" data-act="review">${ui("復習", "Review")} ${Math.min(reviews, 5)}</button>` : ""}</div>`;
    else if (dt > 0) hero = `<div class="hero"><div class="tag ok">${ui("今日のぶん完了 ✓", "Done for today ✓")}</div><h2>${ui("余裕があれば次へ", "Next lesson, if you have time")}</h2><p>Day ${nx.day}「${tx(nx.title)}」</p><button class="btn ghost" data-open="${nx.id}">${ui("次へ進む", "Go next")}</button></div>`;
    else hero = `<div class="hero"><div class="tag">${ui("今日のレッスン", "Today's lesson")}</div><h2>Day ${nx.day}　${tx(nx.title)}</h2><p>${tx(nx.goal)}</p><button class="btn" data-open="${nx.id}">${ui(`はじめる（約${mins}分）`, `Start (about ${mins} min)`)}</button></div>`;

    const parts = T.parts.map(p => {
      const ls = p.ids.map(id => T.byId[id]);
      const n = ls.filter(l => isDone(l.id)).length;
      const items = ls.map(l => {
        const d = isDone(l.id), open = d || (nx && l.id === nx.id);
        return `<li class="${d ? "done" : ""} ${open ? "" : "locked"}" ${open ? `data-open="${l.id}"` : ""}><span class="num">${l.day}</span><span>${l.versus ? '<i class="vs">比較</i>' : ""}${tx(l.title)}</span><span class="mk">${d ? "✓" : open ? "›" : ""}</span></li>`;
      }).join("");
      const head = p.handson && p === T.parts.find(x => x.handson)
        ? `<h3 class="sec">ネクストステップ：ハンズオン</h3><p class="note">CodeCrafters の「Build your own X」形式。実際のツールを1日1ステージずつ作っていく。</p>` : "";
      return head + `<details ${nx && p.ids.includes(nx.id) ? "open" : ""}><summary>${tx(p.name)}<span>${n}/${ls.length}</span></summary><ul class="list">${items}</ul></details>`;
    }).join("");

    view(`${header()}
      <div class="stats">
        <div><b>${st}</b><span>${ui("日連続", "day streak")}</span></div>
        <div><b>${dc}</b><span>/ ${T.lessons.length} ${ui("完了", "done")}</span></div>
        <div ${reviews ? 'data-act="review" class="tap"' : ""}><b>${reviews}</b><span>${ui("復習待ち", "to review")}${reviews ? " ›" : ""}</span></div>
      </div>
      <div class="bar"><i style="width:${dc / T.lessons.length * 100}%"></i></div>
      ${hero}
      <h3 class="sec">${ui("カリキュラム", "Lessons")}</h3>
      ${parts}
      <p class="foot">${ui("ゴール", "Goal")}：${tx(T.goal)}</p>
      ${T.id === "react" ? `<p class="foot">${ui("章立ては react.dev の Learn に沿っています。解説とクイズはこのアプリのオリジナルです。", "The order follows Learn on react.dev. The text and quizzes are original to this app.")}</p>` : ""}`);
    if (isEn()) wrapWords($app.querySelector(".hero"));
  }

  // レッスン進行
  let run = null;
  function openLesson(id) {
    const l = T.lessons.find(x => x.id === id);
    const quiz = l.quiz.map((q, i) => ({ lesson: l, q, id: l.id + "-" + i }));
    run = { l, steps: ["learn", ...quiz.map(() => "quiz")], quiz, reviews: [], i: 0, qi: 0, score: 0, review: isDone(l.id) };
    if (!run.review) {
      run.reviews = dueReviews(l.id, 2);
      run.reviews.forEach(() => run.steps.push("rev"));
    }
    run.steps.push("end");
    step();
  }
  function reviewOnly() {
    const rs = dueReviews(null, 5);
    if (!rs.length) return home();
    run = { l: null, steps: [...rs.map(() => "rev"), "end"], quiz: [], reviews: rs, i: 0, qi: 0, ri: 0, score: 0, reviewOnly: true };
    step();
  }

  function progress() {
    const n = run.steps.length - 1;
    return `<div class="prog"><button class="icon" data-act="home" aria-label="閉じる">✕</button><div class="bar"><i style="width:${run.i / n * 100}%"></i></div></div>`;
  }

  function step() {
    const kind = run.steps[run.i];
    if (kind === "learn") return learn();
    if (kind === "quiz") return ask(run.quiz[run.i - 1], ui("クイズ ", "Quiz ") + run.i + " / " + run.quiz.length);
    if (kind === "rev") {
      const k = run.i - (run.reviewOnly ? 0 : 1 + run.quiz.length);
      const r = run.reviews[k];
      return ask(r, `${ui("復習", "Review")} · Day ${r.lesson.day} ${tx(r.lesson.title)}`, true);
    }
    return finish();
  }

  function learn() {
    const l = run.l;
    const cmp = l.compare ? `<h3 class="sec">${T.id === "ts" ? "Rust / Ruby" : "TS / Ruby"} と比べると</h3><div class="cmp">${l.compare.map(([k, v]) => `<div><b>${k}</b><p>${v}</p></div>`).join("")}</div>` : "";
    const marked = l.handson && /^\+/m.test(l.code);
    const play = T.id === "ts" || T.id === "infra" || T.id === "sec" ? ""
      : l.lang === "js"
      ? `<a class="link" href="https://${isEn() ? "" : "ja."}react.dev${l.doc}" target="_blank" rel="noopener">${ui("公式ドキュメントで読む ↗", "Read the official docs ↗")}</a>`
      : l.handson
      ? (marked ? `<p class="note"><span class="addkey"></span>色の付いた行が、このステージで追加した部分</p>` : "")
      : l.play === false
      ? `<p class="note">※ このコードは手元の <code>cargo run</code> で動かす想定です（Playgroundでは動きません）</p>`
      : `<a class="link" href="${playUrl(l.code)}" target="_blank" rel="noopener">Playgroundで動かす ↗</a>`;
    const terms = T.id === "rust" ? TERMS.filter(g => g.first === l.id) : [];
    const chips = terms.length ? `<div class="chips"><span>今日の用語</span>${terms.map(g => `<button class="chip" data-term="${g.i}">${g.t}</button>`).join("")}</div>` : "";
    const fullCode = l.full ? (T.id === "ts" ? TS_HANDSON_FULL : T.id === "sec" ? SEC_HANDSON_FULL : HANDSON_FULL)[l.full] : "";
    const full = fullCode ? `<details class="full"><summary>完成したコード全体（${fullCode.trimEnd().split("\n").length}行）</summary>${codeBlock(fullCode, l.lang)}</details>` : "";
    const tag = l.handson ? `ハンズオン　·　${l.projectName} ${l.stage} / ${l.stages}` : l.versus ? "比較で見るRust" : "";
    view(`${progress()}
      <div class="tag">Day ${l.day}${tag ? "　·　" + tag : ""}</div>
      <h2>${tx(l.title)}</h2>
      <p class="goal">${tx(l.goal)}</p>
      ${chips}
      <ul class="points">${tx(l.points).map(p => `<li>${p}</li>`).join("")}</ul>
      ${marked ? markedBlock(l.code, l.lang) : codeBlock(l.code, l.lang)}
      ${play}
      ${full}
      ${cmp}
      ${l.bug ? `<h3 class="sec">${l.bug.lang} でありがちなバグ</h3>${codeBlock(l.bug.code)}<p class="bugtx">${l.bug.text}</p>` : ""}
      <button class="btn" data-act="next">${ui("クイズへ", "Go to the quiz")}</button>`);
    if (T.id === "rust") {
      const used = new Set();
      $app.querySelectorAll(".goal, .points, .cmp, .bugtx").forEach(el => linkTerms(el, used));
    }
    if (isEn()) $app.querySelectorAll("h2, .goal, .points").forEach(wrapWords);
  }

  // 問題に専用のコードがないときは、その回のコードを添える（復習では最初から開く）
  function lessonCode(l, open) {
    if (!l.code) return "";
    const body = l.handson && /^\+/m.test(l.code) ? markedBlock(l.code, l.lang) : codeBlock(l.code, l.lang);
    return `<details class="full qcode"${open ? " open" : ""}><summary>${ui("この回のコード", "Code from this lesson")}</summary>${body}</details>`;
  }

  function ask(item, label, isReview) {
    const q = item.q, js = T.id !== "rust";
    const choices = tx(q.choices);
    const order = choices.map((c, i) => i).sort(() => Math.random() - 0.5);
    view(`${progress()}
      <div class="tag ${isReview ? "rev" : ""}">${label}</div>
      <div class="q">${tx(q.q)}</div>
      ${q.code ? codeBlock(q.code, item.lesson.lang) : lessonCode(item.lesson, isReview)}
      <div class="choices">${order.map(i => `<button class="choice" data-ch="${i}">${js ? choices[i] : esc(choices[i])}</button>`).join("")}</div>
      <div id="fb"></div>`);
    const used = new Set();
    if (T.id === "rust") linkTerms($app.querySelector(".q"), used);
    if (isEn()) wrapWords($app.querySelector(".q"));
    $app.querySelectorAll(".choice").forEach(b => b.addEventListener("click", () => {
      if ($app.querySelector(".choice.picked")) return;
      const pick = +b.dataset.ch, ok = pick === q.answer;
      b.classList.add("picked", ok ? "right" : "wrong");
      $app.querySelectorAll(".choice").forEach(x => { x.disabled = true; if (+x.dataset.ch === q.answer) x.classList.add("right"); });
      if (ok) run.score++;
      if (!run.review) grade(item.id, ok);
      save();
      const last = run.i === run.steps.length - 2;
      document.getElementById("fb").innerHTML = `<div class="fb ${ok ? "ok" : "ng"}"><b>${ok ? ui("正解！", "Correct!") : ui("おしい", "Not quite")}</b><p>${tx(q.why)}</p></div>
        <button class="btn" data-act="next">${last ? ui("おわり", "Finish") : ui("次へ", "Next")}</button>`;
      if (T.id === "rust") linkTerms(document.querySelector("#fb .fb p"), used);
      if (isEn()) { wrapWords(document.querySelector("#fb .fb p")); }
      document.querySelector("#fb .btn").scrollIntoView({ behavior: "smooth", block: "end" });
    }));
  }

  function finish() {
    const total = run.steps.length - (run.l && !run.reviewOnly ? 2 : 1);
    if (run.l && !run.review) {
      const first = doneToday() === 0;
      S.done[run.l.id] = today();
      if (first) {
        if (S.lastDay === today() - 1) S.streak++;
        else if (S.lastDay !== today()) S.streak = 1;
        S.lastDay = today();
      }
      save();
    }
    const nx = nextLesson();
    const more = !run.reviewOnly && nx ? `<button class="btn ghost" data-open="${nx.id}">${ui("余裕があれば次へ", "Next, if you have time")}：Day ${nx.day} ${tx(nx.title)}</button>` : "";
    view(`
      <div class="end">
        <div class="big">${run.score} / ${total}</div>
        <h2>${run.reviewOnly ? ui("復習おわり", "Review done") : run.review ? ui("おさらい完了", "Review done") : ui("今日のレッスン完了", "Lesson done")}</h2>
        <p>${currentStreak()} ${ui("日連続", "day streak")}　·　${doneCount()} / ${T.lessons.length} ${ui("レッスン", "lessons")}</p>
        <button class="btn" data-act="home">${ui("ホームへ", "Home")}</button>
        ${more}
      </div>`);
  }

  function glossary() {
    const list = TERMS.map(g => ({ g, day: rustById[g.first] ? rustById[g.first].day : 999 }))
      .sort((a, b) => a.day - b.day);
    view(`<div class="prog"><button class="icon" data-act="home" aria-label="閉じる">✕</button></div>
      <h2>用語集</h2>
      <p class="goal">${TERMS.length} 語。タップで説明が開きます。</p>
      <input id="gq" type="search" placeholder="検索（例：所有権、Option、スレッド）" autocomplete="off">
      <ul class="glist">${list.map(({ g, day }) => `<li data-term="${g.i}" data-s="${esc((g.t + " " + g.k.join(" ") + " " + g.d.replace(/<[^>]+>/g, "")).toLowerCase())}"><b>${g.t}</b><span>Day ${day}</span></li>`).join("")}</ul>`);
    document.getElementById("gq").addEventListener("input", e => {
      const q = e.target.value.trim().toLowerCase();
      $app.querySelectorAll(".glist li").forEach(li => { li.hidden = q && !li.dataset.s.includes(q); });
    });
  }

  function settings() {
    view(`<div class="prog"><button class="icon" data-act="home" aria-label="閉じる">✕</button></div>
      <h2>設定</h2>
      <p class="goal">学習記録はこの端末のブラウザに保存されています。</p>
      <button class="btn ghost" data-act="export">記録をコピー（バックアップ）</button>
      <textarea id="imp" placeholder="バックアップの文字列を貼り付け"></textarea>
      <button class="btn ghost" data-act="import">貼り付けた記録で復元</button>
      <button class="btn danger" data-act="reset">記録をすべてリセット</button>
      <p class="foot">${T.name} · ${T.lessons.length} レッスン</p>`);
  }

  // ---- イベント ----
  $app.addEventListener("click", async e => {
    const wd = e.target.closest("[data-w]");
    if (wd) return showWord(wd.dataset.w);
    const tb = e.target.closest("[data-tab]");
    if (tb) return switchTrack(tb.dataset.tab);
    const tm = e.target.closest("[data-term]");
    if (tm) return showTerm(+tm.dataset.term);
    const o = e.target.closest("[data-open]");
    if (o) return openLesson(+o.dataset.open);
    const a = e.target.closest("[data-act]");
    if (!a) return;
    const act = a.dataset.act;
    if (act === "home") { run = null; home(); }
    else if (act === "next") { run.i++; step(); }
    else if (act === "review") reviewOnly();
    else if (act === "settings") settings();
    else if (act === "glossary") glossary();
    else if (act === "lang") { lang = isEn() ? "ja" : "en"; setPref("rust10:lang", lang); home(); }
    else if (act === "export") {
      const s = JSON.stringify(S);
      try { await navigator.clipboard.writeText(s); a.textContent = "コピーしました ✓"; }
      catch (err) { const t = document.getElementById("imp"); t.value = s; t.select(); a.textContent = "下の欄からコピーしてください"; }
    } else if (act === "import") {
      const s = document.getElementById("imp").value.trim();
      if (s) { try { const v = JSON.parse(s); if (!v.done) throw 0; S = v; save(); home(); } catch (err) { a.textContent = "読み込めませんでした"; } }
    } else if (act === "reset") {
      if (a.dataset.sure) { S = { done: {}, q: {}, streak: 0, lastDay: null }; save(); home(); }
      else { a.dataset.sure = "1"; a.textContent = "もう一度押すと全部消えます"; }
    }
  });

  home();

  if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost")) {
    navigator.serviceWorker.register("sw.js").catch(() => {});
  }
})();
