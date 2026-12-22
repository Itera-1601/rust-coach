# React タブの教材データ（日本語 / A2 レベルの英語）
# react.dev の Learn の章立てに沿って、解説・クイズは自作。各レッスンに公式ページへのリンクを付ける
# quiz の choices は先頭が正解（アプリ側でシャッフル）
# test: 検証スクリプト（tools/check_react.mjs）が使う、レンダー結果の期待値など

PARTS = [
  ("start", {"ja": "はじめに", "en": "Get started"}),
  ("ui", {"ja": "UIを記述する", "en": "Describing the UI"}),
  ("interact", {"ja": "インタラクティビティ", "en": "Adding interactivity"}),
  ("state", {"ja": "stateの管理", "en": "Managing state"}),
  ("escape", {"ja": "避難ハッチ", "en": "Escape hatches"}),
]

LESSONS = []
def L(**kw):
    LESSONS.append(kw)

def Q(q_ja, q_en, ch_ja, ch_en, why_ja, why_en, code=None):
    d = {"q": {"ja": q_ja, "en": q_en}, "choices": {"ja": ch_ja, "en": ch_en}, "why": {"ja": why_ja, "en": why_en}}
    if code: d["code"] = code
    return d

# ───────────────────────── はじめに ─────────────────────────
L(id=1, part="start", doc="/learn",
  title={"ja": "React の全体像", "en": "React in one page"},
  goal={"ja": "コンポーネント・JSX・state をざっくりつかむ", "en": "Get a quick idea of components, JSX and state"},
  points={"ja": [
    "React は<b>コンポーネント</b>（UI の部品）を組み合わせて画面を作るライブラリ。コンポーネントは JSX を返す普通の関数。",
    "JSX は JS の中に書く HTML のような書き方。<code>class</code> ではなく <code>className</code> を使う。",
    "<code>{ }</code> の中に JS の値や式を書ける。リストは <code>map</code>、条件は <code>&amp;&amp;</code> や三項演算子。",
    "画面に「覚えておく値」は <code>useState</code> で持つ。値を更新すると、React が画面を描き直す。"
  ], "en": [
    "React is a library for building screens from <b>components</b> (parts of the UI). A component is a normal function. It returns JSX.",
    "JSX looks like HTML, but you write it inside JS. Use <code>className</code>, not <code>class</code>.",
    "You can put JS values in <code>{ }</code>. Use <code>map</code> for lists. Use <code>&amp;&amp;</code> or <code>? :</code> for conditions.",
    "A component keeps values with <code>useState</code>. When you change the value, React draws the screen again."
  ]},
  code=r'''import { useState } from 'react';

function MyButton() {
  const [count, setCount] = useState(0);
  return (
    <button onClick={() => setCount(count + 1)}>
      Clicked {count} times
    </button>
  );
}

export default function App() {
  return (
    <div>
      <h1>Welcome</h1>
      <MyButton />
      <MyButton />
    </div>
  );
}''',
  test={"html": "<div><h1>Welcome</h1><button>Clicked <!-- -->0<!-- --> times</button><button>Clicked <!-- -->0<!-- --> times</button></div>"},
  quiz=[
    Q("上のアプリで、1つ目のボタンを2回押すと？", "In this app, you click the first button two times. What happens?",
      ["1つ目は「Clicked 2 times」、2つ目は「Clicked 0 times」のまま", "両方とも「Clicked 2 times」になる", "両方とも「Clicked 1 times」になる", "エラーになる"],
      ["The first says \"Clicked 2 times\". The second still says \"Clicked 0 times\".", "Both say \"Clicked 2 times\".", "Both say \"Clicked 1 times\".", "You get an error."],
      "同じコンポーネントを2回使っても、state はそれぞれ別に持つ。", "You use the same component two times, but each one has its own state."),
    Q("JSX で CSS クラスを付ける属性は？", "Which attribute adds a CSS class in JSX?",
      ["className", "class", "cssClass", "styleName"], ["className", "class", "cssClass", "styleName"],
      "<code>class</code> は JS の予約語なので、DOM のプロパティ名と同じ <code>className</code> を使う。", "<code>class</code> is a reserved word in JS, so JSX uses <code>className</code>, like the DOM property."),
    Q("コンポーネント名のルールは？", "What is the rule for component names?",
      ["大文字で始める（MyButton）", "小文字で始める（myButton）", "最後に Component を付ける", "ハイフンを入れる（my-button）"],
      ["Start with a capital letter (MyButton)", "Start with a small letter (myButton)", "End with \"Component\"", "Use a hyphen (my-button)"],
      "小文字で始まるタグ（div など）は HTML タグとして扱われる。", "Tags that start with a small letter (like div) are HTML tags."),
  ])

L(id=2, part="start", doc="/learn/tutorial-tic-tac-toe",
  title={"ja": "チュートリアル：三目並べ", "en": "Tutorial: Tic-Tac-Toe"},
  goal={"ja": "state の持ち上げと、イミュータブルな更新", "en": "Lift state up and update it without changing the old data"},
  points={"ja": [
    "9 個のマス（Square）の状態は、親の <code>Board</code> が配列 1 つで持つ。子は props で値と「押されたときの関数」を受け取るだけ。",
    "このように state を共通の親に移すことを <b>state の持ち上げ</b>と呼ぶ。勝敗の判定も親でできる。",
    "配列は直接書き換えず、<code>slice()</code> でコピーしてから変更し、新しい配列を set する（<b>イミュータブル</b>）。",
    "古い配列が残るので、手番の履歴（タイムトラベル）も作れる。"
  ], "en": [
    "The parent <code>Board</code> keeps the state of all 9 squares in one array. Each child Square only gets a value and a click function through props.",
    "Moving state to a common parent is called <b>lifting state up</b>. Now the parent can also check the winner.",
    "Do not change the array. Copy it with <code>slice()</code>, change the copy, and set the new array (<b>immutable</b> update).",
    "The old arrays stay, so you can also keep a history of moves (time travel)."
  ]},
  code=r'''import { useState } from 'react';

function Square({ value, onSquareClick }) {
  return <button onClick={onSquareClick}>{value}</button>;
}

export default function Board() {
  const [squares, setSquares] = useState(Array(9).fill(null));
  const [xIsNext, setXIsNext] = useState(true);

  function handleClick(i) {
    if (squares[i]) return;
    const next = squares.slice();
    next[i] = xIsNext ? 'X' : 'O';
    setSquares(next);
    setXIsNext(!xIsNext);
  }

  return (
    <div>
      {squares.map((v, i) => (
        <Square key={i} value={v} onSquareClick={() => handleClick(i)} />
      ))}
    </div>
  );
}''',
  quiz=[
    Q("<code>onSquareClick={handleClick(0)}</code> と書くと？", "You write <code>onSquareClick={handleClick(0)}</code>. What happens?",
      ["レンダー中に handleClick が呼ばれ、state 更新→再レンダーが止まらなくなる", "クリックしたときだけ呼ばれる", "何も起きない", "0 番目のマスだけ押せなくなる"],
      ["handleClick runs during render. It sets state, renders again, and never stops.", "It runs only when you click.", "Nothing happens.", "Only square 0 stops working."],
      "関数を「渡す」なら <code>() =&gt; handleClick(0)</code>。括弧を付けるとその場で「呼ぶ」ことになる。", "To pass a function, write <code>() =&gt; handleClick(0)</code>. With () you call it right now."),
    Q("なぜ <code>squares.slice()</code> でコピーしてから変更する？", "Why do we copy with <code>squares.slice()</code> before we change it?",
      ["React が変更に気づけるようにし、古い状態も残せるから", "slice の方が速いから", "配列は変更できない型だから", "TypeScript のルールだから"],
      ["So React can see the change, and we can keep the old state too.", "slice is faster.", "Arrays cannot change in JS.", "It is a TypeScript rule."],
      "同じ配列を書き換えて set しても、React には「同じもの」に見える。", "If you change the same array and set it, React sees the same object."),
    Q("Square がそれぞれ state を持つのをやめて、Board に集めた理由は？", "Why do we keep the state in Board, not in each Square?",
      ["勝敗の判定などで、親が全部のマスの値を知る必要があるから", "Square では useState が使えないから", "コードが短くなるから", "見た目をそろえるため"],
      ["The parent needs all the values, for example to find the winner.", "Square cannot use useState.", "The code gets shorter.", "To make them look the same."],
      "複数のコンポーネントが同じデータを使うときは、共通の親に置く。", "When many components need the same data, keep it in their common parent."),
  ])

L(id=3, part="start", doc="/learn/thinking-in-react",
  title={"ja": "React の流儀", "en": "Thinking in React"},
  goal={"ja": "画面をコンポーネントに分けて、state の置き場所を決める", "en": "Split a screen into components and decide where state lives"},
  points={"ja": [
    "① デザインをコンポーネントの階層に分ける ② まず state なしの静的版を作る ③ 必要最小限の state を見つける ④ state をどこに置くか決める ⑤ 逆向きのデータフロー（子→親）を足す。",
    "時間で変わらない・props で来る・他から計算できるものは <b>state ではない</b>。",
    "state は、それを使うコンポーネントたちの<b>共通の親</b>に置く。",
    "子が親の state を変えたいときは、親から <code>onChange</code> のような関数を props で渡す。"
  ], "en": [
    "Five steps: (1) Break the design into a tree of components. (2) Build a static version with no state. (3) Find the minimal state. (4) Decide where the state lives. (5) Add inverse data flow (child to parent).",
    "It is <b>not state</b> if it never changes, comes from props, or you can calculate it from other data.",
    "Put state in the <b>common parent</b> of all components that use it.",
    "If a child wants to change the parent's state, the parent passes a function like <code>onChange</code> through props."
  ]},
  code=r'''import { useState } from 'react';

const PRODUCTS = [
  { name: 'Apple', stocked: true },
  { name: 'Passionfruit', stocked: false },
];

function SearchBar({ text, onTextChange }) {
  return <input value={text} onChange={e => onTextChange(e.target.value)} />;
}

function ProductList({ products, text }) {
  const shown = products.filter(p => p.name.toLowerCase().includes(text.toLowerCase()));
  return <ul>{shown.map(p => <li key={p.name}>{p.name}</li>)}</ul>;
}

export default function App() {
  const [text, setText] = useState('');
  return (
    <>
      <SearchBar text={text} onTextChange={setText} />
      <ProductList products={PRODUCTS} text={text} />
    </>
  );
}''',
  quiz=[
    Q("上の例で、絞り込んだ後のリスト <code>shown</code> を state にしない理由は？", "In this example, why is the filtered list <code>shown</code> not state?",
      ["products と text から毎回計算できるから", "配列は state にできないから", "子コンポーネントだから", "表示しないから"],
      ["We can calculate it from products and text each time.", "Arrays cannot be state.", "It is in a child component.", "We do not show it."],
      "計算できる値を state にすると、元のデータとずれるバグの原因になる。", "If you keep values you can calculate in state, they can get out of sync."),
    Q("<code>text</code> の state を App に置いた理由は？", "Why does the <code>text</code> state live in App?",
      ["SearchBar と ProductList の両方が使うから", "App が一番上だから必ずそこに置く", "input は state を持てないから", "速くなるから"],
      ["Both SearchBar and ProductList use it.", "State must always be in the top component.", "Inputs cannot have state.", "It is faster."],
      "使う側の共通の親に置く。いつも一番上に置くわけではない。", "Put it in the common parent of the users. Not always at the top."),
    Q("SearchBar から App の state を変える方法は？", "How does SearchBar change the state in App?",
      ["App から渡された onTextChange を呼ぶ", "App の text に直接代入する", "グローバル変数に入れる", "SearchBar でも useState を作る"],
      ["It calls onTextChange, which App passed down.", "It sets App's text directly.", "It uses a global variable.", "It makes its own useState."],
      "データは親から子へ流れ、変更の依頼は関数を通して子から親へ届く。", "Data goes down from parent to child. Change requests go up through functions."),
  ])

# ───────────────────────── UIを記述する ─────────────────────────
L(id=4, part="ui", doc="/learn/your-first-component",
  title={"ja": "初めてのコンポーネント", "en": "Your first component"},
  goal={"ja": "コンポーネントを定義して使う", "en": "Define a component and use it"},
  points={"ja": [
    "コンポーネントはマークアップを返す JS の関数。名前は<b>大文字</b>で始める。",
    "<code>return</code> の JSX が複数行なら <code>( )</code> で囲む。囲まないと <code>return</code> の後の行が無視される。",
    "コンポーネントの中で別のコンポーネントを<b>定義しない</b>。毎回別物として作り直され、遅くなりバグの元になる。",
    "定義はトップレベルで行い、使うときは <code>&lt;Profile /&gt;</code> のようにタグとして書く。"
  ], "en": [
    "A component is a JS function that returns markup. Its name starts with a <b>capital letter</b>.",
    "If the JSX after <code>return</code> has many lines, put it in <code>( )</code>. Without them, the lines after <code>return</code> are ignored.",
    "<b>Do not define</b> a component inside another component. React makes it again every time. This is slow and causes bugs.",
    "Define components at the top level. Use them like tags: <code>&lt;Profile /&gt;</code>."
  ]},
  code=r'''function Profile() {
  return <img src="https://i.imgur.com/MK3eW3As.jpg" alt="Katherine Johnson" />;
}

export default function Gallery() {
  return (
    <section>
      <h1>Amazing scientists</h1>
      <Profile />
      <Profile />
    </section>
  );
}''',
  test={"html": "<section><h1>Amazing scientists</h1><img src=\"https://i.imgur.com/MK3eW3As.jpg\" alt=\"Katherine Johnson\"/><img src=\"https://i.imgur.com/MK3eW3As.jpg\" alt=\"Katherine Johnson\"/></section>"},
  quiz=[
    Q("このコンポーネントは何を返す？", "What does this component return?",
      ["undefined（何も表示されない）", "&lt;h1&gt;Hi&lt;/h1&gt;", "エラーで止まる", "空の div"],
      ["undefined (nothing shows)", "&lt;h1&gt;Hi&lt;/h1&gt;", "It stops with an error", "An empty div"],
      "<code>return</code> の直後で改行すると、JS はそこで文を終えてしまう。<code>( )</code> で囲む。", "If you break the line right after <code>return</code>, JS ends the statement there. Use <code>( )</code>.",
      code="function Hello() {\n  return\n    <h1>Hi</h1>;\n}"),
    Q("<code>&lt;profile /&gt;</code>（小文字）と書くと？", "You write <code>&lt;profile /&gt;</code> (small letter). What happens?",
      ["HTML の profile タグとして扱われ、コンポーネントは使われない", "Profile コンポーネントが表示される", "コンパイルエラー", "自動で大文字に直される"],
      ["React treats it as an HTML tag. Your component is not used.", "Your Profile component shows.", "It does not compile.", "React changes it to a capital letter."],
      "小文字はブラウザの組み込みタグ、大文字は自分のコンポーネント。", "Small letters mean built-in browser tags. Capital letters mean your components."),
    Q("コンポーネントの中で別のコンポーネントを定義すると？", "You define a component inside another component. What is the problem?",
      ["親が再レンダーするたびに別のコンポーネントとして作り直され、子の state が消える", "コンパイルエラーになる", "何も問題ない", "子が表示されない"],
      ["Each time the parent renders, React sees a new component. The child loses its state.", "It does not compile.", "No problem.", "The child does not show."],
      "定義はファイルのトップレベルに書く。", "Write component definitions at the top level of the file."),
  ])

L(id=5, part="ui", doc="/learn/importing-and-exporting-components",
  title={"ja": "コンポーネントの import と export", "en": "Importing and exporting components"},
  goal={"ja": "ファイルを分けてコンポーネントを使う", "en": "Split components into files"},
  points={"ja": [
    "1 ファイルに <b>default export</b> は 1 つだけ。<b>named export</b> はいくつでも。",
    "default は <code>import Gallery from './Gallery'</code>（名前は自由）、named は <code>import { Profile } from './Gallery'</code>（名前は同じ）。",
    "チームでどちらかに統一することが多い。",
    "ファイルを分けると、再利用しやすく見通しがよくなる。"
  ], "en": [
    "A file can have only one <b>default export</b>. It can have many <b>named exports</b>.",
    "Default: <code>import Gallery from './Gallery'</code> (any name). Named: <code>import { Profile } from './Gallery'</code> (same name).",
    "Many teams choose one style and use it everywhere.",
    "Splitting files makes components easy to reuse and easy to read."
  ]},
  code=r'''// Gallery.js
export function Profile() {
  return <img src="https://i.imgur.com/QIrZWGIs.jpg" alt="Alan L. Hart" />;
}

export default function Gallery() {
  return (
    <section>
      <Profile />
      <Profile />
    </section>
  );
}

// App.js
import Gallery, { Profile } from './Gallery.js';''',
  play=False,
  quiz=[
    Q("<code>export default function Gallery()</code> を import する正しい書き方は？", "How do you import <code>export default function Gallery()</code>?",
      ["import Gallery from './Gallery.js'", "import { Gallery } from './Gallery.js'", "import default Gallery from './Gallery.js'", "require Gallery './Gallery.js'"],
      ["import Gallery from './Gallery.js'", "import { Gallery } from './Gallery.js'", "import default Gallery from './Gallery.js'", "require Gallery './Gallery.js'"],
      "default は波かっこなし。named は波かっこあり。", "No braces for default. Braces for named."),
    Q("1 ファイルに default export はいくつ？", "How many default exports can one file have?",
      ["1 つまで", "2 つまで", "いくつでも", "0 個（React では使えない）"], ["Only one", "Two", "Any number", "Zero (React does not allow it)"],
      "named export はいくつでも置ける。", "You can have many named exports."),
    Q("<code>export function Profile()</code> を <code>import Profile from './Gallery.js'</code> で読むと？", "You import <code>export function Profile()</code> with <code>import Profile from './Gallery.js'</code>. What do you get?",
      ["Profile ではなく default export（Gallery）が入る", "Profile が入る", "両方が入る", "自動で named として扱われる"],
      ["You get the default export (Gallery), not Profile.", "You get Profile.", "You get both.", "JS treats it as named automatically."],
      "波かっこなしは「default を好きな名前で受け取る」という意味。", "No braces means \"give me the default export, with this name\"."),
  ])

L(id=6, part="ui", doc="/learn/writing-markup-with-jsx",
  title={"ja": "JSX でマークアップを書く", "en": "Writing markup with JSX"},
  goal={"ja": "JSX の 3 つのルール", "en": "The three rules of JSX"},
  points={"ja": [
    "① 返すのは<b>ルート要素 1 つ</b>。並べたいときは <code>&lt;&gt;...&lt;/&gt;</code>（フラグメント）で包む。",
    "② タグは<b>必ず閉じる</b>。<code>&lt;img /&gt;</code>、<code>&lt;li&gt;...&lt;/li&gt;</code>。",
    "③ 属性は<b>キャメルケース</b>：<code>className</code>、<code>onClick</code>、<code>strokeWidth</code>。ただし <code>aria-*</code> と <code>data-*</code> はハイフンのまま。",
    "JSX は内部で JS のオブジェクトに変換される。だから関数から 2 つのものを同時には返せない。"
  ], "en": [
    "(1) Return <b>one root element</b>. To return many, wrap them in <code>&lt;&gt;...&lt;/&gt;</code> (a Fragment).",
    "(2) <b>Close all tags</b>: <code>&lt;img /&gt;</code>, <code>&lt;li&gt;...&lt;/li&gt;</code>.",
    "(3) Use <b>camelCase</b> for most attributes: <code>className</code>, <code>onClick</code>, <code>strokeWidth</code>. But <code>aria-*</code> and <code>data-*</code> keep hyphens.",
    "JSX becomes JS objects. A function cannot return two objects at once, so you need one root."
  ]},
  code=r'''export default function TodoList() {
  return (
    <>
      <h1>Hedy Lamarr's Todos</h1>
      <img src="https://i.imgur.com/yXOvdOSs.jpg" alt="Hedy Lamarr" className="photo" />
      <ul>
        <li>Invent new traffic lights</li>
        <li>Rehearse a movie scene</li>
      </ul>
    </>
  );
}''',
  test={"html": "<h1>Hedy Lamarr&#x27;s Todos</h1><img src=\"https://i.imgur.com/yXOvdOSs.jpg\" alt=\"Hedy Lamarr\" class=\"photo\"/><ul><li>Invent new traffic lights</li><li>Rehearse a movie scene</li></ul>"},
  quiz=[
    Q("このコードは？", "What happens with this code?",
      ["コンパイルエラー（ルート要素が 2 つ）", "h1 と p が並んで表示される", "h1 だけ表示される", "p だけ表示される"],
      ["It does not compile (two root elements).", "h1 and p show.", "Only h1 shows.", "Only p shows."],
      "<code>&lt;&gt;</code> と <code>&lt;/&gt;</code> で包むと通る。", "Wrap them in <code>&lt;&gt;</code> and <code>&lt;/&gt;</code>.",
      code="function A() {\n  return (\n    <h1>Title</h1>\n    <p>Text</p>\n  );\n}"),
    Q("フラグメント <code>&lt;&gt;...&lt;/&gt;</code> は DOM に何を残す？", "What does a Fragment <code>&lt;&gt;...&lt;/&gt;</code> leave in the DOM?",
      ["何も残さない（中身だけが並ぶ）", "div を 1 つ", "span を 1 つ", "コメントを 1 つ"],
      ["Nothing (only the children)", "One div", "One span", "One comment"],
      "余計な div を増やさずにまとめられる。", "You can group things without an extra div."),
    Q("JSX で正しい属性の書き方は？", "Which attribute is correct in JSX?",
      ["data-id=\"1\"", "class=\"box\"", "onclick={f}", "stroke-width=\"2\""],
      ["data-id=\"1\"", "class=\"box\"", "onclick={f}", "stroke-width=\"2\""],
      "data-* と aria-* はハイフンのまま。他は className、onClick、strokeWidth。", "data-* and aria-* keep hyphens. Others: className, onClick, strokeWidth."),
  ])

L(id=7, part="ui", doc="/learn/javascript-in-jsx-with-curly-braces",
  title={"ja": "波かっこで JSX に JS を埋め込む", "en": "JavaScript in JSX with curly braces"},
  goal={"ja": "{ } の使いどころ", "en": "Where you can use { }"},
  points={"ja": [
    "<code>{ }</code> の中には JS の<b>式</b>なら何でも書ける：変数、計算、関数呼び出し。",
    "使える場所は 2 つ：タグの中のテキスト <code>&lt;h1&gt;{name}&lt;/h1&gt;</code> と、属性の値 <code>src={url}</code>。",
    "<code>style={{ color: 'red' }}</code> の二重波かっこは「JSX の { } の中に、JS のオブジェクト { } を入れた」だけ。",
    "style のプロパティもキャメルケース：<code>backgroundColor</code>。"
  ], "en": [
    "Inside <code>{ }</code> you can write any JS <b>expression</b>: a variable, math, a function call.",
    "Two places: text inside a tag, like <code>&lt;h1&gt;{name}&lt;/h1&gt;</code>, and attribute values, like <code>src={url}</code>.",
    "<code>style={{ color: 'red' }}</code> has double braces because it is a JS object { } inside JSX { }.",
    "Style properties also use camelCase: <code>backgroundColor</code>."
  ]},
  code=r'''const person = {
  name: 'Gregorio Y. Zara',
  theme: { backgroundColor: 'black', color: 'pink' },
};

export default function TodoList() {
  return (
    <div style={person.theme}>
      <h1>{person.name}'s Todos</h1>
      <p>{1 + 2} tasks</p>
    </div>
  );
}''',
  test={"html": "<div style=\"background-color:black;color:pink\"><h1>Gregorio Y. Zara<!-- -->&#x27;s Todos</h1><p>3<!-- --> tasks</p></div>"},
  quiz=[
    Q("<code>&lt;p&gt;{1 + 2} tasks&lt;/p&gt;</code> の表示は？", "What does <code>&lt;p&gt;{1 + 2} tasks&lt;/p&gt;</code> show?",
      ["3 tasks", "1 + 2 tasks", "{1 + 2} tasks", "12 tasks"], ["3 tasks", "1 + 2 tasks", "{1 + 2} tasks", "12 tasks"],
      "{ } の中は JS として計算される。", "JS calculates the code inside { }."),
    Q("<code>style={{ color: 'red' }}</code> の外側の { } は？", "In <code>style={{ color: 'red' }}</code>, what is the outer { }?",
      ["JSX に JS を埋め込むための波かっこ", "オブジェクトの波かっこ", "CSS のブロック", "特別な二重波かっこ構文"],
      ["The JSX braces for JS", "The object braces", "A CSS block", "A special double-brace syntax"],
      "内側の { } が JS のオブジェクト。", "The inner { } is the JS object."),
    Q("<code>&lt;{tag}&gt;Hi&lt;/{tag}&gt;</code> のように、{ } をタグ名に使うと？", "You use { } as a tag name: <code>&lt;{tag}&gt;Hi&lt;/{tag}&gt;</code>. What happens?",
      ["構文エラー（{ } はテキストと属性値でだけ使える）", "tag の値のタグになる", "div になる", "空になる"],
      ["Syntax error ({ } works only in text and attribute values)", "It uses the value of tag as the tag", "It becomes a div", "It shows nothing"],
      "動的なタグにしたいなら、<code>const Tag = 'h1'; &lt;Tag /&gt;</code> のように大文字の変数に入れる。", "For a dynamic tag, put it in a capital variable: <code>const Tag = 'h1'; &lt;Tag /&gt;</code>."),
  ])

L(id=8, part="ui", doc="/learn/passing-props-to-a-component",
  title={"ja": "コンポーネントに props を渡す", "en": "Passing props to a component"},
  goal={"ja": "親から子へデータを渡す", "en": "Send data from parent to child"},
  points={"ja": [
    "props は親から子への引数。子は <code>function Avatar({ person, size })</code> のように<b>分割代入</b>で受け取る。",
    "デフォルト値：<code>{ size = 100 }</code>。値が <code>undefined</code> のときだけ使われる（<code>null</code> や <code>0</code> では使われない）。",
    "タグの中身は <code>children</code> という props で受け取れる。枠やカードの部品に便利。",
    "props は<b>読み取り専用</b>。変えたいときは親に新しい値を渡してもらう（または state を使う）。"
  ], "en": [
    "Props are arguments from a parent to a child. The child gets them with <b>destructuring</b>: <code>function Avatar({ person, size })</code>.",
    "Default values: <code>{ size = 100 }</code>. React uses it only when the value is <code>undefined</code> (not for <code>null</code> or <code>0</code>).",
    "The content between tags comes as the <code>children</code> prop. This is useful for frames and cards.",
    "Props are <b>read-only</b>. To change them, the parent must send new values (or you use state)."
  ]},
  code=r'''function Card({ children }) {
  return <div className="card">{children}</div>;
}

function Avatar({ name, size = 100 }) {
  return <img alt={name} width={size} height={size} src="https://i.imgur.com/1bX5QH6s.jpg" />;
}

export default function Profile() {
  return (
    <Card>
      <Avatar name="Lin Lanying" />
      <Avatar name="Aklilu Lemma" size={40} />
    </Card>
  );
}''',
  test={"html": "<div class=\"card\"><img alt=\"Lin Lanying\" width=\"100\" height=\"100\" src=\"https://i.imgur.com/1bX5QH6s.jpg\"/><img alt=\"Aklilu Lemma\" width=\"40\" height=\"40\" src=\"https://i.imgur.com/1bX5QH6s.jpg\"/></div>"},
  quiz=[
    Q("<code>&lt;Avatar name=\"Lin\" /&gt;</code> のとき size は？", "With <code>&lt;Avatar name=\"Lin\" /&gt;</code>, what is size?",
      ["100（デフォルト値）", "undefined", "0", "エラー"], ["100 (the default)", "undefined", "0", "An error"],
      "渡していない props は undefined なので、デフォルト値が使われる。", "A missing prop is undefined, so React uses the default."),
    Q("<code>&lt;Avatar size={null} /&gt;</code> のとき size は？", "With <code>&lt;Avatar size={null} /&gt;</code>, what is size?",
      ["null（デフォルト値は使われない）", "100", "0", "undefined"], ["null (no default)", "100", "0", "undefined"],
      "デフォルト値は undefined のときだけ。JS の分割代入のルールと同じ。", "Defaults work only for undefined. This is the normal JS destructuring rule."),
    Q("子コンポーネントの中で <code>props.size = 50</code> と書くのは？", "A child component writes <code>props.size = 50</code>. Is this OK?",
      ["NG。props は読み取り専用で、変えるなら親が新しい値を渡す", "OK。親の値も変わる", "OK。子の中だけ変わる", "自動で state になる"],
      ["No. Props are read-only. The parent must send a new value.", "Yes. The parent's value changes too.", "Yes. It changes only in the child.", "It becomes state automatically."],
      "props はその瞬間のスナップショット。時間で変わる値は state で持つ。", "Props are a snapshot of one moment. Use state for values that change."),
  ])

L(id=9, part="ui", doc="/learn/conditional-rendering",
  title={"ja": "条件付きレンダー", "en": "Conditional rendering"},
  goal={"ja": "条件で表示を切り替える", "en": "Show different things with conditions"},
  points={"ja": [
    "<code>if</code> で別の JSX を <code>return</code> できる。何も表示しないなら <code>return null</code>。",
    "JSX の中では三項演算子 <code>cond ? &lt;A /&gt; : &lt;B /&gt;</code> が使える。",
    "「true のときだけ表示」は <code>cond &amp;&amp; &lt;A /&gt;</code>。",
    "注意：<code>count &amp;&amp; ...</code> は count が <code>0</code> だと <b>0 が表示される</b>。<code>count &gt; 0 &amp;&amp; ...</code> と書く。"
  ], "en": [
    "You can use <code>if</code> and <code>return</code> different JSX. Return <code>null</code> to show nothing.",
    "Inside JSX, use the ternary operator: <code>cond ? &lt;A /&gt; : &lt;B /&gt;</code>.",
    "To show something only when true, use <code>cond &amp;&amp; &lt;A /&gt;</code>.",
    "Be careful: <code>count &amp;&amp; ...</code> shows <b>0</b> when count is <code>0</code>. Write <code>count &gt; 0 &amp;&amp; ...</code>."
  ]},
  code=r'''function Item({ name, isPacked }) {
  return (
    <li>
      {name} {isPacked ? '✅' : '❌'}
    </li>
  );
}

export default function PackingList() {
  const count = 0;
  return (
    <section>
      <ul>
        <Item name="Space suit" isPacked={true} />
        <Item name="Photo" isPacked={false} />
      </ul>
      {count && <p>{count} new messages</p>}
    </section>
  );
}''',
  test={"html": "<section><ul><li>Space suit<!-- --> <!-- -->✅</li><li>Photo<!-- --> <!-- -->❌</li></ul>0</section>"},
  quiz=[
    Q("上のコードで、ul の下に表示されるのは？", "In the code above, what shows under the ul?",
      ["0", "何も表示されない", "0 new messages", "false"], ["0", "Nothing", "0 new messages", "false"],
      "<code>0 &amp;&amp; ...</code> は 0 を返し、React は数字の 0 を表示する。<code>count &gt; 0 &amp;&amp;</code> にする。", "<code>0 &amp;&amp; ...</code> gives 0, and React shows the number 0. Use <code>count &gt; 0 &amp;&amp;</code>."),
    Q("コンポーネントで何も表示しないときに返すのは？", "What should a component return to show nothing?",
      ["null", "0", "{}（空のオブジェクト）", "'hidden' という文字列"], ["null", "0", "{} (an empty object)", "the string 'hidden'"],
      "<code>return null</code> が一般的。0 は「0」と表示され、オブジェクトはエラーになる。", "<code>return null</code> is common. 0 shows \"0\", and an object causes an error."),
    Q("<code>{isPacked ? '✅' : '❌'}</code> は if 文と比べて？", "How is <code>{isPacked ? '✅' : '❌'}</code> different from an if statement?",
      ["式なので JSX の { } の中に直接書ける", "if 文の方が JSX の中で使いやすい", "三項演算子は React では使えない", "速度が大きく違う"],
      ["It is an expression, so it can go inside JSX { }.", "if is easier inside JSX.", "React does not allow it.", "It is much faster."],
      "{ } の中には式しか書けない。if は文なので書けない。", "Only expressions can go inside { }. if is a statement."),
  ])

L(id=10, part="ui", doc="/learn/rendering-lists",
  title={"ja": "リストのレンダー", "en": "Rendering lists"},
  goal={"ja": "map と filter と key", "en": "map, filter and key"},
  points={"ja": [
    "配列を <code>map</code> で JSX の配列に変えて表示する。絞り込みは <code>filter</code>。",
    "リストの各要素には <code>key</code> が必要。兄弟の中で<b>一意</b>で、<b>変わらない</b>値（DB の id など）を使う。",
    "配列の index を key にすると、並び替えや削除のときに state が別の要素にずれることがある。",
    "key は props として子に渡らない。子で必要なら別の名前で渡す。"
  ], "en": [
    "Use <code>map</code> to turn an array into an array of JSX. Use <code>filter</code> to choose items.",
    "Each item needs a <code>key</code>. It must be <b>unique</b> among siblings and must <b>not change</b> (like a database id).",
    "If you use the array index as the key, state can move to the wrong item when you sort or delete.",
    "The key is not passed as a prop. If the child needs it, pass it with another name."
  ]},
  code=r'''const people = [
  { id: 0, name: 'Creola', job: 'mathematician' },
  { id: 1, name: 'Mario', job: 'chemist' },
  { id: 2, name: 'Percy', job: 'chemist' },
];

export default function List() {
  const chemists = people.filter(p => p.job === 'chemist');
  return (
    <ul>
      {chemists.map(p => <li key={p.id}>{p.name}</li>)}
    </ul>
  );
}''',
  test={"html": "<ul><li>Mario</li><li>Percy</li></ul>"},
  quiz=[
    Q("上のコードの表示は？", "What does the code above show?",
      ["Mario と Percy", "Creola だけ", "3 人全員", "何も表示されない"], ["Mario and Percy", "Only Creola", "All three", "Nothing"],
      "job が chemist の人だけ残る。", "Only people with the job \"chemist\" stay."),
    Q("key に一番向いているのは？", "Which value is best for a key?",
      ["データベースの id", "配列の index", "Math.random()", "表示する名前（重複あり）"],
      ["The database id", "The array index", "Math.random()", "The name (some are the same)"],
      "毎回変わる Math.random() は最悪。毎レンダーで全部作り直しになる。", "Math.random() is the worst. Everything is made again on every render."),
    Q("<code>&lt;Item key={p.id} /&gt;</code> の子で <code>props.key</code> を読むと？", "In the child of <code>&lt;Item key={p.id} /&gt;</code>, you read <code>props.key</code>. What do you get?",
      ["undefined（key は props に入らない）", "p.id", "index", "エラー"], ["undefined (key is not a prop)", "p.id", "the index", "an error"],
      "key は React が使うための特別な属性。必要なら <code>id={p.id}</code> も渡す。", "key is special for React. If needed, also pass <code>id={p.id}</code>."),
  ])

L(id=11, part="ui", doc="/learn/keeping-components-pure",
  title={"ja": "コンポーネントを純粋に保つ", "en": "Keeping components pure"},
  goal={"ja": "同じ入力なら同じ出力", "en": "Same inputs, same output"},
  points={"ja": [
    "<b>純粋</b>なコンポーネントは、同じ props・state なら必ず同じ JSX を返し、レンダー中に外の変数を書き換えない。",
    "レンダー中に外の変数を変更すると、表示の回数や順番で結果が変わってしまう。",
    "開発中の <b>StrictMode</b> はコンポーネントを 2 回呼んで、純粋でないところを見つけやすくする。",
    "副作用（データ取得や DOM 操作）は、イベントハンドラか、最後の手段として Effect の中で行う。"
  ], "en": [
    "A <b>pure</b> component always returns the same JSX for the same props and state. It does not change outside variables during render.",
    "If you change an outside variable during render, the result depends on how many times and in what order React renders.",
    "In development, <b>StrictMode</b> calls components two times. This helps you find code that is not pure.",
    "Do side effects (fetching data, changing the DOM) in event handlers, or in an Effect as a last option."
  ]},
  code=r'''let guest = 0;

function Cup() {
  guest = guest + 1; // NG: レンダー中に外の変数を変える
  return <h2>Tea cup for guest #{guest}</h2>;
}

function GoodCup({ guest }) {
  return <h2>Tea cup for guest #{guest}</h2>;
}

export default function TeaSet() {
  return (
    <>
      <GoodCup guest={1} />
      <GoodCup guest={2} />
    </>
  );
}''',
  quiz=[
    Q("StrictMode（開発中）で <code>&lt;Cup /&gt;</code> を 3 つ並べると？", "In StrictMode (development), you show three <code>&lt;Cup /&gt;</code>. What happens?",
      ["2 回ずつ呼ばれて、#2、#4、#6 のようにずれる", "#1、#2、#3 と表示される", "エラーになる", "全部 #1"],
      ["Each is called two times, so you see #2, #4, #6.", "You see #1, #2, #3.", "You get an error.", "All say #1."],
      "外の変数を書き換えると、呼ばれた回数で結果が変わる。props で渡せば正しくなる。", "When you change an outside variable, the result depends on the number of calls. Use props instead."),
    Q("レンダー中にしてよいのは？", "What is OK during render?",
      ["レンダーの中で作った配列を push で組み立てる", "外のグローバル配列に push する", "document.title を書き換える", "fetch を呼ぶ"],
      ["Build a new array with push, if you made it during this render.", "Push to a global array.", "Change document.title.", "Call fetch."],
      "レンダー中に作った値（ローカル変数）を変えるのは問題ない。外のものを変えなければよい。", "Changing local values you made in this render is fine. Just do not change things outside."),
    Q("データの送信のような副作用を書く場所として最初に考えるのは？", "Where should you put a side effect, like sending data, first?",
      ["イベントハンドラ（onClick など）", "コンポーネント本体の最初", "return の JSX の中", "どこでもよい"],
      ["An event handler (like onClick)", "The top of the component body", "Inside the JSX", "Anywhere"],
      "イベントハンドラはレンダー中には実行されないので、純粋である必要がない。", "Event handlers do not run during render, so they do not need to be pure."),
  ])

L(id=12, part="ui", doc="/learn/understanding-your-ui-as-a-tree",
  title={"ja": "UI をツリーとして理解する", "en": "Your UI as a tree"},
  goal={"ja": "レンダーツリーとモジュール依存ツリー", "en": "Render trees and module dependency trees"},
  points={"ja": [
    "React はコンポーネントの親子関係を<b>レンダーツリー</b>として扱う。一番上がルートコンポーネント。",
    "条件付きレンダーがあると、レンダーごとにツリーの形が変わる。",
    "ツリーの上の方のコンポーネントは下全体に影響する。重い処理が上にあると全体が遅くなる。",
    "import の関係は<b>モジュール依存ツリー</b>。バンドラはこれを見て、配る JS をまとめる。"
  ], "en": [
    "React sees parent and child components as a <b>render tree</b>. The top is the root component.",
    "With conditional rendering, the shape of the tree can change on each render.",
    "Components near the top affect everything below them. Slow work at the top makes everything slow.",
    "Imports make a <b>module dependency tree</b>. Bundlers use it to decide which JS to ship."
  ]},
  code=r'''function Fact({ text }) {
  return <li>{text}</li>;
}

function FancyText({ title, text }) {
  return title ? <h1>{text}</h1> : <h3>{text}</h3>;
}

export default function App() {
  return (
    <>
      <FancyText title text="Get inspired app" />
      <ul>
        <Fact text="React was released in 2013" />
      </ul>
    </>
  );
}''',
  test={"html": "<h1>Get inspired app</h1><ul><li>React was released in 2013</li></ul>"},
  quiz=[
    Q("レンダーツリーに含まれるのは？", "What is in the render tree?",
      ["コンポーネントだけ（div などの HTML タグは含めない）", "HTML タグだけ", "import 文", "CSS"],
      ["Only components (not HTML tags like div)", "Only HTML tags", "import lines", "CSS"],
      "レンダーツリーはコンポーネント同士の関係を表す。", "The render tree shows how components relate."),
    Q("<code>&lt;FancyText title text=\"...\" /&gt;</code> の title の値は？", "In <code>&lt;FancyText title text=\"...\" /&gt;</code>, what is title?",
      ["true", "\"title\"", "undefined", "\"\""], ["true", "\"title\"", "undefined", "\"\""],
      "値を書かない属性は true になる。", "An attribute with no value is true."),
    Q("モジュール依存ツリーを主に使うのは？", "What mainly uses the module dependency tree?",
      ["バンドラ（配る JS を決める）", "ブラウザの CSS エンジン", "React の state", "データベース"],
      ["Bundlers (to decide which JS to ship)", "The browser's CSS engine", "React state", "The database"],
      "使わないモジュールを外したり、分割して読み込んだりできる。", "They can remove unused modules or split the code."),
  ])

# ───────────────────────── インタラクティビティ ─────────────────────────
L(id=13, part="interact", doc="/learn/responding-to-events",
  title={"ja": "イベントへの応答", "en": "Responding to events"},
  goal={"ja": "イベントハンドラを渡す", "en": "Pass event handlers"},
  points={"ja": [
    "<code>onClick={handleClick}</code> のように関数を<b>渡す</b>。<code>onClick={handleClick()}</code> は<b>呼んでしまう</b>ので NG。",
    "名前は慣習で <code>handle</code> + イベント名（handleClick）、props で渡すときは <code>on</code> + 名前（onPlay）。",
    "イベントは子から親へ<b>伝播</b>する。止めるには <code>e.stopPropagation()</code>。",
    "フォーム送信でページが再読み込みされるのを止めるには <code>e.preventDefault()</code>。"
  ], "en": [
    "<b>Pass</b> a function: <code>onClick={handleClick}</code>. <code>onClick={handleClick()}</code> <b>calls</b> it during render. Do not do that.",
    "By convention, name handlers <code>handle</code> + event (handleClick). Name props <code>on</code> + name (onPlay).",
    "Events <b>propagate</b> (go up) from child to parent. Use <code>e.stopPropagation()</code> to stop it.",
    "To stop a form from reloading the page, call <code>e.preventDefault()</code>."
  ]},
  code=r'''export default function Toolbar() {
  return (
    <div onClick={() => console.log('toolbar')}>
      <button onClick={e => {
        e.stopPropagation();
        console.log('play');
      }}>
        Play
      </button>
      <button onClick={() => console.log('upload')}>Upload</button>
    </div>
  );
}''',
  test={"clicks": [["button:nth-of-type(1)", ["play"]], ["button:nth-of-type(2)", ["upload", "toolbar"]]]},
  quiz=[
    Q("Upload ボタンを押したときのコンソール出力は？", "You click Upload. What does the console show?",
      ["upload → toolbar", "upload だけ", "toolbar → upload", "toolbar だけ"],
      ["upload, then toolbar", "only upload", "toolbar, then upload", "only toolbar"],
      "stopPropagation していないので、親の div の onClick にも届く。", "There is no stopPropagation, so the event also reaches the parent div."),
    Q("Play ボタンを押したときのコンソール出力は？", "You click Play. What does the console show?",
      ["play だけ", "play → toolbar", "toolbar → play", "何も出ない"],
      ["only play", "play, then toolbar", "toolbar, then play", "nothing"],
      "stopPropagation で親への伝播が止まる。", "stopPropagation stops the event from going up."),
    Q("<code>&lt;button onClick={alert('hi')}&gt;</code> は？", "What does <code>&lt;button onClick={alert('hi')}&gt;</code> do?",
      ["レンダーのたびに alert が出て、クリックでは何も起きない", "クリックしたときに alert が出る", "コンパイルエラー", "1 回だけ alert"],
      ["alert runs on every render. Clicking does nothing.", "alert runs when you click.", "It does not compile.", "alert runs one time only."],
      "<code>onClick={() =&gt; alert('hi')}</code> と関数で包む。", "Wrap it in a function: <code>onClick={() =&gt; alert('hi')}</code>."),
  ])

L(id=14, part="interact", doc="/learn/state-a-components-memory",
  title={"ja": "state：コンポーネントのメモリ", "en": "State: a component's memory"},
  goal={"ja": "useState の基本とフックのルール", "en": "useState and the rules of Hooks"},
  points={"ja": [
    "普通のローカル変数はレンダーをまたいで残らず、変えても再レンダーされない。",
    "<code>const [index, setIndex] = useState(0)</code>：値を覚えておき、set 関数で更新すると再レンダーされる。",
    "<code>use</code> で始まる関数は<b>フック</b>。コンポーネントの<b>トップレベル</b>でだけ呼べる（if や for の中は不可）。",
    "state はコンポーネントの<b>インスタンスごと</b>に独立していて、外からは見えない（プライベート）。"
  ], "en": [
    "A normal local variable does not stay between renders. Changing it does not cause a new render.",
    "<code>const [index, setIndex] = useState(0)</code> keeps a value. Calling the set function causes a new render.",
    "Functions that start with <code>use</code> are <b>Hooks</b>. Call them only at the <b>top level</b> of a component (not in if or for).",
    "State belongs to <b>each copy</b> of a component. It is private. Others cannot see it."
  ]},
  code=r'''import { useState } from 'react';

const sculptures = ['Homenaje', 'Floralis', 'Eternal Presence'];

export default function Gallery() {
  const [index, setIndex] = useState(0);
  let wrong = 0;

  function handleNext() {
    setIndex(index + 1);
    wrong = wrong + 1; // 次のレンダーでは 0 に戻る
  }

  return (
    <>
      <button onClick={handleNext}>Next</button>
      <h2>{sculptures[index]} ({index + 1} of {sculptures.length})</h2>
    </>
  );
}''',
  test={"html": "<button>Next</button><h2>Homenaje<!-- --> (<!-- -->1<!-- --> of <!-- -->3<!-- -->)</h2>", "clickText": [["button", "Floralis (2 of 3)"]]},
  quiz=[
    Q("Next を 1 回押した後の見出しは？", "You click Next one time. What is the heading?",
      ["Floralis (2 of 3)", "Homenaje (1 of 3)", "Eternal Presence (3 of 3)", "変わらない"],
      ["Floralis (2 of 3)", "Homenaje (1 of 3)", "Eternal Presence (3 of 3)", "It does not change"],
      "setIndex で index が 1 になり、再レンダーされる。", "setIndex makes index 1 and React renders again."),
    Q("このコードの問題は？", "What is wrong with this code?",
      ["if の中で useState を呼んでいる（フックはトップレベルでだけ）", "useState の初期値が false", "問題ない", "set 関数の名前が違う"],
      ["It calls useState inside if. Hooks must be at the top level.", "The first value is false.", "Nothing is wrong.", "The set function has the wrong name."],
      "React は呼ばれた順番で state を区別しているので、順番が変わるとずれる。", "React tells state apart by call order. If the order changes, state gets mixed up.",
      code="function Form({ show }) {\n  if (show) {\n    const [open, setOpen] = useState(false);\n  }\n  // ...\n}"),
    Q("同じ <code>&lt;Gallery /&gt;</code> を 2 つ並べると、index は？", "You show two <code>&lt;Gallery /&gt;</code>. What about index?",
      ["それぞれ別々に持つ", "2 つで共有される", "2 つ目はエラー", "片方しか動かない"],
      ["Each has its own", "They share one", "The second has an error", "Only one works"],
      "共有したいなら、親に state を持ち上げる。", "To share it, lift the state up to the parent."),
  ])

L(id=15, part="interact", doc="/learn/render-and-commit",
  title={"ja": "レンダーとコミット", "en": "Render and commit"},
  goal={"ja": "画面が更新される 3 ステップ", "en": "Three steps to update the screen"},
  points={"ja": [
    "① <b>トリガー</b>：初回表示か、state の更新。② <b>レンダー</b>：React がコンポーネントを呼んで、何を表示するか計算する。③ <b>コミット</b>：DOM に反映する。",
    "レンダーはただの「関数呼び出し」。DOM はまだ変わらない。",
    "コミットでは、前回と<b>違う部分だけ</b> DOM を変更する。",
    "だから再レンダーされても、input に打った文字などは消えない（その DOM が変わらなければ）。"
  ], "en": [
    "(1) <b>Trigger</b>: the first render, or a state update. (2) <b>Render</b>: React calls your components to find what to show. (3) <b>Commit</b>: React changes the DOM.",
    "Render is just calling functions. The DOM does not change yet.",
    "In the commit step, React changes <b>only the parts that are different</b>.",
    "So text you typed in an input stays after a new render (if that DOM node does not change)."
  ]},
  code=r'''import { useState, useEffect } from 'react';

export default function Clock() {
  const [time, setTime] = useState(new Date());
  useEffect(() => {
    const id = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(id);
  }, []);
  return (
    <div>
      <h1>{time.toLocaleTimeString()}</h1>
      <input placeholder="Type here" />
    </div>
  );
}''',
  quiz=[
    Q("毎秒再レンダーされるとき、input に打った文字は？", "The clock renders every second. What happens to the text in the input?",
      ["消えない（input の DOM は変わらないので触られない）", "毎秒消える", "h1 に移動する", "1 秒ごとに 1 文字消える"],
      ["It stays (the input DOM does not change, so React does not touch it)", "It is deleted every second", "It moves to the h1", "One letter is deleted each second"],
      "React は変わった h1 のテキストだけを更新する。", "React updates only the h1 text."),
    Q("「レンダー」で起きることは？", "What happens in the render step?",
      ["React がコンポーネント関数を呼んで、表示内容を計算する", "DOM が書き換わる", "ブラウザが画面を描く", "サーバーにリクエストを送る"],
      ["React calls your component functions to find what to show.", "The DOM changes.", "The browser paints the screen.", "It sends a request to the server."],
      "DOM の変更はその後の「コミット」。", "DOM changes happen later, in commit."),
    Q("再レンダーのきっかけ（トリガー）になるのは？", "What can trigger a new render?",
      ["state の更新（set 関数の呼び出し）", "普通のローカル変数への代入", "console.log", "CSS の変更"],
      ["A state update (calling a set function)", "Setting a normal local variable", "console.log", "A CSS change"],
      "親が再レンダーされると、子も再レンダーされる。", "When a parent renders again, its children render too."),
  ])

L(id=16, part="interact", doc="/learn/state-as-a-snapshot",
  title={"ja": "state はスナップショット", "en": "State as a snapshot"},
  goal={"ja": "set しても、今のレンダーの値は変わらない", "en": "Setting state does not change the value in this render"},
  points={"ja": [
    "state の値は、そのレンダーの<b>スナップショット</b>（写真）。set しても、今実行中のコードの値は変わらない。",
    "<code>setNumber(number + 1)</code> を 3 回呼んでも、3 回とも「今の number + 1」を予約するだけ。",
    "イベントハンドラ内の <code>setTimeout</code> も、そのとき撮ったスナップショットの値を見る。",
    "新しい値は<b>次のレンダー</b>で使われる。"
  ], "en": [
    "A state value is a <b>snapshot</b> (a photo) of one render. Setting it does not change the value in the code that is running now.",
    "If you call <code>setNumber(number + 1)</code> three times, each call asks for \"this number + 1\".",
    "A <code>setTimeout</code> in an event handler also sees the value from that snapshot.",
    "The new value is used in the <b>next render</b>."
  ]},
  code=r'''import { useState } from 'react';

export default function Counter() {
  const [number, setNumber] = useState(0);
  return (
    <>
      <h1>{number}</h1>
      <button onClick={() => {
        setNumber(number + 1);
        setNumber(number + 1);
        setNumber(number + 1);
      }}>+3</button>
    </>
  );
}''',
  test={"clickText": [["button", "1"]]},
  quiz=[
    Q("+3 ボタンを 1 回押すと、表示は？", "You click +3 one time. What number shows?",
      ["1", "3", "0", "6"], ["1", "3", "0", "6"],
      "3 回とも「0 + 1」を set している。", "All three calls set \"0 + 1\"."),
    Q("このハンドラで alert に出る値は？（クリック前は 0）", "What does alert show? (number is 0 before the click)",
      ["0", "5", "undefined", "クリック回数による"], ["0", "5", "undefined", "It depends on clicks"],
      "このレンダーの number は 0 のまま。set は次のレンダー用。", "number in this render is still 0. set is for the next render.",
      code="onClick={() => {\n  setNumber(number + 5);\n  alert(number);\n}}"),
    Q("3 秒後の alert に出る値は？（クリック前は 0、その 3 秒の間に何度押しても）", "What does the alert show after 3 seconds? (number was 0 at the click)",
      ["0", "その時点の最新の値", "5", "エラー"], ["0", "the newest value at that time", "5", "an error"],
      "setTimeout の中も、クリックしたレンダーのスナップショットを見る。", "The setTimeout also sees the snapshot from the render when you clicked.",
      code="onClick={() => {\n  setNumber(number + 5);\n  setTimeout(() => alert(number), 3000);\n}}"),
  ])

L(id=17, part="interact", doc="/learn/queueing-a-series-of-state-updates",
  title={"ja": "state 更新をキューに入れる", "en": "Queueing a series of state updates"},
  goal={"ja": "バッチ処理と更新関数", "en": "Batching and updater functions"},
  points={"ja": [
    "React はイベントハンドラの中の set を<b>まとめて（バッチ）</b>処理し、終わってから 1 回だけ再レンダーする。",
    "前の値をもとに続けて更新したいときは<b>更新関数</b>：<code>setNumber(n =&gt; n + 1)</code>。",
    "更新関数は順番にキューに入り、前の結果を受け取って次を計算する。",
    "更新関数の引数名は state の頭文字などにする慣習がある（n、prev など）。"
  ], "en": [
    "React <b>batches</b> set calls in an event handler. It renders only once, after the handler ends.",
    "To update based on the previous value many times, use an <b>updater function</b>: <code>setNumber(n =&gt; n + 1)</code>.",
    "Updater functions go into a queue. Each one gets the result of the last one.",
    "People often name the argument with the first letter of the state (n) or prev."
  ]},
  code=r'''import { useState } from 'react';

export default function Counter() {
  const [number, setNumber] = useState(0);
  return (
    <>
      <h1>{number}</h1>
      <button onClick={() => {
        setNumber(n => n + 1);
        setNumber(n => n + 1);
        setNumber(n => n + 1);
      }}>+3</button>
    </>
  );
}''',
  test={"clickText": [["button", "3"]]},
  quiz=[
    Q("+3 ボタンを 1 回押すと？", "You click +3 one time. What number shows?",
      ["3", "1", "0", "6"], ["3", "1", "0", "6"],
      "更新関数が 0→1→2→3 と順に計算する。", "The updaters go 0→1→2→3."),
    Q("このハンドラの後、number は？（最初は 0）", "After this handler, what is number? (It starts at 0.)",
      ["6", "1", "5", "7"], ["6", "1", "5", "7"],
      "「5 に置き換え」→「n + 1」で 6。", "\"Replace with 5\", then \"n + 1\", so 6.",
      code="setNumber(number + 5);\nsetNumber(n => n + 1);"),
    Q("このハンドラの後、number は？（最初は 0）", "After this handler, what is number? (It starts at 0.)",
      ["42", "6", "47", "1"], ["42", "6", "47", "1"],
      "キューは順に処理され、最後の「42 に置き換え」が残る。", "React runs the queue in order. The last one, \"replace with 42\", wins.",
      code="setNumber(number + 5);\nsetNumber(n => n + 1);\nsetNumber(42);"),
  ])

L(id=18, part="interact", doc="/learn/updating-objects-in-state",
  title={"ja": "state 内のオブジェクトの更新", "en": "Updating objects in state"},
  goal={"ja": "書き換えずに、コピーして置き換える", "en": "Do not change objects. Copy and replace them."},
  points={"ja": [
    "state のオブジェクトを直接書き換えても（<code>person.name = 'x'</code>）、React は気づかず再レンダーされない。",
    "スプレッド構文で<b>コピーして</b>から変える：<code>setPerson({ ...person, name: 'x' })</code>。",
    "ネストしたオブジェクトは、変える階層ごとにコピーが必要：<code>{ ...person, artwork: { ...person.artwork, city: 'Tokyo' } }</code>。",
    "ネストが深くてつらいときは <b>Immer</b>（use-immer）で「書き換えるように」書ける。"
  ], "en": [
    "If you change a state object directly (<code>person.name = 'x'</code>), React does not see it and does not render again.",
    "<b>Copy</b> it with spread syntax, then change it: <code>setPerson({ ...person, name: 'x' })</code>.",
    "For nested objects, copy each level you change: <code>{ ...person, artwork: { ...person.artwork, city: 'Tokyo' } }</code>.",
    "If nesting is deep, <b>Immer</b> (use-immer) lets you write code that looks like changing it."
  ]},
  code=r'''import { useState } from 'react';

export default function Form() {
  const [person, setPerson] = useState({
    name: 'Niki',
    artwork: { title: 'Blue Nana', city: 'Hamburg' },
  });

  function moveToTokyo() {
    setPerson({
      ...person,
      artwork: { ...person.artwork, city: 'Tokyo' },
    });
  }

  return (
    <>
      <p>{person.artwork.title} is in {person.artwork.city}</p>
      <button onClick={moveToTokyo}>Move</button>
    </>
  );
}''',
  test={"clickText": [["button", "Blue Nana is in Tokyo"]]},
  quiz=[
    Q("このハンドラでボタンを押すと？", "You click a button with this handler. What happens?",
      ["画面は変わらない（同じオブジェクトなので React が気づかない）", "Tokyo に変わる", "エラーになる", "2 回押すと変わる"],
      ["The screen does not change (same object, so React does not notice).", "It changes to Tokyo.", "You get an error.", "It changes after two clicks."],
      "set に同じオブジェクトを渡すと、React は再レンダーを省く。", "If you pass the same object to set, React skips the render.",
      code="function moveToTokyo() {\n  person.artwork.city = 'Tokyo';\n  setPerson(person);\n}"),
    Q("<code>{ ...person, name: 'x' }</code> がコピーするのは？", "What does <code>{ ...person, name: 'x' }</code> copy?",
      ["1 階層目だけ（artwork は元と同じオブジェクトを指す）", "すべての階層", "name だけ", "何もコピーしない"],
      ["Only the first level (artwork is still the same object)", "All levels", "Only name", "Nothing"],
      "スプレッドは浅いコピー。だから深い所を変えるときは、そこまでコピーする。", "Spread is a shallow copy. Copy each level down to the part you change."),
    Q("深くネストした state を楽に更新できるライブラリは？", "Which library helps with deeply nested state?",
      ["Immer", "Lodash", "Axios", "Redux Toolkit 以外は存在しない"], ["Immer", "Lodash", "Axios", "Only Redux Toolkit"],
      "Immer は下書き（draft）を書き換えると、新しいオブジェクトを作ってくれる。", "With Immer you change a draft, and it makes a new object for you."),
  ])

L(id=19, part="interact", doc="/learn/updating-arrays-in-state",
  title={"ja": "state 内の配列の更新", "en": "Updating arrays in state"},
  goal={"ja": "新しい配列を返すメソッドを使う", "en": "Use methods that return a new array"},
  points={"ja": [
    "避ける（元を変える）：<code>push</code>、<code>pop</code>、<code>splice</code>、<code>sort</code>、<code>reverse</code>、<code>arr[i] = x</code>。",
    "使う（新しい配列を返す）：追加 <code>[...arr, x]</code>、削除 <code>filter</code>、変換 <code>map</code>、一部 <code>slice</code>。",
    "並び替えはコピーしてから：<code>[...arr].sort()</code> または <code>toSorted()</code>。",
    "配列の中のオブジェクトを変えるときも、<code>map</code> で新しいオブジェクトを作る。"
  ], "en": [
    "Avoid (they change the array): <code>push</code>, <code>pop</code>, <code>splice</code>, <code>sort</code>, <code>reverse</code>, <code>arr[i] = x</code>.",
    "Use (they return a new array): add <code>[...arr, x]</code>, remove <code>filter</code>, change <code>map</code>, part <code>slice</code>.",
    "To sort, copy first: <code>[...arr].sort()</code> or <code>toSorted()</code>.",
    "To change an object inside an array, also make a new object with <code>map</code>."
  ]},
  code=r'''import { useState } from 'react';

export default function List() {
  const [items, setItems] = useState([
    { id: 0, title: 'Big Bellies', seen: false },
    { id: 1, title: 'Lunar Landscape', seen: false },
  ]);

  function toggle(id) {
    setItems(items.map(it =>
      it.id === id ? { ...it, seen: !it.seen } : it
    ));
  }

  function remove(id) {
    setItems(items.filter(it => it.id !== id));
  }

  return (
    <ul>
      {items.map(it => (
        <li key={it.id}>
          {it.title} {it.seen ? '✔' : ''}
          <button onClick={() => toggle(it.id)}>Seen</button>
          <button onClick={() => remove(it.id)}>Delete</button>
        </li>
      ))}
    </ul>
  );
}''',
  quiz=[
    Q("state の配列に要素を追加する正しい書き方は？", "How do you add an item to a state array?",
      ["setItems([...items, newItem])", "items.push(newItem); setItems(items)", "setItems(items.push(newItem))", "items[items.length] = newItem"],
      ["setItems([...items, newItem])", "items.push(newItem); setItems(items)", "setItems(items.push(newItem))", "items[items.length] = newItem"],
      "push は元の配列を変え、しかも戻り値は新しい長さ（数値）。", "push changes the array, and it returns the new length (a number)."),
    Q("id が 1 の要素を削除するには？", "How do you remove the item with id 1?",
      ["setItems(items.filter(it => it.id !== 1))", "items.splice(1, 1)", "delete items[1]", "setItems(items.pop())"],
      ["setItems(items.filter(it => it.id !== 1))", "items.splice(1, 1)", "delete items[1]", "setItems(items.pop())"],
      "filter は条件に合うものだけの新しい配列を返す。", "filter returns a new array with only the matching items."),
    Q("このコードの問題は？", "What is wrong with this code?",
      ["sort が元の state の配列を書き換えてしまう", "問題ない", "sort は文字列にしか使えない", "setList が 2 回必要"],
      ["sort changes the original state array.", "Nothing.", "sort works only on strings.", "You need setList two times."],
      "<code>setList([...list].sort())</code> か <code>setList(list.toSorted())</code> にする。", "Use <code>setList([...list].sort())</code> or <code>setList(list.toSorted())</code>.",
      code="function handleSort() {\n  setList(list.sort());\n}"),
  ])

# ───────────────────────── stateの管理 ─────────────────────────
L(id=20, part="state", doc="/learn/reacting-to-input-with-state",
  title={"ja": "state を使って入力に反応する", "en": "Reacting to input with state"},
  goal={"ja": "宣言的に UI を考える", "en": "Think about UI in a declarative way"},
  points={"ja": [
    "<b>命令的</b>：「ボタンを無効にして、スピナーを出して…」と DOM を 1 つずつ操作する。<b>宣言的</b>：「今は送信中」という状態を決めると、見た目は自動で決まる。",
    "手順：① 画面の状態を全部書き出す（empty、typing、submitting、success、error）② 何がきっかけで変わるか ③ useState で表す ④ 不要な state を消す ⑤ ハンドラをつなぐ。",
    "<code>isTyping</code>、<code>isSubmitting</code>、<code>isSuccess</code> のような bool をいくつも持つと、ありえない組み合わせが生まれる。",
    "1 つの <code>status</code>（'typing' | 'submitting' | 'success'）にまとめると安全。"
  ], "en": [
    "<b>Imperative</b>: you change the DOM step by step (\"disable the button, show the spinner...\"). <b>Declarative</b>: you choose the state (\"submitting\"), and the UI follows.",
    "Steps: (1) List all visual states (empty, typing, submitting, success, error). (2) Find what changes them. (3) Use useState. (4) Remove extra state. (5) Connect the handlers.",
    "Many booleans like <code>isTyping</code>, <code>isSubmitting</code>, <code>isSuccess</code> can make impossible combinations.",
    "One <code>status</code> ('typing' | 'submitting' | 'success') is safer."
  ]},
  code=r'''import { useState } from 'react';

export default function Form() {
  const [answer, setAnswer] = useState('');
  const [status, setStatus] = useState('typing');

  if (status === 'success') return <h1>That's right!</h1>;

  function handleSubmit(e) {
    e.preventDefault();
    setStatus('submitting');
    setTimeout(() => setStatus(answer === 'Lima' ? 'success' : 'typing'), 500);
  }

  return (
    <form onSubmit={handleSubmit}>
      <textarea value={answer} onChange={e => setAnswer(e.target.value)}
        disabled={status === 'submitting'} />
      <button disabled={answer.length === 0 || status === 'submitting'}>Submit</button>
    </form>
  );
}''',
  quiz=[
    Q("<code>isSending</code> と <code>isSent</code> を別々の bool で持つ問題は？", "What is the problem with two booleans, <code>isSending</code> and <code>isSent</code>?",
      ["両方 true という、ありえない状態が作れてしまう", "bool は state にできない", "再レンダーされない", "問題ない"],
      ["You can make an impossible state: both are true.", "Booleans cannot be state.", "React does not render again.", "No problem."],
      "status: 'typing' | 'sending' | 'sent' の 1 つにすれば、ありえない組み合わせがなくなる。", "With one status, impossible combinations go away."),
    Q("上のコードで、answer が空のときの Submit ボタンは？", "In the code above, what is the Submit button when answer is empty?",
      ["押せない（disabled）", "押せる", "表示されない", "エラーになる"], ["Disabled", "Enabled", "Hidden", "Error"],
      "disabled は状態から計算されている。DOM を直接いじらない。", "disabled is calculated from state. We do not touch the DOM."),
    Q("「宣言的」な UI の考え方は？", "What is a declarative UI?",
      ["状態ごとの見た目を書いておき、状態を変えるだけで画面が変わる", "DOM の要素を 1 つずつ取得して変更する", "HTML だけで書く", "jQuery を使う"],
      ["You describe the UI for each state. You only change the state.", "You get each DOM element and change it.", "You write only HTML.", "You use jQuery."],
      "React は「何を表示したいか」だけ書けば、DOM の操作を代わりにやる。", "You write what to show. React does the DOM work."),
  ])

L(id=21, part="state", doc="/learn/choosing-the-state-structure",
  title={"ja": "state の構造を選ぶ", "en": "Choosing the state structure"},
  goal={"ja": "よい state の 5 原則", "en": "Five rules for good state"},
  points={"ja": [
    "① 一緒に変わる値は<b>まとめる</b>（x と y → position）。② <b>矛盾</b>する組み合わせを避ける。",
    "③ <b>冗長</b>な state を避ける：<code>fullName</code> は firstName と lastName から計算する。",
    "④ <b>重複</b>を避ける：選択中のアイテムはオブジェクトではなく <code>selectedId</code> で持つ。",
    "⑤ 深い<b>ネスト</b>を避け、id で引けるフラットな形にする。props を state にコピーしない（親の更新が反映されなくなる）。"
  ], "en": [
    "(1) <b>Group</b> values that change together (x and y → position). (2) Avoid <b>contradictions</b>.",
    "(3) Avoid <b>redundant</b> state: calculate <code>fullName</code> from firstName and lastName.",
    "(4) Avoid <b>duplication</b>: keep the selected item as <code>selectedId</code>, not a copy of the object.",
    "(5) Avoid deep <b>nesting</b>. Use a flat shape you can look up by id. Do not copy props into state (parent updates will not show)."
  ]},
  code=r'''import { useState } from 'react';

const initialItems = [
  { id: 0, title: 'pretzels' },
  { id: 1, title: 'crispy seaweed' },
];

export default function Menu() {
  const [items, setItems] = useState(initialItems);
  const [selectedId, setSelectedId] = useState(0);
  const selected = items.find(it => it.id === selectedId);

  function rename(id, title) {
    setItems(items.map(it => (it.id === id ? { ...it, title } : it)));
  }

  return (
    <>
      <p>You picked {selected.title}</p>
      {items.map(it => (
        <button key={it.id} onClick={() => setSelectedId(it.id)}>{it.title}</button>
      ))}
      <button onClick={() => rename(0, 'salty pretzels')}>Rename</button>
    </>
  );
}''',
  quiz=[
    Q("<code>const [selected, setSelected] = useState(items[0])</code>（オブジェクトごと）の問題は？", "What is the problem with <code>useState(items[0])</code> (the whole object)?",
      ["items 側で名前を変えても、selected は古いコピーのまま", "オブジェクトは state にできない", "問題ない", "再レンダーが増えすぎる"],
      ["If you rename it in items, selected keeps the old copy.", "Objects cannot be state.", "No problem.", "Too many renders."],
      "selectedId だけ持ち、毎回 items から探せば、ずれない。", "Keep only selectedId and find the item each time. Then it never gets out of sync."),
    Q("<code>fullName</code> を state にしない理由は？", "Why should <code>fullName</code> not be state?",
      ["firstName と lastName からレンダー中に計算できるから", "文字列は state にできないから", "長すぎるから", "props だから"],
      ["You can calculate it from firstName and lastName during render.", "Strings cannot be state.", "It is too long.", "It is a prop."],
      "冗長な state は更新し忘れの原因になる。", "Redundant state causes bugs when you forget to update it."),
    Q("<code>function Msg({ color }) { const [c] = useState(color); ... }</code> の問題は？", "What is wrong with <code>function Msg({ color }) { const [c] = useState(color); ... }</code>?",
      ["親が color を変えても c は最初の値のまま", "問題ない", "コンパイルエラー", "無限ループ"],
      ["If the parent changes color, c keeps the first value.", "Nothing.", "It does not compile.", "Infinite loop."],
      "初期値は最初のレンダーでしか使われない。props をそのまま使う。", "The initial value is used only on the first render. Use the prop directly."),
  ])

L(id=22, part="state", doc="/learn/sharing-state-between-components",
  title={"ja": "コンポーネント間で state を共有する", "en": "Sharing state between components"},
  goal={"ja": "state の持ち上げと、信頼できる唯一の情報源", "en": "Lifting state up, and a single source of truth"},
  points={"ja": [
    "2 つのコンポーネントの state を連動させたいときは、子から state を消し、<b>共通の親</b>に移す（state の持ち上げ）。",
    "親は値（<code>isActive</code>）と変更用の関数（<code>onShow</code>）を props で子に渡す。",
    "state を自分で持つ子は<b>非制御</b>、props で決まる子は<b>制御された</b>コンポーネントと呼ぶ。",
    "それぞれの state には持ち主が 1 つ：<b>信頼できる唯一の情報源</b>（single source of truth）。"
  ], "en": [
    "To make two components change together, remove the state from the children and move it to their <b>common parent</b> (lifting state up).",
    "The parent passes a value (<code>isActive</code>) and a function (<code>onShow</code>) to the children.",
    "A child with its own state is <b>uncontrolled</b>. A child driven by props is <b>controlled</b>.",
    "Each piece of state has one owner: a <b>single source of truth</b>."
  ]},
  code=r'''import { useState } from 'react';

function Panel({ title, children, isActive, onShow }) {
  return (
    <section>
      <h3>{title}</h3>
      {isActive ? <p>{children}</p> : <button onClick={onShow}>Show</button>}
    </section>
  );
}

export default function Accordion() {
  const [activeIndex, setActiveIndex] = useState(0);
  return (
    <>
      <Panel title="About" isActive={activeIndex === 0} onShow={() => setActiveIndex(0)}>
        Almaty is a city.
      </Panel>
      <Panel title="Etymology" isActive={activeIndex === 1} onShow={() => setActiveIndex(1)}>
        The name means apple.
      </Panel>
    </>
  );
}''',
  test={"html": "<section><h3>About</h3><p>Almaty is a city.</p></section><section><h3>Etymology</h3><button>Show</button></section>"},
  quiz=[
    Q("2 つ目のパネルの Show を押すと？", "You click Show on the second panel. What happens?",
      ["2 つ目が開き、1 つ目は閉じる", "両方開く", "2 つ目だけ開き、1 つ目も開いたまま", "何も起きない"],
      ["The second opens and the first closes.", "Both are open.", "The second opens and the first stays open.", "Nothing."],
      "開いているのは activeIndex の 1 つだけ。", "Only the panel at activeIndex is open."),
    Q("Panel は制御・非制御のどちら？", "Is Panel controlled or uncontrolled?",
      ["制御（props の isActive で決まる）", "非制御（自分の state で決まる）", "どちらでもない", "両方"],
      ["Controlled (isActive comes from props)", "Uncontrolled (its own state)", "Neither", "Both"],
      "親が完全に動きを決められる。", "The parent decides how it works."),
    Q("「信頼できる唯一の情報源」の意味は？", "What does \"single source of truth\" mean?",
      ["各 state には持ち主のコンポーネントが 1 つだけ", "全部の state をトップに置く", "サーバーだけがデータを持つ", "state を使わない"],
      ["Each state has one owner component.", "All state is at the top.", "Only the server keeps data.", "Do not use state."],
      "コピーをいくつも持たないので、食い違いが起きない。", "There are no copies, so values cannot disagree."),
  ])

L(id=23, part="state", doc="/learn/preserving-and-resetting-state",
  title={"ja": "state の保持とリセット", "en": "Preserving and resetting state"},
  goal={"ja": "ツリー上の位置と key", "en": "Position in the tree, and key"},
  points={"ja": [
    "state はコンポーネント関数ではなく、<b>UI ツリー上の位置</b>に結びついている。",
    "<b>同じ位置に同じ種類</b>のコンポーネントがあれば、state は保持される（props が変わっても）。",
    "同じ位置でも<b>種類が変わる</b>と、その下の state はリセットされる。",
    "同じ位置・同じ種類でもリセットしたいときは、違う <code>key</code> を付ける。"
  ], "en": [
    "State belongs to a <b>position in the UI tree</b>, not to the component function.",
    "If the <b>same component</b> is at the <b>same position</b>, React keeps its state (even if props change).",
    "If the <b>type changes</b> at that position, React resets the state below it.",
    "To reset at the same position with the same type, give it a different <code>key</code>."
  ]},
  code=r'''import { useState } from 'react';

function Counter({ person }) {
  const [score, setScore] = useState(0);
  return (
    <div>
      <p>{person}: {score}</p>
      <button onClick={() => setScore(score + 1)}>+1</button>
    </div>
  );
}

export default function Scoreboard() {
  const [isTaylor, setIsTaylor] = useState(true);
  return (
    <>
      {isTaylor
        ? <Counter key="Taylor" person="Taylor" />
        : <Counter key="Sarah" person="Sarah" />}
      <button onClick={() => setIsTaylor(!isTaylor)}>Next player</button>
    </>
  );
}''',
  quiz=[
    Q("上のコードで Taylor に +1 を 3 回、Next player を押すと Sarah の点数は？", "In the code above, Taylor gets +1 three times. Then you click Next player. What is Sarah's score?",
      ["0（key が違うので別の state）", "3", "1", "エラー"], ["0 (a different key means different state)", "3", "1", "an error"],
      "key を付けないと同じ位置・同じ種類なので、3 が引き継がれてしまう。", "Without keys, it is the same position and type, so Sarah would get 3."),
    Q("key を外したら、Next player の後の点数は？（Taylor が 3）", "Without keys, what is the score after Next player? (Taylor had 3)",
      ["3（state が保持される）", "0", "エラー", "1"], ["3 (state is kept)", "0", "an error", "1"],
      "props の person が変わるだけで、同じ Counter として扱われる。", "Only the person prop changes. React sees the same Counter."),
    Q("コンポーネントの中でコンポーネントを定義してはいけない理由は、この回の内容でいうと？", "Why not define a component inside a component, based on this lesson?",
      ["毎回「違う種類」のコンポーネントになり、state がリセットされるから", "コンパイルエラーになるから", "key が付けられないから", "props が渡せないから"],
      ["Each render makes a \"different type\", so state resets.", "It does not compile.", "You cannot add a key.", "You cannot pass props."],
      "関数が毎回新しく作られるので、React には別の種類に見える。", "A new function is made each time, so React sees a new type."),
  ])

L(id=24, part="state", doc="/learn/extracting-state-logic-into-a-reducer",
  title={"ja": "state ロジックをリデューサに抽出する", "en": "Extracting state logic into a reducer"},
  goal={"ja": "useReducer と dispatch", "en": "useReducer and dispatch"},
  points={"ja": [
    "更新のロジックが多いときは、<b>リデューサ</b>（reducer）関数 1 つにまとめる：<code>(state, action) =&gt; 新しい state</code>。",
    "コンポーネントでは <code>const [tasks, dispatch] = useReducer(reducer, initial)</code>。",
    "ハンドラは「何が起きたか」を <code>dispatch({ type: 'added', text })</code> で伝えるだけ。",
    "リデューサは<b>純粋</b>に書く（中で fetch や setTimeout をしない）。テストしやすい。"
  ], "en": [
    "When you have a lot of update logic, put it in one <b>reducer</b> function: <code>(state, action) =&gt; new state</code>.",
    "In the component: <code>const [tasks, dispatch] = useReducer(reducer, initial)</code>.",
    "Handlers only say what happened: <code>dispatch({ type: 'added', text })</code>.",
    "Write the reducer as a <b>pure</b> function (no fetch or setTimeout inside). It is easy to test."
  ]},
  code=r'''import { useReducer } from 'react';

function tasksReducer(tasks, action) {
  switch (action.type) {
    case 'added':
      return [...tasks, { id: action.id, text: action.text }];
    case 'deleted':
      return tasks.filter(t => t.id !== action.id);
    default:
      throw Error('Unknown action: ' + action.type);
  }
}

let nextId = 1;

export default function TaskApp() {
  const [tasks, dispatch] = useReducer(tasksReducer, [{ id: 0, text: 'Visit Kafka Museum' }]);
  return (
    <>
      <button onClick={() => dispatch({ type: 'added', id: nextId++, text: 'Watch a puppet show' })}>Add</button>
      <ul>
        {tasks.map(t => (
          <li key={t.id}>
            {t.text} <button onClick={() => dispatch({ type: 'deleted', id: t.id })}>Delete</button>
          </li>
        ))}
      </ul>
    </>
  );
}''',
  quiz=[
    Q("リデューサの引数と戻り値は？", "What are the arguments and the return value of a reducer?",
      ["(今の state, action) を受け取り、次の state を返す", "(action) を受け取り、何も返さない", "(state) を受け取り、action を返す", "(dispatch) を受け取り、JSX を返す"],
      ["It gets (current state, action) and returns the next state.", "It gets (action) and returns nothing.", "It gets (state) and returns an action.", "It gets (dispatch) and returns JSX."],
      "Array の reduce と同じ形なので reducer と呼ばれる。", "It has the same shape as Array reduce, so we call it a reducer."),
    Q("リデューサの中でしてはいけないのは？", "What should you not do in a reducer?",
      ["fetch でサーバーに送信する", "filter で新しい配列を作る", "switch で分岐する", "知らない type でエラーを投げる"],
      ["Send data to a server with fetch", "Make a new array with filter", "Use switch", "Throw an error for unknown types"],
      "リデューサは純粋に。副作用はイベントハンドラなどで行う。", "Reducers must be pure. Do side effects in event handlers."),
    Q("<code>tasks.push(...); return tasks;</code> と書くと？", "You write <code>tasks.push(...); return tasks;</code>. What happens?",
      ["同じ配列なので、画面が更新されないことがある", "問題なく動く", "エラーになる", "2 回追加される"],
      ["It is the same array, so the screen may not update.", "It works fine.", "You get an error.", "It adds two times."],
      "リデューサでも、state を変えずに新しい値を返す。", "In a reducer too, return a new value. Do not change state."),
  ])

L(id=25, part="state", doc="/learn/passing-data-deeply-with-context",
  title={"ja": "コンテクストで深くデータを渡す", "en": "Passing data deeply with context"},
  goal={"ja": "props のバケツリレーを避ける", "en": "Avoid prop drilling"},
  points={"ja": [
    "何階層も props を手渡しするのは大変（<b>props のバケツリレー</b>）。",
    "<code>createContext(既定値)</code> で作り、上で <code>&lt;LevelContext value={level}&gt;</code> と提供、下で <code>useContext(LevelContext)</code> で読む。",
    "読むコンポーネントは、ツリー上で<b>一番近い</b>提供者の値を受け取る。なければ既定値。",
    "使いどころ：テーマ、ログイン中のユーザー、ルーティングなど。まずは props や children を検討してから。"
  ], "en": [
    "Passing props through many levels is hard. This is called <b>prop drilling</b>.",
    "Make it with <code>createContext(default)</code>. Provide it above with <code>&lt;LevelContext value={level}&gt;</code>. Read it below with <code>useContext(LevelContext)</code>.",
    "A component gets the value from the <b>closest</b> provider above it. If there is none, it gets the default.",
    "Good uses: theme, the logged-in user, routing. Try props or children first."
  ]},
  code=r'''import { createContext, useContext } from 'react';

const LevelContext = createContext(1);

function Heading({ children }) {
  const level = useContext(LevelContext);
  return level === 1 ? <h1>{children}</h1> : <h2>{children}</h2>;
}

function Section({ children }) {
  const level = useContext(LevelContext);
  return (
    <section>
      <LevelContext value={level + 1}>{children}</LevelContext>
    </section>
  );
}

export default function Page() {
  return (
    <>
      <Heading>Title</Heading>
      <Section>
        <Heading>Heading</Heading>
      </Section>
    </>
  );
}''',
  test={"html": "<h1>Title</h1><section><h2>Heading</h2></section>"},
  quiz=[
    Q("上のコードで「Heading」は何のタグになる？", "In the code above, which tag is \"Heading\"?",
      ["h2", "h1", "h3", "p"], ["h2", "h1", "h3", "p"],
      "Section が level + 1 = 2 を提供している。", "Section provides level + 1 = 2."),
    Q("提供者（Provider）が上にないとき、useContext の値は？", "There is no provider above. What does useContext return?",
      ["createContext に渡した既定値", "undefined", "エラー", "null"], ["The default from createContext", "undefined", "an error", "null"],
      "ここでは 1。だから一番上の Heading は h1。", "Here it is 1, so the top Heading is h1."),
    Q("Context を使う前にまず考えるべきなのは？", "What should you try before context?",
      ["props で渡す、または children で JSX を渡す", "グローバル変数", "localStorage", "Redux"],
      ["Pass props, or pass JSX as children.", "Global variables", "localStorage", "Redux"],
      "データの流れが見えやすいのは props。Context は本当に深いときに。", "Props make data flow easy to see. Use context when it is really deep."),
  ])

L(id=26, part="state", doc="/learn/scaling-up-with-reducer-and-context",
  title={"ja": "リデューサとコンテクストでスケールアップ", "en": "Scaling up with reducer and context"},
  goal={"ja": "state と dispatch をツリー全体に配る", "en": "Give state and dispatch to the whole tree"},
  points={"ja": [
    "useReducer の <code>tasks</code> と <code>dispatch</code> を、それぞれ Context で配る。",
    "深い子は <code>useContext(TasksDispatchContext)</code> で dispatch を取り出し、直接 action を送れる。",
    "Provider と reducer を 1 つのファイル（TasksProvider）にまとめ、<code>useTasks()</code> のようなカスタムフックで読む形にすると使いやすい。",
    "dispatch は再レンダーしても変わらない（同じ関数）ので、Context に入れても安心。"
  ], "en": [
    "Put <code>tasks</code> and <code>dispatch</code> from useReducer into two contexts.",
    "A deep child gets dispatch with <code>useContext(TasksDispatchContext)</code> and sends actions directly.",
    "Put the provider and the reducer in one file (TasksProvider). Read them with custom Hooks like <code>useTasks()</code>.",
    "dispatch does not change between renders (it is the same function), so it is safe in context."
  ]},
  code=r'''import { createContext, useContext, useReducer } from 'react';

const TasksContext = createContext(null);
const DispatchContext = createContext(null);

function reducer(tasks, action) {
  if (action.type === 'added') return [...tasks, action.text];
  return tasks;
}

export function TasksProvider({ children }) {
  const [tasks, dispatch] = useReducer(reducer, ['Buy milk']);
  return (
    <TasksContext value={tasks}>
      <DispatchContext value={dispatch}>{children}</DispatchContext>
    </TasksContext>
  );
}

export const useTasks = () => useContext(TasksContext);
export const useTasksDispatch = () => useContext(DispatchContext);

function AddButton() {
  const dispatch = useTasksDispatch();
  return <button onClick={() => dispatch({ type: 'added', text: 'Walk' })}>Add</button>;
}

function List() {
  return <ul>{useTasks().map(t => <li key={t}>{t}</li>)}</ul>;
}

export default function App() {
  return (
    <TasksProvider>
      <AddButton />
      <List />
    </TasksProvider>
  );
}''',
  test={"clickText": [["button", "Walk"]]},
  quiz=[
    Q("AddButton を押すと？", "You click AddButton. What happens?",
      ["List に Walk が増える", "何も起きない", "AddButton だけ再レンダーされる", "エラー"],
      ["Walk is added to List.", "Nothing.", "Only AddButton renders again.", "An error."],
      "dispatch → reducer → 新しい tasks → TasksContext を読む List が再レンダー。", "dispatch → reducer → new tasks → List, which reads TasksContext, renders again."),
    Q("tasks と dispatch を別々の Context にする利点は？", "Why use two contexts for tasks and dispatch?",
      ["dispatch だけ使う子は、tasks が変わっても値が変わらない", "1 つの Context には 1 つの値しか入れられないから", "速度は変わらない", "TypeScript の都合"],
      ["Children that use only dispatch get a value that does not change when tasks change.", "One context can hold only one value.", "No difference.", "Because of TypeScript."],
      "読む側が必要なものだけを受け取れる。", "Each reader gets only what it needs."),
    Q("<code>useTasks()</code> のようにカスタムフックで包む利点は？", "Why wrap it in a custom Hook like <code>useTasks()</code>?",
      ["使う側が Context の名前や作りを知らなくてよくなる", "Context が不要になる", "再レンダーがなくなる", "サーバーで動くようになる"],
      ["Users do not need to know the context name or details.", "You do not need context.", "No more renders.", "It runs on the server."],
      "中身を後で変えても、使う側のコードはそのまま。", "You can change the inside later. The user code stays the same."),
  ])

# ───────────────────────── 避難ハッチ ─────────────────────────
L(id=27, part="escape", doc="/learn/referencing-values-with-refs",
  title={"ja": "ref で値を参照する", "en": "Referencing values with refs"},
  goal={"ja": "再レンダーしない「覚えておく箱」", "en": "A box that remembers without rendering"},
  points={"ja": [
    "<code>const ref = useRef(0)</code> は <code>{ current: 0 }</code> という箱を返す。レンダーをまたいで値が残る。",
    "<code>ref.current</code> を変えても<b>再レンダーされない</b>。表示に使う値は state、表示に使わない値（タイマー ID など）は ref。",
    "ref の値は<b>すぐ変わる</b>（state のようなスナップショットではない）。",
    "レンダー中に <code>ref.current</code> を読んだり書いたりしない。イベントハンドラや Effect の中で使う。"
  ], "en": [
    "<code>const ref = useRef(0)</code> gives a box: <code>{ current: 0 }</code>. The value stays between renders.",
    "Changing <code>ref.current</code> <b>does not cause a render</b>. Use state for values you show. Use refs for values you do not show (like a timer ID).",
    "A ref changes <b>right away</b>. It is not a snapshot like state.",
    "Do not read or write <code>ref.current</code> during render. Use it in event handlers or Effects."
  ]},
  code=r'''import { useState, useRef } from 'react';

export default function Stopwatch() {
  const [startTime, setStartTime] = useState(null);
  const [now, setNow] = useState(null);
  const intervalRef = useRef(null);

  function handleStart() {
    setStartTime(Date.now());
    setNow(Date.now());
    clearInterval(intervalRef.current);
    intervalRef.current = setInterval(() => setNow(Date.now()), 10);
  }

  function handleStop() {
    clearInterval(intervalRef.current);
  }

  const seconds = startTime && now ? (now - startTime) / 1000 : 0;
  return (
    <>
      <h1>Time passed: {seconds.toFixed(3)}</h1>
      <button onClick={handleStart}>Start</button>
      <button onClick={handleStop}>Stop</button>
    </>
  );
}''',
  quiz=[
    Q("このボタンを押すと、表示は？", "You click this button. What does it show?",
      ["ずっと 0 のまま（ref を変えても再レンダーされない）", "1, 2, 3 と増える", "エラー", "1 回目だけ 1"],
      ["Always 0 (changing a ref does not render)", "1, 2, 3...", "An error", "1 only the first time"],
      "数は増えているが、画面に出すなら state を使う。", "The number goes up, but to show it, use state.",
      code="const count = useRef(0);\nreturn (\n  <button onClick={() => count.current++}>\n    {count.current}\n  </button>\n);"),
    Q("タイマー ID を ref に入れる理由は？", "Why keep the timer ID in a ref?",
      ["表示には使わず、Stop のときに読めればよいから", "state だと保存できないから", "速いから", "必須のルールだから"],
      ["We do not show it. We only need it in Stop.", "State cannot keep it.", "It is faster.", "It is a required rule."],
      "表示に関係ない値で state を使うと、無駄な再レンダーが起きる。", "Using state for values you do not show causes extra renders."),
    Q("<code>ref.current = 5; console.log(ref.current)</code> の出力は？", "What does <code>ref.current = 5; console.log(ref.current)</code> print?",
      ["5", "前の値", "undefined", "次のレンダーで 5"], ["5", "the old value", "undefined", "5 on the next render"],
      "ref は普通の JS オブジェクトなので、すぐ変わる。", "A ref is a normal JS object, so it changes right away."),
  ])

L(id=28, part="escape", doc="/learn/manipulating-the-dom-with-refs",
  title={"ja": "ref で DOM を操作する", "en": "Manipulating the DOM with refs"},
  goal={"ja": "フォーカスやスクロール", "en": "Focus and scroll"},
  points={"ja": [
    "<code>&lt;input ref={inputRef} /&gt;</code> と書くと、コミット後に <code>inputRef.current</code> にその DOM 要素が入る。",
    "フォーカス <code>focus()</code>、スクロール <code>scrollIntoView()</code>、サイズ取得など、React にない操作に使う。",
    "React 19 では、自作コンポーネントも <code>ref</code> を普通の props として受け取って、中の要素に渡せる。",
    "React が管理している DOM を勝手に削除・追加しない。変えてよいのは React が触らない部分だけ。"
  ], "en": [
    "Write <code>&lt;input ref={inputRef} /&gt;</code>. After commit, <code>inputRef.current</code> holds that DOM element.",
    "Use it for things React does not do: <code>focus()</code>, <code>scrollIntoView()</code>, reading sizes.",
    "In React 19, your own component can take <code>ref</code> as a normal prop and pass it to an element inside.",
    "Do not remove or add DOM nodes that React manages. Change only parts React does not touch."
  ]},
  code=r'''import { useRef } from 'react';

function MyInput({ ref, ...props }) {
  return <input ref={ref} {...props} />;
}

export default function Form() {
  const inputRef = useRef(null);
  return (
    <>
      <MyInput ref={inputRef} placeholder="Your name" />
      <button onClick={() => inputRef.current.focus()}>Focus the input</button>
    </>
  );
}''',
  quiz=[
    Q("最初のレンダー中に <code>inputRef.current</code> を読むと？", "You read <code>inputRef.current</code> during the first render. What is it?",
      ["null（DOM はコミットで作られるので、まだない）", "input 要素", "undefined", "エラー"],
      ["null (the DOM is made in commit, so it is not there yet)", "the input element", "undefined", "an error"],
      "ref の中身はイベントハンドラや Effect で使う。", "Use the ref in event handlers or Effects."),
    Q("ref が向いている使い方は？", "What is a good use of a ref?",
      ["ボタンを押したら input にフォーカスする", "リストの項目を追加する", "テキストの表示を切り替える", "props を子に渡す"],
      ["Focus an input when you click a button", "Add an item to a list", "Change the text you show", "Pass props to a child"],
      "表示の中身は state と JSX で。DOM の命令的な操作だけ ref で。", "Use state and JSX for what you show. Use refs only for imperative DOM actions."),
    Q("React 19 で自作コンポーネントに ref を渡すには？", "In React 19, how do you pass a ref to your own component?",
      ["ref を普通の props として受け取り、中の要素に付ける", "必ず forwardRef で包む", "渡せない", "Context を使う"],
      ["Take ref as a normal prop and put it on an element inside.", "You must wrap it in forwardRef.", "You cannot.", "Use context."],
      "以前は forwardRef が必要だったが、React 19 から不要になった。", "Before, you needed forwardRef. From React 19, you do not."),
  ])

L(id=29, part="escape", doc="/learn/synchronizing-with-effects",
  title={"ja": "Effect で同期する", "en": "Synchronizing with Effects"},
  goal={"ja": "外部のシステムと同期する", "en": "Sync with an outside system"},
  points={"ja": [
    "<b>Effect</b> はレンダーの<b>後</b>（コミットの後）に動くコード。外部システム（ネットワーク、ブラウザ API、他のライブラリ）との同期に使う。",
    "<code>useEffect(() =&gt; { ... }, [deps])</code>。依存配列の値が前回と変わったときだけ再実行。<code>[]</code> なら最初の 1 回だけ。",
    "<b>クリーンアップ</b>関数を return すると、次の実行の前とアンマウントのときに呼ばれる（接続を切るなど）。",
    "開発中の StrictMode では、マウント→クリーンアップ→マウントと 2 回動く。クリーンアップが正しいか確かめるため。"
  ], "en": [
    "An <b>Effect</b> runs <b>after</b> render (after commit). Use it to sync with outside systems: the network, browser APIs, other libraries.",
    "<code>useEffect(() =&gt; { ... }, [deps])</code>. It runs again only when a value in the array changes. With <code>[]</code> it runs only once.",
    "If you return a <b>cleanup</b> function, React calls it before the next run and on unmount (for example, to disconnect).",
    "In development, StrictMode runs it twice: mount, cleanup, mount. This checks your cleanup."
  ]},
  code=r'''import { useState, useEffect } from 'react';

function createConnection(roomId) {
  return {
    connect() { console.log('connect ' + roomId); },
    disconnect() { console.log('disconnect ' + roomId); },
  };
}

export default function ChatRoom() {
  const [roomId, setRoomId] = useState('general');
  useEffect(() => {
    const conn = createConnection(roomId);
    conn.connect();
    return () => conn.disconnect();
  }, [roomId]);
  return <button onClick={() => setRoomId('travel')}>Go to travel</button>;
}''',
  test={"effectLog": ["connect general", "disconnect general", "connect travel"]},
  quiz=[
    Q("（StrictMode なし）表示して、ボタンを押すとログは？", "(No StrictMode) It shows, then you click the button. What is the log?",
      ["connect general → disconnect general → connect travel", "connect general → connect travel", "connect travel だけ", "connect general だけ"],
      ["connect general, disconnect general, connect travel", "connect general, connect travel", "only connect travel", "only connect general"],
      "roomId が変わると、前のクリーンアップ → 新しい Effect の順に動く。", "When roomId changes, the old cleanup runs, then the new Effect."),
    Q("依存配列を書かない <code>useEffect(() =&gt; {...})</code> はいつ動く？", "When does <code>useEffect(() =&gt; {...})</code> with no array run?",
      ["毎回のレンダーの後", "最初の 1 回だけ", "一度も動かない", "アンマウントのときだけ"],
      ["After every render", "Only once", "Never", "Only on unmount"],
      "<code>[]</code> を書くと最初の 1 回だけ。", "With <code>[]</code>, only once."),
    Q("開発中に Effect が 2 回動くのは？", "Why does the Effect run twice in development?",
      ["StrictMode がクリーンアップの漏れを見つけるため（本番では 1 回）", "バグなので直す必要がある", "依存配列が間違っているから", "サーバーとブラウザで 2 回"],
      ["StrictMode checks your cleanup. In production it runs once.", "It is a bug you must fix.", "The array is wrong.", "Once on the server and once in the browser."],
      "止めるのではなく、2 回動いても正しく動くようにクリーンアップを書く。", "Do not stop it. Write cleanup so it works even when it runs twice."),
  ])

L(id=30, part="escape", doc="/learn/you-might-not-need-an-effect",
  title={"ja": "そのエフェクトは不要かも", "en": "You might not need an Effect"},
  goal={"ja": "Effect を使わずに済むパターン", "en": "Patterns that do not need an Effect"},
  points={"ja": [
    "props や state から計算できる値は、Effect で state に入れず、<b>レンダー中に計算</b>する。",
    "重い計算は <code>useMemo(() =&gt; ..., [deps])</code> でキャッシュできる（React Compiler があれば自動）。",
    "props が変わったら state を全部リセットしたい → Effect ではなく <code>key</code> を変える。",
    "ユーザーの操作で起きること（送信、通知）は Effect ではなく<b>イベントハンドラ</b>に書く。"
  ], "en": [
    "If you can calculate a value from props or state, <b>calculate it during render</b>. Do not put it in state with an Effect.",
    "You can cache slow calculations with <code>useMemo(() =&gt; ..., [deps])</code> (React Compiler can do it for you).",
    "To reset all state when a prop changes, change the <code>key</code>, not an Effect.",
    "Things caused by a user action (sending, showing a message) go in the <b>event handler</b>, not an Effect."
  ]},
  code=r'''import { useState } from 'react';

export default function Form() {
  const [firstName, setFirstName] = useState('Taylor');
  const [lastName, setLastName] = useState('Swift');

  // NG: const [fullName, setFullName] = useState('');
  //     useEffect(() => setFullName(firstName + ' ' + lastName), [firstName, lastName]);

  const fullName = firstName + ' ' + lastName; // OK
  return <p>{fullName}</p>;
}''',
  test={"html": "<p>Taylor Swift</p>"},
  quiz=[
    Q("fullName を Effect で state に入れる方法の問題は？", "What is wrong with putting fullName in state with an Effect?",
      ["古い値で 1 回描いてから、もう 1 回描き直すので無駄で、ずれる瞬間がある", "動かない", "無限ループになる", "問題ない"],
      ["React renders once with the old value, then again. It is wasteful and can be wrong for a moment.", "It does not work.", "Infinite loop.", "No problem."],
      "計算できるものはレンダー中に計算すれば 1 回で済む。", "Calculate it during render. One render is enough."),
    Q("「購入ボタンを押したら通知を出す」処理はどこに書く？", "Where do you show a message when the user clicks Buy?",
      ["onClick のイベントハンドラ", "useEffect の中", "コンポーネント本体", "useMemo の中"],
      ["In the onClick handler", "In useEffect", "In the component body", "In useMemo"],
      "ユーザーの操作が原因なら、その操作のハンドラに書く。", "If a user action causes it, put it in that handler."),
    Q("userId が変わったらコメント欄の state を全部リセットしたい。よい方法は？", "You want to reset all comment state when userId changes. What is best?",
      ["&lt;Profile key={userId} /&gt; のように key を付ける", "useEffect で全部の state を set し直す", "ページを再読み込みする", "グローバル変数を使う"],
      ["Add a key: &lt;Profile key={userId} /&gt;", "Reset every state in useEffect", "Reload the page", "Use a global variable"],
      "key が変わると、別のコンポーネントとして作り直される。", "When the key changes, React makes a new component."),
  ])

L(id=31, part="escape", doc="/learn/lifecycle-of-reactive-effects",
  title={"ja": "リアクティブなエフェクトのライフサイクル", "en": "Lifecycle of reactive Effects"},
  goal={"ja": "Effect は「同期の開始と停止」", "en": "An Effect starts and stops syncing"},
  points={"ja": [
    "コンポーネントは「マウント・更新・アンマウント」するが、Effect は「<b>同期を開始</b>」と「<b>同期を停止</b>」の 2 つだけを考える。",
    "props や state のように、再レンダーで変わりうる値は<b>リアクティブ</b>な値。Effect の中で使うなら依存配列に入れる。",
    "コンポーネントの外の定数や、Effect の中で作った値はリアクティブではないので、依存に入れなくてよい。",
    "リンター（eslint-plugin-react-hooks）が依存の漏れを教えてくれる。黙らせずに従う。"
  ], "en": [
    "A component mounts, updates and unmounts. An Effect only thinks about two things: <b>start syncing</b> and <b>stop syncing</b>.",
    "Values that can change on a new render, like props and state, are <b>reactive</b>. If an Effect uses them, put them in the array.",
    "Constants outside the component, or values made inside the Effect, are not reactive. They do not go in the array.",
    "The linter (eslint-plugin-react-hooks) tells you about missing dependencies. Follow it. Do not hide the warning."
  ]},
  code=r'''import { useEffect } from 'react';

const serverUrl = 'https://localhost:1234'; // 外の定数：依存に不要

export default function ChatRoom({ roomId }) {
  useEffect(() => {
    const conn = { roomId, serverUrl };
    console.log('start syncing', conn.roomId);
    return () => console.log('stop syncing', conn.roomId);
  }, [roomId]); // roomId は props（リアクティブ）
  return <h1>Welcome to {roomId}</h1>;
}''',
  quiz=[
    Q("このコードで依存配列に入れるべきものは？", "In this code, what goes in the array?",
      ["roomId だけ", "roomId と serverUrl", "なし（空でよい）", "conn"],
      ["only roomId", "roomId and serverUrl", "nothing", "conn"],
      "serverUrl はコンポーネントの外の定数で、レンダーで変わらない。", "serverUrl is a constant outside the component. It never changes on render."),
    Q("roomId が general → travel に変わったときの動きは？", "roomId changes from general to travel. What happens?",
      ["general の同期を停止 → travel の同期を開始", "travel の同期を開始するだけ", "何も起きない", "コンポーネントがアンマウントされる"],
      ["Stop syncing general, then start syncing travel.", "Only start syncing travel.", "Nothing.", "The component unmounts."],
      "コンポーネントは表示されたまま、Effect だけが再同期する。", "The component stays. Only the Effect syncs again."),
    Q("依存配列から必要な値を外して警告を黙らせると？", "You remove a needed value from the array to hide the warning. What happens?",
      ["値が変わっても Effect が動かず、古い値のまま同期するバグになる", "速くなるだけ", "エラーで止まる", "React が自動で補う"],
      ["The Effect does not run when the value changes. It keeps syncing with old values.", "It just gets faster.", "It stops with an error.", "React adds it for you."],
      "依存を減らしたいなら、コードの方を変える（次の回とその次の回）。", "To use fewer dependencies, change the code (next lessons)."),
  ])

L(id=32, part="escape", doc="/learn/separating-events-from-effects",
  title={"ja": "イベントとエフェクトを切り離す", "en": "Separating events from Effects"},
  goal={"ja": "useEffectEvent で「反応しない」ロジックを分ける", "en": "Use useEffectEvent for logic that should not react"},
  points={"ja": [
    "イベントハンドラは<b>特定の操作</b>に反応して動く。Effect は<b>同期が必要なとき</b>（依存が変わったとき）に動く。",
    "Effect の中に「最新の値を読みたいだけで、変わっても再接続したくない値」（テーマ色など）があると困る。",
    "<code>useEffectEvent</code> で、その部分を<b>エフェクトイベント</b>として切り出す。中では常に最新の props や state が見える。",
    "エフェクトイベントは依存配列に入れない。Effect の中からだけ呼ぶ。"
  ], "en": [
    "Event handlers run for <b>a specific action</b>. Effects run when <b>syncing is needed</b> (when dependencies change).",
    "Sometimes an Effect needs to read the newest value, but should not reconnect when it changes (like a theme color).",
    "Use <code>useEffectEvent</code> to move that part into an <b>Effect Event</b>. Inside it, you always see the newest props and state.",
    "Do not put Effect Events in the array. Call them only from inside Effects."
  ]},
  code=r'''import { useEffect, useEffectEvent } from 'react';

export default function ChatRoom({ roomId, theme }) {
  const onConnected = useEffectEvent(() => {
    console.log('Connected! theme=' + theme);
  });

  useEffect(() => {
    console.log('connect ' + roomId);
    onConnected();
    return () => console.log('disconnect ' + roomId);
  }, [roomId]); // theme は入れない

  return <h1>Welcome to {roomId}</h1>;
}''',
  quiz=[
    Q("theme だけが変わったとき、上の Effect は？", "Only theme changes. What does the Effect above do?",
      ["再実行されない（再接続しない）", "再接続する", "エラーになる", "onConnected だけ動く"],
      ["It does not run again (no reconnect).", "It reconnects.", "An error.", "Only onConnected runs."],
      "依存は roomId だけ。theme は Effect Event の中で最新を読む。", "Only roomId is a dependency. The Effect Event reads the newest theme."),
    Q("roomId が変わって再接続したとき、onConnected が読む theme は？", "roomId changes and it reconnects. Which theme does onConnected see?",
      ["最新の theme", "最初の theme", "undefined", "前回の theme"], ["The newest theme", "The first theme", "undefined", "The previous theme"],
      "Effect Event は常に最新の props と state を見る。", "Effect Events always see the newest props and state."),
    Q("Effect Event をボタンの onClick から呼ぶのは？", "Can you call an Effect Event from a button's onClick?",
      ["NG。Effect の中からだけ呼ぶ", "OK", "OK だが遅い", "useEffect を書かなければ OK"],
      ["No. Call it only from Effects.", "Yes.", "Yes, but it is slow.", "Yes, if there is no useEffect."],
      "ボタンの処理は普通のイベントハンドラに書けばよい。", "For a button, use a normal event handler."),
  ])

L(id=33, part="escape", doc="/learn/removing-effect-dependencies",
  title={"ja": "エフェクトの依存値を取り除く", "en": "Removing Effect dependencies"},
  goal={"ja": "依存を減らすには、コードを変える", "en": "To remove a dependency, change the code"},
  points={"ja": [
    "依存配列はコードから決まるもので、自分で選ぶものではない。減らしたいならコードを変える。",
    "それはイベントで済む処理では？ → イベントハンドラへ移す。",
    "前の state をもとに更新しているだけなら <b>更新関数</b> <code>setMessages(msgs =&gt; [...msgs, m])</code> にすれば、state を依存から外せる。",
    "レンダー中に作るオブジェクトや関数は<b>毎回新しい</b>ので、依存にあると毎回再実行される。Effect の中で作るか、プリミティブ値を依存にする。"
  ], "en": [
    "The code decides the dependencies. You do not choose them. To remove one, change the code.",
    "Can an event do this work? Then move it to an event handler.",
    "If you only update from the previous state, use an <b>updater function</b>: <code>setMessages(msgs =&gt; [...msgs, m])</code>. Then the state is not a dependency.",
    "Objects and functions made during render are <b>new every time</b>. In the array, they make the Effect run every time. Make them inside the Effect, or depend on primitive values."
  ]},
  code=r'''import { useState, useEffect } from 'react';

export default function ChatRoom({ roomId }) {
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    const options = { roomId }; // Effect の中で作る
    const id = setInterval(() => {
      setMessages(msgs => [...msgs, 'hi from ' + options.roomId]);
    }, 1000);
    return () => clearInterval(id);
  }, [roomId]); // messages も options も不要

  return <p>{messages.length} messages</p>;
}''',
  quiz=[
    Q("この Effect の問題は？", "What is wrong with this Effect?",
      ["options がレンダーのたびに新しいオブジェクトなので、毎回再接続する", "問題ない", "roomId が足りない", "クリーンアップがない"],
      ["options is a new object on every render, so it reconnects every time.", "Nothing.", "roomId is missing.", "No cleanup."],
      "options を Effect の中で作り、依存は roomId にする。", "Make options inside the Effect, and depend on roomId.",
      code="const options = { roomId };\nuseEffect(() => {\n  const conn = connect(options);\n  return () => conn.close();\n}, [options]);"),
    Q("<code>setMessages([...messages, m])</code> を <code>setMessages(msgs =&gt; [...msgs, m])</code> に変えると？", "You change <code>setMessages([...messages, m])</code> to <code>setMessages(msgs =&gt; [...msgs, m])</code>. What happens?",
      ["messages を依存配列から外せる", "動かなくなる", "2 回追加される", "何も変わらない"],
      ["You can remove messages from the array.", "It stops working.", "It adds two times.", "Nothing changes."],
      "更新関数は前の値を引数で受け取るので、Effect が messages を読まなくてよい。", "The updater gets the previous value, so the Effect does not read messages."),
    Q("依存の警告を <code>// eslint-disable-next-line</code> で消すのは？", "Should you hide the dependency warning with <code>// eslint-disable-next-line</code>?",
      ["避ける。古い値を使うバグの原因になる", "推奨される", "React が禁止している構文", "速くなるので良い"],
      ["Avoid it. It causes bugs with old values.", "It is recommended.", "React forbids this syntax.", "Good, it is faster."],
      "警告はコードを直すヒント。", "The warning is a hint to fix your code."),
  ])

L(id=34, part="escape", doc="/learn/reusing-logic-with-custom-hooks",
  title={"ja": "カスタムフックでロジックを再利用する", "en": "Reusing logic with custom Hooks"},
  goal={"ja": "use で始まる自分のフック", "en": "Your own Hooks that start with use"},
  points={"ja": [
    "複数のコンポーネントで同じ Effect や state のロジックを使うなら、<b>カスタムフック</b>に切り出す。",
    "名前は <code>use</code> + 大文字で始める（useOnlineStatus）。中で他のフックを呼べる。",
    "カスタムフックが共有するのは<b>ロジック</b>で、<b>state そのものではない</b>。呼ぶたびに別々の state ができる。",
    "フックを使わない関数に use を付けない。普通の関数でよい。"
  ], "en": [
    "If many components use the same Effect or state logic, move it into a <b>custom Hook</b>.",
    "The name starts with <code>use</code> and a capital letter (useOnlineStatus). It can call other Hooks.",
    "Custom Hooks share <b>logic</b>, <b>not the state itself</b>. Each call gets its own state.",
    "Do not add use to a function that does not call Hooks. A normal function is fine."
  ]},
  code=r'''import { useState, useEffect } from 'react';

function useOnlineStatus() {
  const [isOnline, setIsOnline] = useState(true);
  useEffect(() => {
    const on = () => setIsOnline(true);
    const off = () => setIsOnline(false);
    window.addEventListener('online', on);
    window.addEventListener('offline', off);
    return () => {
      window.removeEventListener('online', on);
      window.removeEventListener('offline', off);
    };
  }, []);
  return isOnline;
}

export default function StatusBar() {
  const isOnline = useOnlineStatus();
  return <h1>{isOnline ? '✅ Online' : '❌ Disconnected'}</h1>;
}''',
  test={"html": "<h1>✅ Online</h1>"},
  quiz=[
    Q("2 つのコンポーネントで useOnlineStatus() を呼ぶと、state は？", "Two components call useOnlineStatus(). What about the state?",
      ["それぞれ別々の state を持つ", "1 つの state を共有する", "2 つ目はエラー", "最初に呼んだ方だけ動く"],
      ["Each has its own state.", "They share one state.", "The second has an error.", "Only the first works."],
      "共有したいなら、state を持ち上げるか Context を使う。", "To share it, lift state up or use context."),
    Q("カスタムフックの名前のルールは？", "What is the rule for custom Hook names?",
      ["use で始めて、次は大文字（useFormInput）", "Hook で終わる", "大文字で始める", "自由"],
      ["Start with use and a capital letter (useFormInput)", "End with Hook", "Start with a capital letter", "Anything"],
      "リンターが use で始まる関数をフックとしてチェックできる。", "The linter checks functions that start with use as Hooks."),
    Q("中でフックを 1 つも呼ばない <code>useSorted(items)</code> は？", "<code>useSorted(items)</code> calls no Hooks. Is the name OK?",
      ["use を付けず、普通の関数 getSorted にする", "そのままでよい", "必ず useMemo を中で使う", "コンポーネントにする"],
      ["Remove use. Make it a normal function: getSorted.", "It is fine.", "It must use useMemo.", "Make it a component."],
      "use を付けると、if の中で呼べないなどフックのルールが余計にかかる。", "With use, Hook rules apply (for example, you cannot call it in if)."),
  ])
