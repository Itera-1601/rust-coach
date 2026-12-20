// Rust 10分 — アプリ本体
(function () {
  const PARTS = [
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
  const byId = {};
  for (const l of LESSONS) {
    if (COMPARE[l.id] && !l.compare) l.compare = COMPARE[l.id];
    if (BUGS[l.id]) l.bug = BUGS[l.id];
    if (EXTRA_QUIZ[l.id] && l.quiz.length === 3) l.quiz.push(EXTRA_QUIZ[l.id]);
    byId[l.id] = l;
  }
  const ORDERED = PARTS.flatMap(p => p.ids.map(id => byId[id]));
  ORDERED.forEach((l, i) => l.day = i + 1);
  LESSONS.length = 0;
  LESSONS.push(...ORDERED);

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
    const g = TERMS[i], l = byId[g.first];
    const row = (k, v) => v ? `<div class="sh-r"><i>${k}</i><span>${v}</span></div>` : "";
    $sheet.innerHTML = `<div class="sh-bg" data-close></div>
      <div class="sh"><div class="sh-h"><b>${g.t}</b><button class="icon" data-close aria-label="閉じる">✕</button></div>
      <p>${g.d}</p>${row("TS", g.ts)}${row("Ruby", g.rb)}
      ${l ? `<p class="sh-f">初出：Day ${l.day}「${l.title}」</p>` : ""}</div>`;
    $sheet.hidden = false;
  }

  const INTERVALS = [1, 3, 7, 14, 30];
  const KEY = "rust10:v1";

  // ---- 保存 ----
  let mem = null;
  function load() {
    try { const s = localStorage.getItem(KEY); if (s) return JSON.parse(s); } catch (e) {}
    return mem || { done: {}, q: {}, streak: 0, lastDay: null };
  }
  function save() {
    mem = S;
    try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {}
  }
  let S = load();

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
  const codeBlock = c => `<pre class="code"><code>${hl(c)}</code></pre>`;
  // 行頭が "+" の行を「追加した行」としてハイライト
  const markedBlock = c => `<pre class="code marked"><code>${c.split("\n").map(line =>
    line.startsWith("+") ? `<span class="add">${hl(line.slice(1)) || " "}</span>`
                         : `<span class="ln">${hl(line) || " "}</span>`).join("")}</code></pre>`;
  const playUrl = c => "https://play.rust-lang.org/?version=stable&mode=debug&edition=2021&code=" + encodeURIComponent(c);

  // ---- 状態の計算 ----
  const isDone = id => !!S.done[id];
  const nextLesson = () => LESSONS.find(l => !isDone(l.id));
  const doneCount = () => LESSONS.filter(l => isDone(l.id)).length;
  const doneToday = () => Object.values(S.done).filter(d => d === today()).length;
  function currentStreak() {
    if (!S.lastDay) return 0;
    return today() - S.lastDay <= 1 ? S.streak : 0;
  }
  function dueReviews(excludeId, max = 2) {
    const t = today(), list = [];
    for (const l of LESSONS) {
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

  function home() {
    const nx = nextLesson(), dc = doneCount(), dt = doneToday(), st = currentStreak();
    const reviews = dueReviews(null, 99).length;
    let hero;
    if (!nx) hero = `<div class="hero"><div class="tag">完走</div><h2>全${LESSONS.length}レッスン完了！</h2><p>復習は毎日ここから続けられます。</p>${reviews ? `<button class="btn" data-act="review">復習 ${Math.min(reviews, 5)}問</button>` : ""}</div>`;
    else if (dt > 0) hero = `<div class="hero"><div class="tag ok">今日のぶん完了 ✓</div><h2>余裕があれば次へ</h2><p>Day ${nx.day}「${nx.title}」</p><button class="btn ghost" data-open="${nx.id}">次へ進む</button></div>`;
    else hero = `<div class="hero"><div class="tag">今日のレッスン</div><h2>Day ${nx.day}　${nx.title}</h2><p>${nx.goal}</p><button class="btn" data-open="${nx.id}">はじめる（約${nx.handson ? 10 : 7}分）</button></div>`;

    const parts = PARTS.map(p => {
      const ls = p.ids.map(id => byId[id]);
      const n = ls.filter(l => isDone(l.id)).length;
      const items = ls.map(l => {
        const d = isDone(l.id), open = d || (nx && l.id === nx.id);
        return `<li class="${d ? "done" : ""} ${open ? "" : "locked"}" ${open ? `data-open="${l.id}"` : ""}><span class="num">${l.day}</span><span>${l.versus ? '<i class="vs">比較</i>' : ""}${l.title}</span><span class="mk">${d ? "✓" : open ? "›" : ""}</span></li>`;
      }).join("");
      const head = p.handson && p === PARTS.find(x => x.handson)
        ? `<h3 class="sec">ネクストステップ：ハンズオン</h3><p class="note">CodeCrafters の「Build your own X」形式。実際のツールを1日1ステージずつ作っていく。</p>` : "";
      return head + `<details ${nx && p.ids.includes(nx.id) ? "open" : ""}><summary>${p.name}<span>${n}/${ls.length}</span></summary><ul class="list">${items}</ul></details>`;
    }).join("");

    view(`
      <header class="top"><h1>Rust <b>10分</b></h1><div><button class="txt" data-act="glossary">用語集</button><button class="icon" data-act="settings" aria-label="設定">⋯</button></div></header>
      <div class="stats">
        <div><b>${st}</b><span>日連続</span></div>
        <div><b>${dc}</b><span>/ ${LESSONS.length} 完了</span></div>
        <div ${reviews ? 'data-act="review" class="tap"' : ""}><b>${reviews}</b><span>復習待ち${reviews ? " ›" : ""}</span></div>
      </div>
      <div class="bar"><i style="width:${dc / LESSONS.length * 100}%"></i></div>
      ${hero}
      <h3 class="sec">カリキュラム</h3>
      ${parts}
      <p class="foot">ゴール：CLIツールとWebサーバーを書けるようになる</p>`);
  }

  // レッスン進行
  let run = null;
  function openLesson(id) {
    const l = LESSONS.find(x => x.id === id);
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
    if (kind === "quiz") return ask(run.quiz[run.i - 1], "クイズ " + run.i + " / " + run.quiz.length);
    if (kind === "rev") {
      const k = run.i - (run.reviewOnly ? 0 : 1 + run.quiz.length);
      const r = run.reviews[k];
      return ask(r, `復習 · Day ${r.lesson.day} ${r.lesson.title}`, true);
    }
    return finish();
  }

  function learn() {
    const l = run.l;
    const cmp = l.compare ? `<h3 class="sec">TS / Ruby と比べると</h3><div class="cmp">${l.compare.map(([k, v]) => `<div><b>${k}</b><p>${v}</p></div>`).join("")}</div>` : "";
    const marked = l.handson && /^\+/m.test(l.code);
    const play = l.handson
      ? (marked ? `<p class="note"><span class="addkey"></span>色の付いた行が、このステージで追加した部分</p>` : "")
      : l.play === false
      ? `<p class="note">※ このコードは手元の <code>cargo run</code> で動かす想定です（Playgroundでは動きません）</p>`
      : `<a class="link" href="${playUrl(l.code)}" target="_blank" rel="noopener">Playgroundで動かす ↗</a>`;
    const terms = TERMS.filter(g => g.first === l.id);
    const chips = terms.length ? `<div class="chips"><span>今日の用語</span>${terms.map(g => `<button class="chip" data-term="${g.i}">${g.t}</button>`).join("")}</div>` : "";
    const full = l.full ? `<details class="full"><summary>完成したコード全体（${HANDSON_FULL[l.full].trimEnd().split("\n").length}行）</summary>${codeBlock(HANDSON_FULL[l.full])}</details>` : "";
    const tag = l.handson ? `ハンズオン　·　${l.projectName} ${l.stage} / ${l.stages}` : l.versus ? "比較で見るRust" : "";
    view(`${progress()}
      <div class="tag">Day ${l.day}${tag ? "　·　" + tag : ""}</div>
      <h2>${l.title}</h2>
      <p class="goal">${l.goal}</p>
      ${chips}
      <ul class="points">${l.points.map(p => `<li>${p}</li>`).join("")}</ul>
      ${marked ? markedBlock(l.code) : codeBlock(l.code)}
      ${play}
      ${full}
      ${cmp}
      ${l.bug ? `<h3 class="sec">${l.bug.lang} でありがちなバグ</h3>${codeBlock(l.bug.code)}<p class="bugtx">${l.bug.text}</p>` : ""}
      <button class="btn" data-act="next">クイズへ</button>`);
    const used = new Set();
    $app.querySelectorAll(".goal, .points, .cmp, .bugtx").forEach(el => linkTerms(el, used));
  }

  function ask(item, label, isReview) {
    const q = item.q;
    const order = q.choices.map((c, i) => i).sort(() => Math.random() - 0.5);
    view(`${progress()}
      <div class="tag ${isReview ? "rev" : ""}">${label}</div>
      <div class="q">${q.q}</div>
      ${q.code ? codeBlock(q.code) : ""}
      <div class="choices">${order.map(i => `<button class="choice" data-ch="${i}">${esc(q.choices[i])}</button>`).join("")}</div>
      <div id="fb"></div>`);
    const used = new Set();
    linkTerms($app.querySelector(".q"), used);
    $app.querySelectorAll(".choice").forEach(b => b.addEventListener("click", () => {
      if ($app.querySelector(".choice.picked")) return;
      const pick = +b.dataset.ch, ok = pick === q.answer;
      b.classList.add("picked", ok ? "right" : "wrong");
      $app.querySelectorAll(".choice").forEach(x => { x.disabled = true; if (+x.dataset.ch === q.answer) x.classList.add("right"); });
      if (ok) run.score++;
      if (!run.review) grade(item.id, ok);
      save();
      const last = run.i === run.steps.length - 2;
      document.getElementById("fb").innerHTML = `<div class="fb ${ok ? "ok" : "ng"}"><b>${ok ? "正解！" : "おしい"}</b><p>${q.why}</p></div>
        <button class="btn" data-act="next">${last ? "おわり" : "次へ"}</button>`;
      linkTerms(document.querySelector("#fb .fb p"), used);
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
    const more = !run.reviewOnly && nx ? `<button class="btn ghost" data-open="${nx.id}">余裕があれば次へ：Day ${nx.day} ${nx.title}</button>` : "";
    view(`
      <div class="end">
        <div class="big">${run.score} / ${total}</div>
        <h2>${run.reviewOnly ? "復習おわり" : run.review ? "おさらい完了" : "今日のレッスン完了"}</h2>
        <p>${currentStreak()} 日連続　·　${doneCount()} / ${LESSONS.length} レッスン</p>
        <button class="btn" data-act="home">ホームへ</button>
        ${more}
      </div>`);
  }

  function glossary() {
    const list = TERMS.map(g => ({ g, day: byId[g.first] ? byId[g.first].day : 999 }))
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
      <p class="foot">Rust 10分 · ${LESSONS.length} レッスン</p>`);
  }

  // ---- イベント ----
  $app.addEventListener("click", async e => {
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

  if ("serviceWorker" in navigator && location.protocol === "https:") {
    navigator.serviceWorker.register("sw.js").catch(() => {});
  }
})();
