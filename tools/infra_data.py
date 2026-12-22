# インフラ タブの教材データ（Docker → Kubernetes → CI/CD → 運用と観測）
# lang: sh / dockerfile / yaml / hcl / json / ts
# verify: k8s（スキーマ検証）/ compose / actions（actionlint）/ hcl / json / dockerfile / yaml / run（実行して out と比較）
# quiz の choices は先頭が正解

PARTS = [
  ("docker", "Docker", [1, 2, 3, 4, 5, 37, 38, 39, 6]),
  ("k8s", "Kubernetes", [7, 8, 9, 10, 11, 12, 13, 14, 15, 16]),
  ("cicd", "CI/CD", [17, 18, 19, 20, 21, 22, 23, 24]),
  ("terraform", "Terraform", [27, 31, 32, 33, 34, 35, 36]),
  ("ops", "運用と観測", [25, 26, 28, 29, 30]),
]

LESSONS = []
def L(**kw):
    LESSONS.append(kw)

def Q(q, choices, why, code=None, check=None):
    d = {"q": q, "choices": choices, "why": why}
    if code: d["code"] = code
    if check: d["check"] = check
    return d

# ───────────────────────── Docker ─────────────────────────
L(id=1, title="コンテナとは", goal="VM との違い、イメージとコンテナ",
  points=[
    "<b>コンテナ</b>は、OS のカーネルを共有したまま、プロセスを隔離（namespaces）し、使える資源を制限（cgroups）したもの。<b>VM</b> はカーネルごと別の OS を動かす。だからコンテナは軽く、数秒以内で起動する。",
    "<b>イメージ</b>は実行に必要なファイル一式の読み取り専用テンプレート、<b>コンテナ</b>はそこから起動した実行中のもの（クラスとインスタンスの関係）。",
    "イメージは<b>レジストリ</b>（Docker Hub・Amazon ECR・GitHub Container Registry）に置き、どこでも pull して同じものを動かせる。",
    "Mac や Windows の Docker Desktop は、裏で小さな Linux の VM を動かしている（コンテナは Linux カーネルの機能だから）。"
  ],
  lang="sh",
  code=r'''docker pull node:22-slim                     # レジストリからイメージを取得
docker run --rm node:22-slim node -e "console.log(process.version)"
docker images                                # 手元のイメージ一覧
docker ps -a                                 # コンテナ一覧（止まっているものも）
docker run -d --name web -p 8080:80 nginx    # バックグラウンドで起動
docker logs -f web                           # ログを見る
docker stop web && docker rm web             # 止めて削除''',
  quiz=[
    Q("コンテナと VM の一番の違いは？", ["コンテナはホストの OS カーネルを共有する。VM はカーネルごと別に動かす", "コンテナの方が安全", "VM は Linux でしか動かない", "違いはない"],
      "カーネルを共有するので軽くて速いが、隔離の強さは VM の方が上。"),
    Q("イメージとコンテナの関係は？", ["イメージがテンプレート、コンテナはそこから起動した実体", "同じもの", "コンテナからイメージが自動で作られる", "イメージは実行中のプロセス"],
      "1 つのイメージから、いくつでもコンテナを起動できる。"),
    Q("<code>docker run --rm</code> の <code>--rm</code> は？", ["コンテナが終了したら自動で削除する", "イメージを削除する", "root で実行しない", "ネットワークを切る"],
      "使い捨ての実行に便利。付けないと停止したコンテナが残り続ける。"),
  ])

L(id=2, title="イメージとレイヤー", goal="キャッシュを効かせて速くビルドする",
  points=[
    "Dockerfile の命令（<code>RUN</code>・<code>COPY</code> など）は 1 つずつ<b>レイヤー</b>になり、積み重なってイメージになる。",
    "ビルドではレイヤーが<b>キャッシュ</b>される。ある命令の入力が変わると、そこから下はすべて作り直しになる。",
    "だから<b>変わりにくいもの（依存のインストール）を上に、変わりやすいもの（ソースコード）を下に</b>書く。",
    "タグ（<code>node:22-slim</code>）は後から別のイメージを指すことがある。完全に固定したいときは<b>ダイジェスト</b>（<code>@sha256:...</code>）で指定する。"
  ],
  lang="dockerfile",
  verify="dockerfile",
  code=r'''FROM node:22-slim
WORKDIR /app

# 1. 依存の定義だけ先にコピー（変わりにくい）
COPY package.json package-lock.json ./
RUN npm ci

# 2. ソースは最後（よく変わる）
COPY . .
RUN npm run build

CMD ["node", "dist/server.js"]''',
  quiz=[
    Q("ソースコードだけを変えて再ビルドすると、<code>RUN npm ci</code> は？", ["キャッシュが使われ、実行されない", "毎回実行される", "エラーになる", "スキップされて依存が消える"],
      "その上の COPY package*.json の内容が変わっていないので、キャッシュが効く。"),
    Q("<code>COPY . .</code> を <code>RUN npm ci</code> より上に書くと？", ["ソースを1文字変えるたびに npm ci からやり直しになり、遅い", "速くなる", "エラーになる", "変わらない"],
      "上のレイヤーが変わると、下は全部作り直し。"),
    Q("同じイメージを確実に使い続けたいときの指定は？", ["@sha256:... のダイジェスト", "latest タグ", "メジャーバージョンのタグ（node:22）", "タグなし"],
      "タグは付け替えられるが、ダイジェストは中身そのものから計算されるので変わらない。"),
  ])

L(id=3, title="Dockerfile の命令", goal="ENTRYPOINT・CMD・ENV・ARG・EXPOSE",
  points=[
    "<code>ARG</code> はビルド中だけの変数、<code>ENV</code> は実行中のコンテナにも残る環境変数。",
    "<code>ENTRYPOINT</code> は必ず実行するコマンド、<code>CMD</code> はその<b>デフォルトの引数</b>（<code>docker run イメージ 引数</code> で上書きできる）。",
    "<code>CMD [\"node\", \"app.js\"]</code>（exec 形式）で書く。<code>CMD node app.js</code>（shell 形式）だと <code>/bin/sh</code> 経由になり、停止の合図（SIGTERM）がアプリに届かないことがある。",
    "<code>EXPOSE</code> は「このポートを使う」という<b>メモ</b>で、それだけでは外から届かない。公開するのは <code>docker run -p</code> やオーケストレーター。なお Dockerfile のコメントは行頭の <code>#</code> だけで、命令の後ろには書けない。"
  ],
  lang="dockerfile",
  verify="dockerfile",
  code=r'''FROM node:22-slim
# ビルド時だけの変数：docker build --build-arg APP_VERSION=1.2.0
ARG APP_VERSION=dev
ENV NODE_ENV=production \
    APP_VERSION=${APP_VERSION}
WORKDIR /app
COPY dist ./dist
# メモ（これだけでは公開されない）
EXPOSE 3000
USER node
HEALTHCHECK --interval=30s CMD node -e "fetch('http://localhost:3000/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
ENTRYPOINT ["node"]
# docker run img dist/worker.js で上書きできる
CMD ["dist/server.js"]''',
  quiz=[
    Q("<code>ENTRYPOINT [\"node\"]</code> と <code>CMD [\"dist/server.js\"]</code> のイメージを <code>docker run img dist/worker.js</code> で起動すると？", ["node dist/worker.js が実行される", "node dist/server.js が実行される", "dist/worker.js だけが実行される", "エラー"],
      "run の後ろの引数は CMD を置き換える。ENTRYPOINT はそのまま。"),
    Q("Dockerfile に <code>EXPOSE 3000</code> と書けば、ホストの 3000 番から接続できる？", ["できない。docker run -p 3000:3000 などで公開が必要", "できる", "EXPOSE だけで全世界に公開される", "80 番に変換される"],
      "EXPOSE はドキュメントのようなもの。"),
    Q("<code>CMD npm start</code>（shell 形式）の問題は？", ["シェルや npm がプロセスの親になり、SIGTERM がアプリに届かず、安全に止まれないことがある", "動かない", "遅いだけ", "問題ない"],
      "exec 形式で node を直接起動する。"),
  ])

L(id=4, title="docker run：ポート・環境変数・ボリューム・ネットワーク", goal="コンテナを外とつなぐ",
  points=[
    "<b>ポート</b>：<code>-p 8080:3000</code> は「ホストの 8080 → コンテナの 3000」。",
    "<b>環境変数</b>：<code>-e KEY=value</code> や <code>--env-file .env</code>。設定はイメージに焼き込まず、起動時に渡す。",
    "<b>ボリューム</b>：コンテナを消すと中のファイルも消える。残したいデータ（DB など）は名前付きボリューム（<code>-v pgdata:/var/lib/...</code>）、開発中のソースはバインドマウント（<code>-v $(pwd):/app</code>）。",
    "<b>ネットワーク</b>：自分で作ったネットワークに入れたコンテナ同士は、<b>コンテナ名</b>で通信できる（Docker の DNS）。"
  ],
  lang="sh",
  code=r'''docker network create app-net

docker run -d --name db --network app-net \
  -e POSTGRES_PASSWORD=secret \
  -v pgdata:/var/lib/postgresql/data \
  postgres:17

docker run -d --name api --network app-net \
  -p 8080:3000 \
  -e DATABASE_URL=postgres://postgres:secret@db:5432/postgres \
  my-api:1.0.0

docker exec -it api sh        # 動いているコンテナの中に入る
docker volume ls              # pgdata が残っている''',
  quiz=[
    Q("<code>-p 8080:3000</code> の意味は？", ["ホストの 8080 番を、コンテナの 3000 番につなぐ", "コンテナの 8080 番をホストの 3000 番につなぐ", "8080〜3000 番を全部開ける", "3000 番を 8080 秒開ける"],
      "左がホスト側、右がコンテナ側。"),
    Q("api コンテナから DB へ接続するときのホスト名は？", ["db（同じネットワークのコンテナ名）", "localhost", "127.0.0.1", "host.docker.internal"],
      "コンテナの中の localhost は、そのコンテナ自身を指す。"),
    Q("DB コンテナを <code>docker rm</code> して作り直した。データは？", ["名前付きボリュームに入れていれば残る", "必ず消える", "イメージに保存されている", "自動でバックアップから戻る"],
      "コンテナの中に直接書いたデータは、コンテナと一緒に消える。"),
  ])

L(id=5, title="docker compose で開発環境", goal="API・DB・Redis を 1 コマンドで",
  points=[
    "<code>compose.yaml</code> に複数のコンテナ（<b>サービス</b>）をまとめて書き、<code>docker compose up</code> で全部起動する。ローカル開発や結合テストの定番。",
    "サービス名がそのままホスト名になる（<code>db:5432</code>）。ネットワークは自動で作られる。",
    "<code>depends_on</code> に <code>condition: service_healthy</code> を付けると、DB の healthcheck が通ってから API を起動する。",
    "<code>docker compose down</code> で停止と削除、<code>down -v</code> にすると<b>ボリュームも消える</b>（DB のデータが消える）。"
  ],
  lang="yaml",
  verify="compose",
  code=r'''# compose.yaml
services:
  api:
    build: .
    ports:
      - "3000:3000"
    environment:
      DATABASE_URL: postgres://app:secret@db:5432/app
      REDIS_URL: redis://redis:6379
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_started

  db:
    image: postgres:17
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: app
    volumes:
      - db-data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app"]
      interval: 5s
      retries: 10

  redis:
    image: redis:8

volumes:
  db-data:''',
  quiz=[
    Q("api から Redis に接続する URL のホスト名は？", ["redis", "localhost", "redis.local", "0.0.0.0"],
      "compose のサービス名がそのまま DNS の名前になる。"),
    Q("<code>condition: service_healthy</code> の効果は？", ["db の healthcheck が成功するまで api の起動を待つ", "db が落ちたら api も止める", "db を自動で再起動する", "ヘルスチェックを省く"],
      "ただ起動しただけ（service_started）だと、DB がまだ接続を受け付けていないことがある。"),
    Q("<code>docker compose down -v</code> を実行すると？", ["コンテナに加えて名前付きボリューム（DB のデータ）も削除される", "ボリュームだけ残る", "イメージも削除される", "何も消えない"],
      "データを残したいなら -v を付けない。"),
  ])

L(id=6, title="イメージを小さく・安全に", goal="ベースイメージ・non-root・秘密情報・スキャン",
  points=[
    "ベースイメージ：<code>-slim</code>（Debian の最小構成）、<code>alpine</code>（とても小さいが musl なので一部のネイティブモジュールで問題が出る）、<b>distroless</b>（シェルもパッケージマネージャもない。攻撃面が最小）。",
    "<b>root で動かさない</b>（<code>USER node</code> / <code>USER nonroot</code>）。乗っ取られたときの被害を小さくする。",
    "秘密情報を <code>ARG</code> や <code>COPY</code> で入れると、後の命令で消しても<b>前のレイヤーに残る</b>。ビルド時に必要なら BuildKit の <code>RUN --mount=type=secret</code> を使う。",
    "イメージの<b>脆弱性スキャン</b>（Trivy・ECR のスキャン・Docker Scout）を CI に入れ、重大なものがあればデプロイを止める。"
  ],
  lang="dockerfile",
  verify="dockerfile",
  code=r'''FROM node:22-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
# プライベートな npm の認証は secret で渡す（レイヤーに残らない）
RUN --mount=type=secret,id=npmrc,target=/root/.npmrc npm ci
COPY . .
RUN npm run build && npm prune --omit=dev

FROM gcr.io/distroless/nodejs22-debian12
WORKDIR /app
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
USER nonroot
# distroless の nodejs イメージは ENTRYPOINT が node
CMD ["dist/server.js"]''',
  quiz=[
    Q("<code>COPY .npmrc .</code> → <code>RUN npm ci</code> → <code>RUN rm .npmrc</code> とした。トークンは？", ["COPY したレイヤーに残っていて、イメージから取り出せる", "完全に消える", "暗号化される", "ビルドに失敗する"],
      "レイヤーは積み重ね。後で消しても前のレイヤーには残る。"),
    Q("distroless のイメージで <code>docker exec -it c sh</code> すると？", ["sh が入っていないので失敗する", "シェルに入れる", "自動で bash になる", "root で入れる"],
      "デバッグ用には :debug タグ（busybox 入り）や、エフェメラルコンテナ（kubectl debug）を使う。"),
    Q("alpine を使うときの注意点は？", ["libc が musl なので、ネイティブモジュールなどで動かないことがある", "Node が動かない", "サイズが大きい", "root でしか動かない"],
      "迷ったら -slim から始めるのが無難。"),
  ])

# ───────────────────────── Kubernetes ─────────────────────────
L(id=7, title="なぜ Kubernetes か", goal="オーケストレーションと宣言的な管理",
  points=[
    "コンテナが何十個・サーバーが何台にもなると、配置・再起動・スケール・更新・サービスの発見を人手ではできない。これを自動でやるのが<b>オーケストレーター</b>で、その事実上の標準が <b>Kubernetes</b>（k8s）。",
    "<b>宣言的</b>：「レプリカ 3 つで動いていてほしい」と YAML で<b>あるべき状態</b>を書くと、コントローラーが実際の状態をそこへ近づけ続ける（<b>reconcile</b>）。",
    "AWS では <b>EKS</b>（マネージドな Kubernetes）。AWS だけで完結し、シンプルさを取るなら <b>ECS</b> という選択肢もある（前のタブの ECS デプロイ）。",
    "操作は <code>kubectl</code>。YAML を <code>kubectl apply -f</code> で登録するのが基本。"
  ],
  lang="sh",
  code=r'''kubectl get nodes                       # クラスタのサーバー一覧
kubectl apply -f deployment.yaml        # あるべき状態を登録・更新
kubectl get pods -o wide                # Pod の一覧（どのノードにいるか）
kubectl describe pod api-7d9f8-abcde    # 詳しい状態とイベント
kubectl logs -f deploy/api              # ログ
kubectl delete pod api-7d9f8-abcde      # Pod を消す → すぐ作り直される''',
  quiz=[
    Q("Deployment（レプリカ 3）の Pod を 1 つ手で削除すると？", ["コントローラーが気づいて、新しい Pod を 1 つ作る", "2 つに減ったまま", "全部の Pod が消える", "エラーになる"],
      "あるべき状態（3 つ）に戻そうとし続けるのが Kubernetes。"),
    Q("「宣言的」な管理とは？", ["あるべき状態を書き、そこへの近づけ方はシステムに任せる", "コマンドを順番に実行する", "設定をコードに書かない", "毎回手でサーバーに入って直す"],
      "手順（命令的）ではなく、ゴール（宣言的）を書く。"),
    Q("AWS だけで使い、運用をできるだけシンプルにしたい。小さなチームなら？", ["ECS も有力（Kubernetes の知識が要らない）", "必ず EKS", "EC2 に直接 SSH してデプロイ", "どれも同じ"],
      "Kubernetes はエコシステムが大きく他クラウドでも使えるが、学ぶことも多い。"),
  ])

L(id=8, title="クラスタの構成", goal="コントロールプレーンとノード",
  points=[
    "<b>コントロールプレーン</b>（頭脳）：<code>kube-apiserver</code>（すべての操作の窓口）、<code>etcd</code>（クラスタの状態を保存する KV ストア）、<code>scheduler</code>（Pod をどのノードに置くか決める）、<code>controller-manager</code>（あるべき状態へ近づける）。",
    "<b>ノード</b>（作業者）：<code>kubelet</code>（Pod を起動・監視する）、<code>kube-proxy</code>（Service の通信の振り分け）、コンテナランタイム（containerd）。",
    "<code>kubectl</code> は API サーバーと話すだけ。接続先や認証は <b>kubeconfig</b>（<code>~/.kube/config</code>）に書かれている。",
    "EKS では、コントロールプレーンは AWS が管理する。ノードは EC2（マネージドノードグループ / Karpenter）か Fargate。"
  ],
  lang="sh",
  code=r'''# EKS のクラスタに kubectl をつなぐ（kubeconfig を作る）
aws eks update-kubeconfig --name prod --region ap-northeast-1

kubectl config get-contexts     # 接続先の一覧（本番と検証を間違えないように！）
kubectl config use-context arn:aws:eks:ap-northeast-1:123456789012:cluster/staging
kubectl get --raw /readyz       # API サーバーの状態''',
  quiz=[
    Q("クラスタの状態（どんな Deployment があるか等）を保存しているのは？", ["etcd", "kubelet", "kube-proxy", "コンテナランタイム"],
      "etcd が壊れるとクラスタの記憶がなくなる。マネージドサービスでは AWS などが管理する。"),
    Q("新しい Pod をどのノードで動かすか決めるのは？", ["scheduler", "kubelet", "etcd", "kubectl"],
      "CPU やメモリの空き、条件（nodeSelector など）を見て決める。"),
    Q("<code>kubectl config get-contexts</code> をこまめに確認する理由は？", ["本番クラスタに間違ってコマンドを打つ事故を防ぐため", "速くなるから", "必須の手順だから", "ログを見るため"],
      "シェルのプロンプトに今のコンテキストを表示する人も多い。"),
  ])

L(id=9, title="Pod", goal="Kubernetes の最小単位",
  points=[
    "<b>Pod</b> は 1 つ以上のコンテナのまとまり。同じ Pod のコンテナは<b>ネットワーク（localhost）とボリュームを共有</b>する。",
    "Pod は使い捨て。IP は作り直すたびに変わり、ノードが落ちれば消える。だから普通は Pod を直接作らず、<b>Deployment</b> に作らせる（次の回）。",
    "メインのコンテナを助ける小さなコンテナを同じ Pod に入れるのが<b>サイドカー</b>（ログ送信・プロキシなど）。",
    "<code>metadata.labels</code> は Pod に付ける名札。Service や Deployment はラベルで Pod を選ぶ。"
  ],
  lang="yaml",
  verify="k8s",
  code=r'''apiVersion: v1
kind: Pod
metadata:
  name: api
  labels:
    app: api
spec:
  containers:
    - name: api
      image: 123456789012.dkr.ecr.ap-northeast-1.amazonaws.com/todo-api:3f2a1c9
      ports:
        - containerPort: 3000
      env:
        - name: NODE_ENV
          value: production''',
  quiz=[
    Q("同じ Pod の中のコンテナ同士は、どうやって通信する？", ["localhost で通信できる", "Pod の名前で通信する", "通信できない", "必ず Service を通す"],
      "ネットワークの名前空間を共有しているので、同じマシンのプロセスのように見える。"),
    Q("Pod の IP アドレスは？", ["作り直すたびに変わるので、直接使わない（Service を使う）", "ずっと変わらない", "ノードの IP と同じ", "必ず 127.0.0.1"],
      "安定した入口を作るのが Service の役目。"),
    Q("このマニフェストは？", ["スキーマ違反（containers は配列で、image は文字列）", "正しい", "警告だけ", "Pod ではなく Deployment になる"],
      "YAML のインデントや配列（- ）の書き忘れは、よくあるミス。<code>kubectl apply --dry-run=server</code> や検証ツールで事前に見つける。",
      code="apiVersion: v1\nkind: Pod\nmetadata:\n  name: api\nspec:\n  containers:\n    name: api\n    image: 1", check="k8s-err"),
  ])

L(id=10, title="Deployment とローリングアップデート", goal="レプリカ数・更新・ロールバック",
  points=[
    "<b>Deployment</b> は「このテンプレートの Pod を N 個」を管理する。内部で ReplicaSet を作り、数を保つ。",
    "<code>spec.selector.matchLabels</code> と <code>template.metadata.labels</code> は<b>一致させる</b>（どの Pod が自分のものか判断するため）。",
    "イメージを変えて apply すると<b>ローリングアップデート</b>：新しい Pod を少しずつ増やし、古い Pod を減らす。<code>maxSurge</code>（一時的に増やせる数）と <code>maxUnavailable</code>（減ってよい数）で速さを調整。",
    "<code>kubectl rollout status</code> で進み具合、<code>kubectl rollout undo</code> で前のバージョンに戻せる。"
  ],
  lang="yaml",
  verify="k8s",
  code=r'''apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: api
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0   # 常に 3 つ以上が動いている
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
        - name: api
          image: 123456789012.dkr.ecr.ap-northeast-1.amazonaws.com/todo-api:3f2a1c9
          ports:
            - containerPort: 3000''',
  quiz=[
    Q("<code>maxSurge: 1, maxUnavailable: 0</code>（replicas 3）での更新の進み方は？", ["新しい Pod を 1 つ増やして準備できたら、古いのを 1 つ減らす、をくり返す", "全部止めてから全部作り直す", "古いのを先に 1 つ減らす", "6 つ同時に動かす"],
      "利用できる Pod が 3 つを下回らないので、無停止で更新できる。"),
    Q("新しいバージョンで問題が出た。すぐ前の状態に戻すコマンドは？", ["kubectl rollout undo deployment/api", "kubectl delete deployment api", "kubectl restart", "kubectl rollback --all"],
      "ただし GitOps（後の回）の場合は、Git を戻すのが正しい手順。"),
    Q("selector の <code>app: api</code> と、template のラベル <code>app: web</code> が違うと？", ["API サーバーが Deployment の作成を拒否する", "動くがスケールしない", "自動で直される", "警告だけ"],
      "自分が作る Pod を自分で選べないことになるため、エラーになる。"),
  ])

L(id=11, title="Service と Ingress", goal="Pod に安定した入口を作る",
  points=[
    "<b>Service</b> はラベルで選んだ Pod たちへの<b>安定した入口</b>（仮想 IP と DNS 名）。<code>http://api</code>（同じ Namespace）や <code>api.default.svc.cluster.local</code> で届く。",
    "種類：<code>ClusterIP</code>（クラスタ内だけ、デフォルト）、<code>NodePort</code>、<code>LoadBalancer</code>（クラウドのロードバランサーを作る）。",
    "<b>Ingress</b> は HTTP の入口。ホスト名やパスで Service に振り分け、TLS も終端する。動かすには <b>Ingress コントローラー</b>が必要（AWS なら AWS Load Balancer Controller → ALB）。",
    "後継として、より表現力のある <b>Gateway API</b> も広まりつつある。"
  ],
  lang="yaml",
  verify="k8s",
  code=r'''apiVersion: v1
kind: Service
metadata:
  name: api
spec:
  selector:
    app: api
  ports:
    - port: 80
      targetPort: 3000
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: api
  annotations:
    alb.ingress.kubernetes.io/scheme: internet-facing
    alb.ingress.kubernetes.io/target-type: ip
spec:
  ingressClassName: alb
  rules:
    - host: api.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: api
                port:
                  number: 80''',
  quiz=[
    Q("同じ Namespace の別の Pod から、この Service に HTTP でアクセスする URL は？", ["http://api（ポート 80）", "http://api:3000", "http://localhost", "Pod の IP を直接"],
      "Service の port 80 で受けて、Pod の targetPort 3000 に転送される。"),
    Q("Ingress のマニフェストだけ apply して、Ingress コントローラーがいないと？", ["何も起きない（ロードバランサーは作られない）", "自動で ALB ができる", "エラーで拒否される", "NodePort になる"],
      "Ingress は「設定」。それを読んで実際に動くのはコントローラー。"),
    Q("Service が送り先の Pod を選ぶ方法は？", ["selector のラベルに一致する Pod", "Pod の名前", "Pod の IP の一覧を書く", "Deployment の名前"],
      "ラベルが合わないと、Service はあっても送り先が 0 になる（よくあるミス）。"),
  ])

L(id=12, title="ConfigMap と Secret", goal="設定と秘密情報をイメージの外に",
  points=[
    "<b>ConfigMap</b> は設定値、<b>Secret</b> は秘密情報を入れる。環境変数（<code>envFrom</code> / <code>secretKeyRef</code>）やファイルとして Pod に渡す。",
    "Secret の値は <b>base64 でエンコードしただけで、暗号化ではない</b>。etcd の暗号化を有効にし、RBAC で読める人を絞る。",
    "現場では、AWS Secrets Manager などの値を <b>External Secrets Operator</b> で Secret に同期することが多い（Git に秘密を置かない）。",
    "環境変数で渡した ConfigMap を変えても、<b>動いている Pod には反映されない</b>。再起動（<code>kubectl rollout restart</code>）が必要。"
  ],
  lang="yaml",
  verify="k8s",
  code=r'''apiVersion: v1
kind: ConfigMap
metadata:
  name: api-config
data:
  LOG_LEVEL: info
  FEATURE_NEW_CHECKOUT: "false"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
        - name: api
          image: todo-api:3f2a1c9
          envFrom:
            - configMapRef:
                name: api-config
          env:
            - name: DATABASE_URL
              valueFrom:
                secretKeyRef:
                  name: api-secrets
                  key: database-url''',
  quiz=[
    Q("Secret の値の <code>cGFzc3dvcmQ=</code> は？", ["base64 なので誰でも元に戻せる（暗号化ではない）", "強力に暗号化されている", "ハッシュなので戻せない", "ランダムな ID"],
      "<code>echo cGFzc3dvcmQ= | base64 -d</code> で \"password\" に戻る。"),
    Q("ConfigMap の LOG_LEVEL を debug に変えて apply した。動いている Pod は？", ["環境変数は変わらない（再起動が必要）", "すぐ debug になる", "自動で再起動される", "エラーになる"],
      "ファイルとしてマウントした場合は、しばらくすると中身が更新される（アプリが読み直す必要あり）。"),
    Q("秘密情報を Git で管理したいときの一般的な方法は？", ["秘密の本体は Secrets Manager などに置き、External Secrets Operator で同期する", "Secret の YAML をそのままコミット", "ConfigMap に入れる", "イメージに焼き込む"],
      "Sealed Secrets や SOPS で暗号化してコミットする方法もある。"),
  ])

L(id=13, title="Probe とリソース", goal="生存確認と CPU・メモリの予約",
  points=[
    "<b>readinessProbe</b>：失敗すると Service の送り先から外す（再起動はしない）。起動直後や一時的な過負荷のときに使う。",
    "<b>livenessProbe</b>：失敗が続くとコンテナを<b>再起動</b>する。固まったプロセスを直すため。DB など外部の状態を見ると、DB 障害で全部が再起動ループになるので注意。<b>startupProbe</b> は起動が遅いアプリ用。",
    "<code>resources.requests</code>：スケジューラーが配置に使う「予約」。<code>limits</code>：上限。CPU は超えると<b>絞られる</b>（遅くなる）、メモリは超えると <b>OOMKilled</b>（強制終了）。",
    "requests を書かないと、ノードに詰め込みすぎたり、オートスケールが働かなかったりする。"
  ],
  lang="yaml",
  verify="k8s",
  code=r'''apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      terminationGracePeriodSeconds: 30
      containers:
        - name: api
          image: todo-api:3f2a1c9
          ports:
            - containerPort: 3000
          readinessProbe:
            httpGet:
              path: /health
              port: 3000
            periodSeconds: 5
          livenessProbe:
            httpGet:
              path: /health
              port: 3000
            periodSeconds: 10
            failureThreshold: 3
          resources:
            requests:
              cpu: 250m
              memory: 256Mi
            limits:
              memory: 512Mi''',
  quiz=[
    Q("コンテナがメモリの limits（512Mi）を超えると？", ["OOMKilled で強制終了され、再起動される", "遅くなるだけ", "ディスクに書き出される", "警告が出るだけ"],
      "CPU は超えても絞られるだけだが、メモリは強制終了。Node なら --max-old-space-size も合わせる。"),
    Q("readinessProbe が失敗し続けると？", ["Service の送り先から外れる（再起動はされない）", "コンテナが再起動される", "Pod が削除される", "ノードが落ちる"],
      "再起動するのは livenessProbe。"),
    Q("livenessProbe で DB への接続まで確かめると、DB が落ちたときに？", ["全 Pod が一斉に再起動をくり返し、障害が広がる", "正しく復旧する", "何も起きない", "DB が自動で直る"],
      "liveness は「プロセス自身が生きているか」だけを見る。依存先の確認は readiness で。"),
  ])

L(id=14, title="オートスケール（HPA）", goal="負荷に合わせて Pod とノードを増減",
  points=[
    "<b>HorizontalPodAutoscaler</b>（HPA）は、CPU 使用率などを見て Deployment の Pod 数を自動で増減する。",
    "使用率は <b>requests に対する割合</b>で計算される。requests がないと HPA は働かない。メトリクスの取得には metrics-server が必要。",
    "Pod を増やしてもノードが足りなければ Pending になる。ノードを自動で増やすのは <b>Cluster Autoscaler</b> や <b>Karpenter</b>（AWS で人気）。",
    "減らしすぎないように <code>minReplicas</code> は 2 以上（1 台だとそれが落ちたら全停止）。"
  ],
  lang="yaml",
  verify="k8s",
  code=r'''apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api
  minReplicas: 2
  maxReplicas: 20
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70''',
  quiz=[
    Q("requests.cpu が 250m で、実際に 200m 使っている Pod の CPU 使用率は？", ["80%", "20%", "50%", "200%"],
      "200 ÷ 250 = 0.8。目標 70% を超えているので増やす方向に動く。"),
    Q("HPA が Pod を増やしたが、Pending のまま動かない。原因として多いのは？", ["ノードの空きが足りない（ノードのオートスケールが必要）", "HPA の設定ミス", "イメージが大きい", "Service がない"],
      "Karpenter や Cluster Autoscaler が新しいノードを足す。"),
    Q("<code>minReplicas: 1</code> の問題は？", ["その 1 つが落ちたり更新中だったりすると、サービスが止まる", "コストが上がる", "HPA が動かない", "問題ない"],
      "本番は 2 以上、できれば複数のアベイラビリティゾーンに分散させる。"),
  ])

L(id=15, title="Namespace と RBAC", goal="分ける・権限を絞る",
  points=[
    "<b>Namespace</b> はクラスタの中の区画。チームや環境（staging / production）ごとに分ける。リソース名は Namespace の中で一意。",
    "<b>RBAC</b>：<code>Role</code>（何をしてよいか）を <code>RoleBinding</code> で人や ServiceAccount に結びつける。クラスタ全体なら ClusterRole / ClusterRoleBinding。",
    "Pod は <b>ServiceAccount</b> の権限で API を呼ぶ。必要なものだけ与える（最小権限）。",
    "Pod から AWS（S3 など）を使うときは、アクセスキーを置かずに <b>EKS Pod Identity</b>（または IRSA）で IAM ロールを ServiceAccount に結びつける。"
  ],
  lang="yaml",
  verify="k8s",
  code=r'''apiVersion: v1
kind: Namespace
metadata:
  name: staging
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: read-pods
  namespace: staging
rules:
  - apiGroups: [""]
    resources: ["pods", "pods/log"]
    verbs: ["get", "list", "watch"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: devs-read-pods
  namespace: staging
subjects:
  - kind: Group
    name: developers
    apiGroup: rbac.authorization.k8s.io
roleRef:
  kind: Role
  name: read-pods
  apiGroup: rbac.authorization.k8s.io''',
  quiz=[
    Q("この Role を持つ developers は、staging の Pod を削除できる？", ["できない（get・list・watch だけ）", "できる", "production ならできる", "ログが見られない"],
      "verbs に delete がない。"),
    Q("Pod から S3 を読むとき、おすすめの方法は？", ["EKS Pod Identity（または IRSA）で ServiceAccount に IAM ロールを結びつける", "アクセスキーを Secret に入れる", "ノードの IAM ロールに全権限を付ける", "S3 を公開する"],
      "一時的な認証情報が自動で配られ、Pod ごとに権限を分けられる。"),
    Q("同じ名前の Deployment「api」を staging と production の両方に作れる？", ["作れる（Namespace が違えば別物）", "作れない", "名前に -staging が必須", "クラスタを分ける必要がある"],
      "kubectl では <code>-n staging</code> のように Namespace を指定する。"),
  ])

L(id=16, title="Helm と Kustomize", goal="マニフェストを環境ごとに管理する",
  points=[
    "同じアプリを staging と production で少しだけ変えて出したい。YAML のコピペは管理できなくなる。",
    "<b>Kustomize</b>：共通の <code>base</code> に、環境ごとの <code>overlays</code> で差分（レプリカ数・イメージのタグなど）を重ねる。<code>kubectl apply -k</code> で使え、テンプレート言語がない。",
    "<b>Helm</b>：テンプレート + <code>values.yaml</code> をまとめた<b>チャート</b>。他人が作ったソフト（cert-manager、Prometheus など）を入れるのによく使う。リリースの履歴とロールバックもある。",
    "よくある組み合わせ：自社アプリは Kustomize、外部のソフトは Helm。"
  ],
  lang="yaml",
  verify="yaml",
  code=r'''# overlays/production/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: production
resources:
  - ../../base          # base/deployment.yaml, base/service.yaml
images:
  - name: todo-api
    newName: 123456789012.dkr.ecr.ap-northeast-1.amazonaws.com/todo-api
    newTag: 3f2a1c9
replicas:
  - name: api
    count: 5

# 使い方
#   kubectl kustomize overlays/production   # できあがる YAML を確認
#   kubectl apply -k overlays/production    # 適用
#   helm install cert-manager jetstack/cert-manager -n cert-manager --create-namespace''',
  quiz=[
    Q("Kustomize の overlays の役割は？", ["base に環境ごとの差分を重ねる", "テンプレートの変数を埋める", "クラスタを作る", "イメージをビルドする"],
      "base は共通、overlays は「production ではレプリカ 5」のような差分だけを書く。"),
    Q("外部のソフト（cert-manager など）をクラスタに入れるとき、よく使うのは？", ["Helm チャート", "Dockerfile", "Terraform だけ", "手書きの YAML"],
      "作者が提供するチャートに、自分の values.yaml を渡して入れる。"),
    Q("apply する前に、できあがる YAML を確認するコマンドは？", ["kubectl kustomize（Helm なら helm template）", "kubectl get", "kubectl logs", "docker build"],
      "CI でこの出力を検証ツールにかけると、ミスを事前に見つけられる。"),
  ])

# ───────────────────────── CI/CD ─────────────────────────
L(id=17, title="CI パイプラインの設計", goal="速く・確実にフィードバックする",
  points=[
    "流れの基本：<b>lint → 型チェック → テスト → ビルド</b>。速く終わるものを先に置き、失敗したらすぐ知らせる。",
    "依存の<b>キャッシュ</b>（setup-node の <code>cache: npm</code>）、ジョブの<b>並列化</b>、<b>matrix</b>（複数の Node バージョンで同時にテスト）で速くする。",
    "<code>concurrency</code> で、同じブランチに新しい push が来たら古い実行をキャンセルする（無駄な待ちと費用を減らす）。",
    "CI が遅いと誰も待たなくなる。目安は 10 分以内。遅いテストは分割して並列に。"
  ],
  lang="yaml",
  verify="actions",
  code=r'''name: ci
on:
  pull_request:
  push:
    branches: [main]

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version-file: .nvmrc
          cache: npm
      - run: npm ci
      - run: npm run lint
      - run: npm run typecheck

  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        node: [22, 24]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: ${{ matrix.node }}
          cache: npm
      - run: npm ci
      - run: npm test''',
  quiz=[
    Q("<code>concurrency</code> と <code>cancel-in-progress: true</code> の効果は？", ["同じブランチに新しい push が来たら、古い実行を止める", "全部のジョブを同時に実行する", "失敗したら再実行する", "本番デプロイを止める"],
      "PR に何度も push するときの無駄がなくなる。"),
    Q("<code>matrix: node: [22, 24]</code> の test ジョブは？", ["Node 22 と 24 の 2 つのジョブが並列に動く", "22 → 24 の順に1つのジョブで動く", "24 だけ動く", "エラーになる"],
      "ライブラリを作るときや、Node のバージョンを上げる前の確認に便利。"),
    Q("check と test の2つのジョブは、この設定ではどう動く？", ["並列に動く（needs がないため）", "check の後に test", "test の後に check", "どちらか一方だけ"],
      "順番を付けたいときは <code>needs: check</code> を書く。"),
  ])

L(id=18, title="イメージのビルドとタグ戦略", goal="どのコードが動いているか分かるようにする",
  points=[
    "CI でイメージをビルドしてレジストリ（Amazon ECR・GitHub Container Registry）に push する。<code>docker/build-push-action</code> と <b>GitHub Actions のキャッシュ</b>（<code>type=gha</code>）で速くできる。",
    "タグは<b>コミット ID</b>（<code>:3f2a1c9</code>）を基本にし、リリース時は <code>:v1.3.0</code> も付ける。<code>latest</code> は「今どれが動いているか」が分からなくなるので本番では使わない。",
    "ECR では<b>タグの上書き禁止（immutable）</b>を有効にすると、同じタグで別のイメージを push する事故を防げる。",
    "AWS の Graviton（ARM）で動かすなら、<code>platforms: linux/arm64</code> でビルドする（安くて速いことが多い）。"
  ],
  lang="yaml",
  verify="actions",
  code=r'''name: build
on:
  push:
    branches: [main]

jobs:
  image:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        with:
          context: .
          push: true
          platforms: linux/arm64
          tags: ghcr.io/${{ github.repository }}:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max''',
  quiz=[
    Q("本番のイメージに <code>latest</code> タグを使う問題は？", ["どのバージョンが動いているか分からず、ロールバックも難しい", "遅い", "push できない", "問題ない"],
      "コミット ID のタグなら、Git の履歴とそのまま対応する。"),
    Q("ECR の「タグの上書き禁止（immutable）」の効果は？", ["同じタグに別のイメージを push できなくなる", "イメージが削除できなくなる", "pull できなくなる", "タグが自動で付く"],
      "「v1.3.0 の中身がいつの間にか変わっていた」を防ぐ。"),
    Q("<code>cache-from: type=gha</code> は何をキャッシュする？", ["Docker のビルドレイヤー（次回のビルドが速くなる）", "npm のパッケージだけ", "テスト結果", "イメージそのものを本番に"],
      "CI のマシンは毎回新しいので、キャッシュを外に保存しておく必要がある。"),
  ])

L(id=19, title="環境とシークレット", goal="GitHub Environments・OIDC・最小権限",
  points=[
    "<b>GitHub Environments</b>（staging / production）ごとにシークレットと保護ルールを分ける。production は「承認者が OK するまでデプロイしない」にできる。",
    "AWS への認証は <b>OIDC</b>：GitHub が発行する一時トークンで IAM ロールを引き受ける。長期のアクセスキーを保存しない。",
    "IAM ロールの信頼ポリシーで、<b>どのリポジトリ・どのブランチ（または Environment）から</b>なら使えるかを <code>sub</code> で絞る。",
    "ロールの権限は、ECR への push と ECS / EKS の更新など、デプロイに必要なものだけ（最小権限）。"
  ],
  lang="json",
  verify="json",
  code=r'''{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:Itera-1601/todo-api:environment:production"
        }
      }
    }
  ]
}''',
  quiz=[
    Q("この信頼ポリシーで、ロールを使えるのは？", ["Itera-1601/todo-api リポジトリの production Environment のジョブだけ", "GitHub の全リポジトリ", "このリポジトリの全ブランチ", "AWS の全ユーザー"],
      "<code>sub</code> を絞らないと、他人のリポジトリからでもロールを使われる危険がある。"),
    Q("production の Environment に「Required reviewers」を設定すると？", ["承認者が承認するまで、その環境へのデプロイジョブが待つ", "コードレビューが不要になる", "テストがスキップされる", "誰でもデプロイできる"],
      "本番へのデプロイに人の確認を挟める。"),
    Q("OIDC がアクセスキーより安全な理由は？", ["保存する長期の秘密がなく、毎回短時間だけ有効な認証情報を使うから", "暗号が強いから", "無料だから", "速いから"],
      "キーの漏えいやローテーション忘れがなくなる。"),
  ])

L(id=20, title="デプロイ戦略", goal="ローリング・ブルーグリーン・カナリア",
  points=[
    "<b>ローリング</b>：少しずつ入れ替える。Kubernetes の標準。シンプルだが、途中は新旧が混ざる。",
    "<b>ブルーグリーン</b>：新しい環境（グリーン）を丸ごと用意し、確認してから一気に切り替える。戻すのも一瞬だが、一時的に 2 倍の資源が要る。",
    "<b>カナリア</b>：まず 5% のトラフィックだけ新バージョンへ。エラー率や遅延を見て、問題なければ 25% → 100% と増やす。Argo Rollouts や ALB の重み付けで実現する。",
    "どの戦略でも<b>新旧が同時に動く瞬間</b>がある。API や DB の変更は、両方のバージョンで動くようにしておく（後の回）。"
  ],
  lang="yaml",
  verify="yaml",
  code=r'''# Argo Rollouts によるカナリア（Deployment の代わりに Rollout を使う）
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: api
spec:
  replicas: 10
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
        - name: api
          image: todo-api:4b8e0d2
  strategy:
    canary:
      steps:
        - setWeight: 5
        - pause: { duration: 10m }   # この間にエラー率などを確認
        - setWeight: 25
        - pause: { duration: 10m }
        - setWeight: 100''',
  quiz=[
    Q("新バージョンにまず 5% のユーザーだけを流す戦略は？", ["カナリア", "ブルーグリーン", "ローリング", "リクリエイト"],
      "炭鉱のカナリアのように、少数で異常を早く見つける。"),
    Q("ブルーグリーンの短所は？", ["切り替えの間、本番 2 つ分の資源が必要", "戻すのが遅い", "ダウンタイムが長い", "ロードバランサーが使えない"],
      "代わりに、切り替えも戻すのも一瞬。"),
    Q("どの戦略でも気をつけることは？", ["新旧のバージョンが同時に動く時間があるので、互換性を保つ", "必ず夜中にデプロイする", "DB を毎回作り直す", "特にない"],
      "API のレスポンスの形や DB のスキーマを、いきなり変えない。"),
  ])

L(id=21, title="GitOps と Argo CD", goal="Git を「本番のあるべき姿」にする",
  points=[
    "<b>GitOps</b>：クラスタのあるべき状態（マニフェスト）を Git で管理し、クラスタ内のエージェントがそれに<b>合わせ続ける</b>。代表は <b>Argo CD</b>（Flux も）。",
    "CI は「イメージをビルドして、設定リポジトリのタグを書き換えるコミット（PR）を作る」まで。クラスタへの反映は Argo CD が<b>引っ張ってくる</b>（pull 型）。CI にクラスタの権限を渡さなくてよい。",
    "誰かが kubectl で手で変えても、Git との差分（ドリフト）を検知して元に戻せる（<code>selfHeal</code>）。",
    "変更履歴 = Git の履歴。ロールバックは<b>コミットを revert</b> するだけ。"
  ],
  lang="yaml",
  verify="yaml",
  code=r'''apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: todo-api-production
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/Itera-1601/todo-api-config
    targetRevision: main
    path: overlays/production
  destination:
    server: https://kubernetes.default.svc
    namespace: production
  syncPolicy:
    automated:
      prune: true      # Git から消したリソースはクラスタからも消す
      selfHeal: true   # 手で変えられたら Git の状態に戻す''',
  quiz=[
    Q("GitOps で本番を前のバージョンに戻す正しい方法は？", ["設定リポジトリのコミットを revert する", "kubectl rollout undo を実行する", "Pod を全部消す", "Argo CD を止める"],
      "kubectl で戻しても、selfHeal で Git の状態（新しい方）に戻されてしまう。"),
    Q("GitOps で CI に本番クラスタの権限が要らないのはなぜ？", ["クラスタ内の Argo CD が Git を見に行って自分で反映する（pull 型）から", "CI が速いから", "Kubernetes が権限を自動で与えるから", "本番には何もデプロイしないから"],
      "攻撃者が CI を乗っ取っても、直接クラスタを触れない。"),
    Q("<code>prune: true</code> の意味は？", ["Git から削除したリソースを、クラスタからも削除する", "古いイメージを削除する", "ログを消す", "Namespace を作る"],
      "付けないと、Git から消しても古いリソースがクラスタに残り続ける。"),
  ])

L(id=22, title="DB マイグレーションとデプロイの順番", goal="expand / contract で無停止に",
  points=[
    "デプロイ中は新旧のアプリが同時に動くので、DB の変更は<b>両方のバージョンで動く</b>形にする。",
    "<b>expand / contract</b>：① 列を<b>足す</b>（expand、古いアプリは無視するだけ）→ ② 新しいアプリをデプロイ → ③ データを移す → ④ 古い列を使わなくなってから<b>消す</b>（contract、別のリリースで）。",
    "マイグレーションは、アプリの更新の<b>前に</b>1回だけ流す。Kubernetes なら Job（または Argo CD の PreSync フック）、ECS なら単発のタスク。",
    "列の名前変更や削除を 1 回のリリースでやると、古いアプリが即エラーになる。DB のロールバックは難しいので、<b>前に進めて直す</b>前提で計画する。"
  ],
  lang="yaml",
  verify="k8s",
  code=r'''apiVersion: batch/v1
kind: Job
metadata:
  name: migrate-4b8e0d2
spec:
  backoffLimit: 0          # 失敗したら再試行せず、人が確認する
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: migrate
          image: todo-api:4b8e0d2
          command: ["node", "dist/migrate.js"]
          env:
            - name: DATABASE_URL
              valueFrom:
                secretKeyRef:
                  name: api-secrets
                  key: database-url''',
  quiz=[
    Q("users.name を full_name に変えたい。無停止で安全な最初の一手は？", ["full_name 列を追加し、アプリは両方に書き込む", "ALTER TABLE で name を full_name にリネームする", "name を削除する", "アプリを止めてから変える"],
      "古い列の削除は、すべてのアプリが新しい列を使うようになってから、別のリリースで。"),
    Q("マイグレーションを流すタイミングは？", ["新しいアプリをデプロイする前に、1回だけ", "各 Pod の起動時に毎回", "デプロイが終わった翌日", "いつでもよい"],
      "Pod の起動時に流すと、レプリカの数だけ同時に走って衝突することがある。"),
    Q("DB の変更でトラブルが出たときの基本方針は？", ["ロールバックより、前に進めて直す（roll forward）方が安全なことが多い", "必ずバックアップから戻す", "DB を作り直す", "何もしない"],
      "データの変更は巻き戻しにくい。だから小さく、互換性を保って進める。"),
  ])

L(id=23, title="ロールバックとリリース管理", goal="壊れたときにすぐ戻せる仕組み",
  points=[
    "ロールバックは<b>事前に練習</b>しておく。いざというときに手順が分からないのが一番危ない。",
    "Kubernetes：<code>kubectl rollout undo</code>（GitOps なら revert）。ECS：前のタスク定義のリビジョンに戻す。どちらも「前のイメージのタグ」が分かっていればすぐ戻せる。",
    "<b>フィーチャーフラグ</b>を使うと、デプロイ（コードを出す）とリリース（機能を見せる）を分けられ、問題が出たらフラグを切るだけで済む。",
    "リリースの記録（いつ・何を・誰が）を残す。GitHub Releases、デプロイの通知（Slack）、変更履歴（CHANGELOG）。"
  ],
  lang="sh",
  code=r'''# Kubernetes：履歴を見て、前のリビジョンに戻す
kubectl rollout history deployment/api -n production
kubectl rollout undo deployment/api -n production --to-revision=41
kubectl rollout status deployment/api -n production

# ECS：前のタスク定義に戻す
aws ecs update-service --cluster prod --service todo-api \
  --task-definition todo-api:41

# GitOps：設定リポジトリのコミットを戻す
git revert 9c1e2f7 && git push''',
  quiz=[
    Q("フィーチャーフラグの利点は？", ["デプロイと機能の公開を分け、問題があればフラグを切るだけで止められる", "テストが不要になる", "デプロイが速くなる", "DB が不要になる"],
      "一部のユーザーにだけ公開する、といった使い方もできる。"),
    Q("ロールバックについて大事なことは？", ["手順を事前に練習し、すぐ実行できるようにしておく", "めったに使わないので準備は不要", "必ず DB も一緒に戻す", "本番では禁止"],
      "障害中は焦っている。手順書（ランブック）と練習が効く。"),
    Q("ECS で前のバージョンに戻すには？", ["サービスを前のタスク定義のリビジョンで更新する", "クラスタを作り直す", "イメージを削除する", "ALB を止める"],
      "タスク定義にイメージのタグが入っているので、前のリビジョン＝前のイメージ。"),
  ])

L(id=24, title="総まとめ：push から本番まで", goal="一連の流れを通しで読む",
  points=[
    "① PR を作る → CI（lint・型・テスト）② main にマージ → イメージをビルドしてコミット ID のタグで ECR へ push ③ 設定リポジトリのタグを更新する PR を自動で作る。",
    "④ 設定リポジトリの PR をマージ → Argo CD が検知 → PreSync の Job でマイグレーション → Deployment をローリング更新（readiness probe が通った Pod から流れる）。",
    "⑤ ダッシュボードとアラートでエラー率・遅延を確認。問題があれば設定リポジトリを revert。",
    "このワークフローは ② と ③ の部分。staging で自動、production は承認を挟むことが多い。"
  ],
  lang="yaml",
  verify="actions",
  code=r'''name: release
on:
  push:
    branches: [main]

jobs:
  build-and-bump:
    runs-on: ubuntu-latest
    environment: production
    permissions:
      id-token: write
      contents: read
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ secrets.AWS_DEPLOY_ROLE_ARN }}
          aws-region: ap-northeast-1
      - id: ecr
        uses: aws-actions/amazon-ecr-login@v2
      - uses: docker/build-push-action@v6
        with:
          push: true
          tags: ${{ steps.ecr.outputs.registry }}/todo-api:${{ github.sha }}
      - uses: actions/checkout@v4
        with:
          repository: Itera-1601/todo-api-config
          token: ${{ secrets.CONFIG_REPO_TOKEN }}
          path: config
      - name: Update image tag
        working-directory: config/overlays/production
        run: |
          kustomize edit set image todo-api=*:${{ github.sha }}
          git config user.name "release-bot"
          git config user.email "release-bot@users.noreply.github.com"
          git switch -c bump-${{ github.sha }}
          git commit -am "deploy todo-api ${{ github.sha }}"
          git push origin HEAD''',
  quiz=[
    Q("この流れで、クラスタに実際に反映するのは誰？", ["Argo CD（設定リポジトリの変更を検知して同期する）", "GitHub Actions が kubectl apply する", "開発者が手で apply する", "ECR"],
      "CI は設定リポジトリを書き換えるまで。"),
    Q("新しい Pod にトラフィックが流れ始めるのはいつ？", ["readinessProbe が成功してから", "コンテナが起動した瞬間", "マイグレーションの前", "全部の Pod が入れ替わってから"],
      "準備ができていない Pod にはリクエストが届かない。"),
    Q("production だけ承認を挟みたい。使う仕組みは？", ["GitHub Environments の Required reviewers（または設定リポジトリの PR レビュー）", "concurrency", "matrix", "cache"],
      "staging は自動、production は人の確認、が一般的。"),
  ])

# ───────────────────────── 運用と観測 ─────────────────────────
L(id=25, title="ログ・メトリクス・トレース", goal="オブザーバビリティの 3 本柱",
  points=[
    "<b>ログ</b>：何が起きたかの記録（JSON の構造化ログ）。<b>メトリクス</b>：数値の時系列（リクエスト数・エラー率・遅延・CPU）。<b>トレース</b>：1 つのリクエストが複数のサービスをどう通ったか。",
    "メトリクスは <b>Prometheus</b> が <code>/metrics</code> を定期的に集め（スクレイプ）、<b>Grafana</b> でグラフにするのが定番。AWS なら CloudWatch や Amazon Managed Prometheus / Grafana。",
    "<b>OpenTelemetry</b>（OTel）は、ログ・メトリクス・トレースを集める標準。アプリに SDK を入れておけば、送り先（Datadog・CloudWatch・Grafana など）を後から変えられる。",
    "遅延は平均ではなく<b>パーセンタイル</b>（p95・p99）で見る。平均は一部の遅いリクエストを隠してしまう。"
  ],
  lang="ts",
  verify="run",
  code=r'''import http from "node:http";
import client from "prom-client";

const register = new client.Registry();
const requests = new client.Counter({
  name: "http_requests_total",
  help: "Number of HTTP requests",
  labelNames: ["method", "status"],
  registers: [register],
});

const server = http.createServer(async (req, res) => {
  if (req.url === "/metrics") {
    res.writeHead(200, { "content-type": register.contentType });
    res.end(await register.metrics());
    return;
  }
  res.writeHead(req.url === "/" ? 200 : 404).end();
  requests.inc({ method: req.method, status: String(res.statusCode) });
});

server.listen(0, async () => {
  const { port } = server.address() as { port: number };
  await fetch(`http://localhost:${port}/`);
  await fetch(`http://localhost:${port}/`);
  await fetch(`http://localhost:${port}/nope`);
  const text = await (await fetch(`http://localhost:${port}/metrics`)).text();
  console.log(text.split("\n").filter(l => l.startsWith("http_requests_total")).join("\n"));
  server.close();
});''',
  out='http_requests_total{method="GET",status="200"} 2\nhttp_requests_total{method="GET",status="404"} 1\n',
  run_as="metrics.mts",
  quiz=[
    Q("「決済 API の p99 が 3 秒になった」と気づけるのは、主にどれ？", ["メトリクス", "ログ", "トレース", "Git の履歴"],
      "原因の調査には、遅いリクエストのトレースやログを使う。"),
    Q("p99 の遅延とは？", ["100 件中、遅い方から 1 件目くらいの遅延（99% はそれより速い）", "平均の遅延", "最速の遅延", "99 秒"],
      "ユーザー体験の悪い方を見るための指標。"),
    Q("OpenTelemetry を使う利点は？", ["標準の形で計測するので、送り先のサービスを後から変えられる", "ログが不要になる", "無料で保存できる", "速くなる"],
      "特定のベンダーに縛られにくい。"),
  ])

L(id=26, title="アラートと SLO", goal="何を、いつ、誰に知らせるか",
  points=[
    "<b>SLI</b>（指標：成功したリクエストの割合など）、<b>SLO</b>（目標：30 日で 99.9%）、<b>エラーバジェット</b>（許される失敗：0.1%）。",
    "アラートは<b>症状</b>（エラー率・遅延・ユーザーへの影響）で鳴らす。原因（CPU 80% など）で鳴らすと、問題がないのに夜中に起こされる。",
    "鳴ったら必ず誰かが<b>行動する</b>ものだけを電話（PagerDuty など）に。見るだけで済むものは Slack やダッシュボードへ。",
    "エラーバジェットが残っていれば新機能を出す、なくなりそうなら安定化を優先する、という判断に使う。"
  ],
  lang="yaml",
  verify="yaml",
  code=r'''# Prometheus のアラートルール（PrometheusRule）
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: api-slo
spec:
  groups:
    - name: api
      rules:
        - alert: HighErrorRate
          expr: |
            sum(rate(http_requests_total{status=~"5.."}[5m]))
              / sum(rate(http_requests_total[5m])) > 0.02
          for: 10m
          labels:
            severity: page
          annotations:
            summary: "5xx が 2% を超えて 10 分続いている"
            runbook: "https://github.com/Itera-1601/runbooks/blob/main/api-errors.md"''',
  quiz=[
    Q("SLO が 99.9%（30 日）のとき、エラーバジェットは？", ["約 43 分ぶんの失敗（0.1%）", "0 分", "1 日", "9 時間"],
      "30 日 × 24 時間 × 60 分 × 0.001 ≒ 43 分。"),
    Q("夜中に電話で起こすアラートとして適切なのは？", ["5xx のエラー率が高い状態が続いている", "CPU 使用率が 70%", "ディスクが 50% 使われた", "デプロイが成功した"],
      "ユーザーに影響が出ている「症状」で鳴らす。"),
    Q("アラートに runbook（手順書）のリンクを付ける理由は？", ["鳴った人がすぐ何をすべきか分かるように", "見た目のため", "必須の項目だから", "アラートを減らすため"],
      "夜中に初めて見るアラートでも対応できるようにする。"),
  ])

L(id=27, title="Terraform でインフラをコードに", goal="IaC：plan → apply、state の管理",
  points=[
    "<b>IaC</b>（Infrastructure as Code）：VPC・EKS・RDS・ECR などを、コンソールでクリックせずコードで作る。レビューでき、何度でも同じものを作れる。",
    "<b>Terraform</b>（HCL で書く。OpenTofu は互換のオープンソース版）。<code>terraform plan</code> で変更内容を確認し、<code>terraform apply</code> で反映する。",
    "今の状態は <b>state</b> ファイルに保存される。チームでは S3 に置き、同時に apply しないようにロックする（S3 のロックファイル、以前は DynamoDB）。",
    "よく使う部品は<b>モジュール</b>にする（公式の terraform-aws-modules もある）。AWS 専用なら CDK（TypeScript で書ける）という選択肢もある。"
  ],
  lang="hcl",
  verify="hcl",
  code=r'''terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
  backend "s3" {
    bucket       = "itera-terraform-state"
    key          = "todo-api/production.tfstate"
    region       = "ap-northeast-1"
    use_lockfile = true
  }
}

provider "aws" {
  region = "ap-northeast-1"
}

resource "aws_ecr_repository" "api" {
  name                 = "todo-api"
  image_tag_mutability = "IMMUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }
}

output "repository_url" {
  value = aws_ecr_repository.api.repository_url
}''',
  quiz=[
    Q("<code>terraform plan</code> の役割は？", ["実際には変更せず、何が作成・変更・削除されるかを表示する", "変更を反映する", "state を削除する", "プロバイダをインストールする"],
      "PR の CI で plan を出してレビューし、マージ後に apply する流れが多い。"),
    Q("state ファイルを各自の PC に置く問題は？", ["人によって状態がずれ、二重に作ったり壊したりする", "遅い", "問題ない", "Terraform が動かない"],
      "共有のリモート backend（S3）とロックを使う。state には秘密情報が入ることもあるので暗号化する。"),
    Q("コンソールで手で変えた設定は、次の terraform plan でどうなる？", ["コードとの差分（ドリフト）として表示され、apply するとコードの状態に戻される", "自動でコードに反映される", "無視される", "エラーで止まる"],
      "手で変えたら、コードにも反映するのがルール。"),
  ])

L(id=28, title="セキュリティ", goal="最小権限・ネットワーク・サプライチェーン",
  points=[
    "<b>最小権限</b>：IAM ロール・Kubernetes の RBAC・データベースのユーザー、どれも必要な権限だけ。",
    "Pod の <code>securityContext</code>：<code>runAsNonRoot</code>、<code>readOnlyRootFilesystem</code>、<code>allowPrivilegeEscalation: false</code>、capabilities を全部 drop。",
    "<b>NetworkPolicy</b> で「api は db にだけ接続してよい」のように通信を絞る（デフォルトはすべて許可）。",
    "<b>サプライチェーン</b>：依存の更新（Dependabot / Renovate）、イメージのスキャン、GitHub Actions はタグではなく<b>コミット SHA で固定</b>、SBOM の作成。"
  ],
  lang="yaml",
  verify="k8s",
  code=r'''apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: api
          image: todo-api:4b8e0d2
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
          volumeMounts:
            - name: tmp
              mountPath: /tmp
      volumes:
        - name: tmp
          emptyDir: {}''',
  quiz=[
    Q("<code>readOnlyRootFilesystem: true</code> にしたのに <code>/tmp</code> に書きたい。どうする？", ["emptyDir ボリュームを /tmp にマウントする", "root で動かす", "設定を外す", "書けないので諦める"],
      "書き込みが必要な場所だけを明示的に用意する。"),
    Q("GitHub Actions の <code>uses: some/action@v3</code> を SHA で固定する理由は？", ["タグは付け替えられるので、乗っ取られたときに悪意のあるコードが入る可能性がある", "速くなる", "必須の書き方", "キャッシュのため"],
      "実際に、人気の Action のタグが書き換えられる事件が起きている。"),
    Q("NetworkPolicy を何も書かないと、Pod 同士の通信は？", ["すべて許可されている", "すべて禁止", "同じ Namespace だけ許可", "DNS だけ許可"],
      "まず「全部拒否」のポリシーを置き、必要な通信だけ許可するのが安全。"),
  ])

L(id=29, title="コストを抑える", goal="クラウドの請求書を読める人になる",
  points=[
    "<b>requests を実際の使用量に合わせる</b>（right-sizing）。多すぎる予約はノードの無駄になる。メトリクスで p95 の使用量を見て決める。",
    "<b>Spot インスタンス</b>（最大 90% 引き、ただし中断あり）を、止まっても困らない Pod に使う。Karpenter で Spot と On-Demand を混ぜられる。",
    "<b>Graviton</b>（ARM）は同じ性能で安いことが多い。Node のアプリはそのまま動くことがほとんど（イメージは arm64 でビルド）。",
    "見落としがちな費用：NAT ゲートウェイの通信量、ログの保存（保持期間を決める）、使っていない EBS・ロードバランサー・古いスナップショット。"
  ],
  lang="yaml",
  verify="k8s",
  code=r'''apiVersion: apps/v1
kind: Deployment
metadata:
  name: worker
spec:
  replicas: 4
  selector:
    matchLabels:
      app: worker
  template:
    metadata:
      labels:
        app: worker
    spec:
      nodeSelector:
        kubernetes.io/arch: arm64            # Graviton のノードに置く
        karpenter.sh/capacity-type: spot     # Spot のノードに置く
      containers:
        - name: worker
          image: todo-worker:4b8e0d2
          resources:
            requests:
              cpu: 200m
              memory: 256Mi
            limits:
              memory: 512Mi''',
  quiz=[
    Q("Spot インスタンスが向いているのは？", ["止まってもやり直せるバッチ処理や、余裕のあるワーカー", "唯一の DB", "レプリカ 1 つの決済 API", "すべてのワークロード"],
      "中断の 2 分前に通知が来る。安全に止まれる作り（graceful shutdown）が前提。"),
    Q("requests を実際より大きく書きすぎると？", ["ノードに空きがあるのに詰め込めず、ノード代が無駄になる", "アプリが速くなる", "OOMKilled になる", "変わらない"],
      "スケジューラーは requests の合計で空きを判断する。"),
    Q("意外と高くつきやすい AWS の費用は？", ["NAT ゲートウェイの通信料", "IAM ロール", "セキュリティグループ", "VPC そのもの"],
      "ECR や S3 へは VPC エンドポイントを使うと、NAT を通らず安くなることがある。"),
  ])

L(id=30, title="障害対応とポストモーテム", goal="落ち着いて止血し、学びに変える",
  points=[
    "流れ：<b>検知</b>（アラート）→ <b>担当を決める</b>（インシデントコマンダー）→ <b>止血</b>（ロールバック・フラグを切る・スケールアウト）→ <b>状況の共有</b> → 原因の調査と修正。",
    "まず<b>止血</b>。原因の究明は後でよい。直前のデプロイが怪しければ、迷わずロールバック。",
    "調査の基本コマンド：<code>kubectl get events</code>、<code>describe</code>（OOMKilled・ImagePullBackOff・CrashLoopBackOff）、<code>logs --previous</code>（落ちる前のログ）、ダッシュボードでいつから何が変わったか。",
    "終わったら<b>ポストモーテム</b>：時系列、影響、根本原因、再発防止策を書く。<b>個人を責めない</b>（blameless）。仕組みで防ぐ。"
  ],
  lang="sh",
  code=r'''# いつから何が起きている？
kubectl get pods -n production
kubectl get events -n production --sort-by=.lastTimestamp | tail -20

# Pod の状態の理由（OOMKilled, CrashLoopBackOff, ImagePullBackOff…）
kubectl describe pod api-7d9f8-abcde -n production

# 再起動する前のコンテナのログ
kubectl logs api-7d9f8-abcde -n production --previous

# 直前のデプロイが原因なら、まず止血
kubectl rollout undo deployment/api -n production

# 一時的に増やして持ちこたえる
kubectl scale deployment/api -n production --replicas=10''',
  quiz=[
    Q("Pod が <code>CrashLoopBackOff</code>。最初に見るのは？", ["kubectl logs --previous で、落ちる直前のログ", "ノードを再起動する", "イメージを削除する", "Namespace を作り直す"],
      "起動してすぐ落ちるのをくり返している状態。設定ミスや環境変数の不足が多い。"),
    Q("デプロイ直後にエラー率が急上昇。最初にすることは？", ["ロールバックして止血する", "原因が分かるまでコードを読む", "ログを全部ダウンロードする", "様子を見る"],
      "原因の調査は、ユーザーへの影響を止めてから。"),
    Q("ポストモーテムで大事な姿勢は？", ["個人を責めず、仕組みで再発を防ぐ（blameless）", "誰のミスかを明らかにする", "書かずに次へ進む", "外部に公開しない"],
      "責められると、人は情報を隠す。正直に書ける文化が、次の障害を防ぐ。"),
  ])

# ───────────────────────── Terraform（追加の 6 回）─────────────────────────
L(id=31, title="変数・出力・locals", goal="値をハードコードしない",
  points=[
    "<code>variable</code> で外から値を受け取る。<code>type</code>（string・number・list(string)・map・object）と <code>validation</code> で間違った値を早めに弾く。",
    "値は <code>terraform.tfvars</code>、<code>-var-file=prod.tfvars</code>、環境変数 <code>TF_VAR_名前</code> で渡す。",
    "<code>locals</code> は中で使う名前付きの値（共通のタグなど）。<code>output</code> は他のモジュールや人に見せる値。",
    "<code>sensitive = true</code> は plan の表示で値を隠すだけ。<b>state には平文で残る</b>ので、state 自体を守る（暗号化・アクセス制限）。"
  ],
  lang="hcl",
  verify="hcl",
  code=r'''# variables.tf
variable "env" {
  type        = string
  description = "staging か production"
  validation {
    condition     = contains(["staging", "production"], var.env)
    error_message = "env は staging か production にしてください。"
  }
}

variable "desired_count" {
  type    = number
  default = 2
}

variable "db_password" {
  type      = string
  sensitive = true
}

# main.tf
locals {
  name = "todo-api-${var.env}"
  tags = {
    App         = "todo-api"
    Environment = var.env
    ManagedBy   = "terraform"
  }
}

data "aws_caller_identity" "current" {}

resource "aws_ecr_repository" "api" {
  name = local.name
  tags = local.tags
}

# outputs.tf
output "repository_url" {
  value = aws_ecr_repository.api.repository_url
}

output "account_id" {
  value = data.aws_caller_identity.current.account_id
}''',
  quiz=[
    Q("<code>env = \"prod\"</code> を渡すと？", ["validation で plan の前にエラーになる", "そのまま prod という名前で作られる", "staging になる", "警告だけ"],
      "間違いを AWS に届く前に止められる。"),
    Q("<code>sensitive = true</code> の変数の値は state ファイルに？", ["平文で保存される（表示が隠れるだけ）", "暗号化して保存される", "保存されない", "ハッシュで保存される"],
      "だから state は S3 の暗号化とアクセス制限で守る。秘密は Secrets Manager に置き、Terraform では ARN だけ扱うのが安全。"),
    Q("<code>data \"aws_caller_identity\"</code> のような data ブロックは？", ["既にあるものの情報を読むだけ（作らない）", "新しいリソースを作る", "変数を定義する", "state を消す"],
      "既存の VPC やアカウント ID などを参照するのに使う。"),
  ])

L(id=32, title="モジュールと for_each", goal="部品にして使い回す",
  points=[
    "<b>モジュール</b>は Terraform のファイルを入れたフォルダ。<code>variables.tf</code>（入力）・<code>main.tf</code>・<code>outputs.tf</code>（出力）の形にそろえると読みやすい。",
    "公開モジュール（<code>terraform-aws-modules/vpc/aws</code> など）は <code>version</code> を固定して使う。勝手にメジャー更新されると壊れる。",
    "同じものを複数作るなら <code>for_each</code>（map か set のキーで管理）。<code>count</code> は番号で管理するので、途中の要素を消すと後ろが全部作り直しになることがある。",
    "モジュールの出力は <code>module.vpc.private_subnets</code> のように参照する。"
  ],
  lang="hcl",
  verify="hcl",
  code=r'''module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 6.0"

  name = "main-${var.env}"
  cidr = "10.0.0.0/16"

  azs             = ["ap-northeast-1a", "ap-northeast-1c"]
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24"]

  enable_nat_gateway = true
  single_nat_gateway = var.env != "production" # staging は NAT 1 つで節約
}

# 自作モジュールを、サービスごとに for_each で作る
module "service" {
  source   = "./modules/ecs-service"
  for_each = {
    api    = { port = 3000, cpu = 256 }
    worker = { port = 0, cpu = 512 }
  }

  name       = "${each.key}-${var.env}"
  port       = each.value.port
  cpu        = each.value.cpu
  subnet_ids = module.vpc.private_subnets
}

output "service_names" {
  value = [for k, m in module.service : m.name]
}''',
  quiz=[
    Q("<code>count = 3</code> で作った 3 つのうち、真ん中を消すと？", ["3 番目が 2 番目にずれて、作り直し（削除→作成）になることがある", "真ん中だけ消える", "何も起きない", "エラー"],
      "for_each ならキー（\"api\" など）で管理するので、他に影響しない。"),
    Q("公開モジュールに <code>version = \"~&gt; 6.0\"</code> を付ける理由は？", ["勝手に 7.0 などのメジャー更新が入って壊れるのを防ぐ", "速くなる", "必須の項目", "最新を使うため"],
      "~&gt; 6.0 は 6.x の範囲。上げるときは変更点を読んでから。"),
    Q("for_each の中で今の要素のキーを参照するのは？", ["each.key", "count.index", "self.key", "for.key"],
      "値は each.value。count のときは count.index。"),
  ])

L(id=33, title="環境の分け方", goal="staging と production を安全に分ける",
  points=[
    "よくある形：<code>modules/</code> に共通の部品、<code>envs/staging/</code> と <code>envs/production/</code> がそれを呼ぶ。環境ごとに<b>別の state</b>（backend の key）を持つ。",
    "環境の違い（台数・インスタンスの大きさ・ドメイン）は、各環境の <code>main.tf</code> か <code>terraform.tfvars</code> にだけ書く。",
    "本番はできれば <b>AWS アカウント自体を分ける</b>（AWS Organizations）。間違って staging のつもりで本番を壊す事故を防げる。",
    "<code>terraform workspace</code> でも分けられるが、同じコード・同じ backend・同じ認証情報になりやすく、本番の分離には向かない（HashiCorp も強い分離にはおすすめしていない）。"
  ],
  lang="hcl",
  verify="hcl",
  code=r'''# フォルダ構成
#   modules/
#     ecs-service/   (variables.tf, main.tf, outputs.tf)
#   envs/
#     staging/       (main.tf, backend.tf)
#     production/    (main.tf, backend.tf)

# envs/production/backend.tf
terraform {
  backend "s3" {
    bucket       = "itera-terraform-state-prod"
    key          = "todo-api/terraform.tfstate"
    region       = "ap-northeast-1"
    use_lockfile = true
  }
}

# envs/production/main.tf
provider "aws" {
  region = "ap-northeast-1"
  assume_role {
    role_arn = "arn:aws:iam::222222222222:role/terraform-deploy" # 本番アカウント
  }
}

module "api" {
  source        = "../../modules/ecs-service"
  name          = "todo-api-production"
  desired_count = 4
  cpu           = 512
  memory        = 1024
  domain        = "api.example.com"
}''',
  quiz=[
    Q("staging と production で state ファイルを分ける理由は？", ["片方の作業や事故が、もう片方に影響しないようにする", "速くなる", "Terraform の制限", "料金が安くなる"],
      "1 つの state にまとめると、staging の apply で本番まで変わる可能性がある。"),
    Q("本番の分離を一番強くする方法は？", ["AWS アカウントを分ける", "workspace を分ける", "タグを分ける", "リージョンを分ける"],
      "認証情報も権限も別になるので、取り違えの事故が起きにくい。"),
    Q("<code>terraform workspace</code> で環境を分けるときの注意は？", ["同じコード・backend・認証情報を共有しやすく、本番との強い分離には向かない", "使えない", "必ずアカウントが分かれる", "state が共有される"],
      "一時的な検証環境などには便利。"),
  ])

L(id=34, title="state の操作と import", goal="既存のリソースを取り込む・安全にリファクタする",
  points=[
    "手で作った既存のリソースは <b>import ブロック</b>で Terraform の管理に入れる（Terraform 1.5 以降）。<code>plan -generate-config-out=generated.tf</code> でコードの下書きも作れる。",
    "リソースの名前やモジュールの場所を変えるときは <b>moved ブロック</b>。書かないと「削除して作り直し」になり、DB なら中身が消える。",
    "管理から外したいだけ（消したくない）なら <b>removed ブロック</b>（<code>destroy = false</code>、1.7 以降）。",
    "<code>terraform state list / show</code> で中身を見るのは OK。state ファイルを手で編集しない。<code>-target</code> は緊急時だけ（いつも使うと state とコードがずれていく）。"
  ],
  lang="hcl",
  verify="hcl",
  code=r'''# 1. 手で作った S3 バケットを管理に入れる
import {
  to = aws_s3_bucket.logs
  id = "itera-app-logs"
}

resource "aws_s3_bucket" "logs" {
  bucket = "itera-app-logs"
}

# 2. リソースをモジュールの中に移した（作り直さない）
moved {
  from = aws_ecr_repository.api
  to   = module.api.aws_ecr_repository.this
}

# 3. 管理から外すが、実物は残す
removed {
  from = aws_s3_bucket.old_assets
  lifecycle {
    destroy = false
  }
}

# よく使うコマンド
#   terraform plan -generate-config-out=generated.tf   # import 用のコードを下書き
#   terraform state list                               # 管理しているリソース一覧
#   terraform state show aws_s3_bucket.logs            # 1 つの詳細''',
  quiz=[
    Q("<code>aws_db_instance.main</code> を <code>aws_db_instance.primary</code> に名前だけ変えて apply すると（moved なし）？", ["古い DB を削除して新しく作る計画になる（データが消える）", "名前だけ変わる", "エラーで止まる", "何も起きない"],
      "Terraform は名前で管理しているので「main を消して primary を作る」と解釈する。moved ブロックで「同じもの」と伝える。"),
    Q("手で作った既存の S3 バケットを Terraform で管理したい。使うのは？", ["import ブロック", "moved ブロック", "removed ブロック", "data ブロック"],
      "data は読むだけで管理しない。import で state に取り込む。"),
    Q("<code>terraform apply -target=...</code> を日常的に使う問題は？", ["一部だけ反映するのでコードと実物がずれていき、次の plan で予想外の差分が出る", "遅い", "使えない", "問題ない"],
      "Terraform 自身も「例外的な状況のため」と警告を出す。"),
  ])

L(id=35, title="CI で plan と apply", goal="PR で plan、マージで apply",
  points=[
    "PR を作ると CI で <code>fmt -check</code> → <code>init</code> → <code>validate</code> → <code>plan</code>。plan の結果をレビューしてからマージする。",
    "main にマージされたら apply。本番は GitHub Environments の承認を挟む。AWS には OIDC で入る（長期のキーを置かない）。",
    "plan を <code>-out=tfplan</code> で保存して apply すると、<b>レビューしたのと同じ変更だけ</b>が反映される（その間に誰かが変えても混ざらない）。",
    "静的チェック：<b>tflint</b>（書き方のミス）、<b>Trivy / Checkov</b>（暗号化していない S3 などのセキュリティ）を CI に足す。"
  ],
  lang="yaml",
  verify="actions",
  code=r'''name: terraform
on:
  pull_request:
    paths: ["envs/**", "modules/**"]
  push:
    branches: [main]
    paths: ["envs/**", "modules/**"]

permissions:
  id-token: write
  contents: read

jobs:
  plan:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: envs/production
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ secrets.TF_PLAN_ROLE_ARN }}
          aws-region: ap-northeast-1
      - run: terraform fmt -check -recursive
      - run: terraform init -input=false
      - run: terraform validate
      - run: terraform plan -input=false -out=tfplan
      - uses: actions/upload-artifact@v4
        with:
          name: tfplan
          path: envs/production/tfplan

  apply:
    needs: plan
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment: production
    defaults:
      run:
        working-directory: envs/production
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ secrets.TF_APPLY_ROLE_ARN }}
          aws-region: ap-northeast-1
      - uses: actions/download-artifact@v4
        with:
          name: tfplan
          path: envs/production
      - run: terraform init -input=false
      - run: terraform apply -input=false tfplan''',
  quiz=[
    Q("保存した plan（tfplan）を apply する利点は？", ["レビューした内容とまったく同じ変更だけが反映される", "速い", "承認が不要になる", "state が不要になる"],
      "plan と apply の間に他の変更が入っても、勝手に混ざらない（古くなっていればエラーで止まる）。"),
    Q("plan 用と apply 用で IAM ロールを分ける理由は？", ["PR（誰でも作れる）の plan には読み取り権限だけを与えるため", "速くなる", "必須のルール", "料金のため"],
      "PR から書き込み権限のあるロールを使えると、悪意のある変更で本番を壊せてしまう。"),
    Q("<code>terraform fmt -check</code> は、整形されていないファイルがあると？", ["0 以外の終了コードで失敗する（CI が止まる）", "自動で直す", "警告だけ", "何もしない"],
      "手元では <code>terraform fmt -recursive</code> で直してからコミットする。"),
  ])

L(id=36, title="総まとめ：ECS のサービス一式", goal="現場の Terraform を通しで読む",
  points=[
    "ECS（Fargate）で API を動かす一式：ロググループ、実行ロール、タスク定義、セキュリティグループ、ターゲットグループ、ALB のルール、サービス。",
    "タスク定義のコンテナ設定は <code>jsonencode</code> で書く。秘密は <code>secrets</code> で Secrets Manager の ARN を渡し、値そのものは Terraform に持たせない。",
    "<code>deployment_circuit_breaker</code> を有効にすると、新しいタスクが起動に失敗し続けたとき自動で前のバージョンに戻る。",
    "イメージの更新を CI（前の CI/CD の回）で行うなら、<code>lifecycle { ignore_changes = [task_definition] }</code> で Terraform と CI がぶつからないようにする。"
  ],
  lang="hcl",
  verify="hcl",
  code=r'''resource "aws_cloudwatch_log_group" "api" {
  name              = "/ecs/${local.name}"
  retention_in_days = 30
}

resource "aws_iam_role" "execution" {
  name = "${local.name}-execution"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ecs-tasks.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "execution" {
  role       = aws_iam_role.execution.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

# secrets の値を起動時に取り出すための権限（上の管理ポリシーには含まれない）
resource "aws_iam_role_policy" "read_db_secret" {
  name = "read-db-secret"
  role = aws_iam_role.execution.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["secretsmanager:GetSecretValue"]
      Resource = var.database_url_secret_arn
    }]
  })
}

resource "aws_ecs_task_definition" "api" {
  family                   = local.name
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = "256"
  memory                   = "512"
  execution_role_arn       = aws_iam_role.execution.arn

  runtime_platform {
    cpu_architecture        = "ARM64"
    operating_system_family = "LINUX"
  }

  container_definitions = jsonencode([{
    name         = "api"
    image        = "${aws_ecr_repository.api.repository_url}:${var.image_tag}"
    essential    = true
    portMappings = [{ containerPort = 3000, protocol = "tcp" }]
    environment  = [{ name = "NODE_ENV", value = "production" }]
    secrets      = [{ name = "DATABASE_URL", valueFrom = var.database_url_secret_arn }]
    logConfiguration = {
      logDriver = "awslogs"
      options = {
        awslogs-group         = aws_cloudwatch_log_group.api.name
        awslogs-region        = "ap-northeast-1"
        awslogs-stream-prefix = "api"
      }
    }
  }])
}

resource "aws_security_group" "api" {
  name   = "${local.name}-sg"
  vpc_id = var.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "from_alb" {
  security_group_id            = aws_security_group.api.id
  referenced_security_group_id = var.alb_security_group_id
  from_port                    = 3000
  to_port                      = 3000
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "all" {
  security_group_id = aws_security_group.api.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}

resource "aws_lb_target_group" "api" {
  name        = "${local.name}-tg"
  port        = 3000
  protocol    = "HTTP"
  vpc_id      = var.vpc_id
  target_type = "ip"
  health_check {
    path    = "/health"
    matcher = "200"
  }
}

resource "aws_lb_listener_rule" "api" {
  listener_arn = var.https_listener_arn
  priority     = 100
  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.api.arn
  }
  condition {
    host_header {
      values = [var.domain]
    }
  }
}

resource "aws_ecs_service" "api" {
  name            = local.name
  cluster         = var.cluster_arn
  task_definition = aws_ecs_task_definition.api.arn
  desired_count   = var.desired_count
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = var.private_subnet_ids
    security_groups  = [aws_security_group.api.id]
    assign_public_ip = false
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.api.arn
    container_name   = "api"
    container_port   = 3000
  }

  deployment_circuit_breaker {
    enable   = true
    rollback = true
  }

  lifecycle {
    ignore_changes = [task_definition] # イメージの更新は CI が行う
  }
}''',
  quiz=[
    Q("API のセキュリティグループの入口（ingress）を許可しているのは？", ["ALB のセキュリティグループからの 3000 番だけ", "インターネット全体からの 3000 番", "すべてのポート", "どこからも許可していない"],
      "referenced_security_group_id で「ALB からだけ」に絞っている。タスクはプライベートサブネットに置き、外からは ALB 経由でしか届かない。"),
    Q("DB のパスワードをタスクに渡す方法として、このコードがしていることは？", ["Secrets Manager の ARN を secrets で渡し、ECS が起動時に値を取り出す", "environment に平文で書く", "イメージに焼き込む", "Terraform の変数に値を入れる"],
      "値そのものが Terraform の state やタスク定義に出てこない。そのために実行ロールへ secretsmanager:GetSecretValue を許可している（read_db_secret）。"),
    Q("<code>ignore_changes = [task_definition]</code> を書かずに、CI がイメージを更新すると？", ["次の terraform apply で、Terraform が古いタスク定義に戻してしまう", "何も起きない", "エラーで止まる", "両方のバージョンが動く"],
      "誰がその値を管理するかを決めておく。Terraform か CI のどちらか一方に。"),
  ])

# ───────────────────────── docker compose（追加の 3 回）─────────────────────────
L(id=37, title="compose で毎日の開発", goal="ホットリロードとよく使うコマンド",
  points=[
    "ソースを変えるたびにイメージを作り直すのは遅い。<b>compose watch</b>（<code>develop.watch</code>）で、<code>src</code> の変更はコンテナにコピー（sync）し、<code>package.json</code> が変わったら作り直す（rebuild）。",
    "コンテナの中は <code>node --watch</code> で起動しておけば、ファイルが変わると自動で再起動する。",
    "昔ながらの方法はバインドマウント（<code>./src:/app/src</code>）。Mac では遅いことがあり、<code>node_modules</code> を上書きしてしまう事故も起きやすい。",
    "よく使うコマンド：<code>up -d</code>（裏で起動）、<code>logs -f api</code>、<code>exec db psql</code>（動いているコンテナで実行）、<code>run --rm api npm test</code>（使い捨てのコンテナで実行）、<code>ps</code>、<code>down</code>。"
  ],
  lang="yaml",
  verify="compose",
  code=r'''# compose.yaml
services:
  api:
    build: .
    command: ["node", "--watch", "src/server.ts"]
    ports:
      - "3000:3000"
    environment:
      DATABASE_URL: postgres://app:secret@db:5432/app
    depends_on:
      db:
        condition: service_healthy
    develop:
      watch:
        - action: sync          # src の変更はコンテナにコピーするだけ
          path: ./src
          target: /app/src
        - action: rebuild       # 依存が変わったらイメージを作り直す
          path: package.json

  db:
    image: postgres:17
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: app
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app"]
      interval: 5s
      retries: 10

# よく使うコマンド
#   docker compose watch                      # 起動して、変更を監視
#   docker compose logs -f api                # api のログを追いかける
#   docker compose exec db psql -U app app    # 動いている db で psql
#   docker compose run --rm api npm test      # 使い捨てのコンテナでテスト
#   docker compose down                       # 止めて削除（データは残る）''',
  quiz=[
    Q("<code>exec</code> と <code>run --rm</code> の違いは？", ["exec は動いているコンテナで実行、run は新しいコンテナを作って実行（--rm で終わったら削除）", "同じ", "exec は新しいコンテナを作る", "run は db にしか使えない"],
      "マイグレーションやテストのような単発の処理は run --rm が便利。"),
    Q("<code>package.json</code> を変えたとき、この設定では？", ["イメージが作り直される（npm ci が走る）", "ファイルがコピーされるだけ", "何も起きない", "コンテナが削除される"],
      "依存の変更はコピーだけでは反映されないので rebuild にしている。"),
    Q("<code>./:/app</code> とプロジェクト全体をバインドマウントしたときによくある事故は？", ["ホストの node_modules（または空）でコンテナの node_modules が上書きされ、動かなくなる", "速くなりすぎる", "ポートが変わる", "DB が消える"],
      "回避するには /app/node_modules に別のボリュームを当てるか、src だけをマウントする（または watch を使う）。"),
  ])

L(id=38, title="環境ごとの設定と上書き", goal=".env・変数展開・override ファイル",
  points=[
    "<code>compose.yaml</code> と同じフォルダの <code>.env</code> は自動で読まれ、<code>${DB_PASSWORD}</code> のように展開できる。",
    "<code>${TAG:-dev}</code> は「なければ dev」、<code>${DB_PASSWORD:?DB_PASSWORD が必要です}</code> は「なければエラーで止める」。",
    "<code>compose.override.yaml</code> があると<b>自動で重ねて</b>読まれる（開発用の設定を置く）。別の組み合わせは <code>-f compose.yaml -f compose.ci.yaml</code> のように明示する。",
    "<code>docker compose config</code> で、変数を展開して重ね合わせた<b>最終結果</b>を確認できる。"
  ],
  lang="yaml",
  verify="compose-override",
  code=r'''# compose.yaml（共通）
services:
  api:
    image: todo-api:${TAG:-dev}
    environment:
      DATABASE_URL: postgres://app:${DB_PASSWORD:?DB_PASSWORD が必要です}@db:5432/app
      LOG_LEVEL: info
  db:
    image: postgres:17
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: ${DB_PASSWORD:?DB_PASSWORD が必要です}
      POSTGRES_DB: app
---
# compose.override.yaml（開発用。自動で重なる）
services:
  api:
    build: .
    ports:
      - "3000:3000"
    environment:
      LOG_LEVEL: debug
---
# .env（Git に入れない。.env.example をコミット）
# DB_PASSWORD=secret''',
  quiz=[
    Q("<code>.env</code> に DB_PASSWORD がないまま <code>docker compose up</code> すると？", ["エラーで止まる（DB_PASSWORD が必要です）", "空のパスワードで起動する", "dev になる", "警告だけ出て起動する"],
      "<code>:?</code> は「必須」。設定し忘れに起動前に気づける。"),
    Q("TAG を設定していないとき、api のイメージは？", ["todo-api:dev", "todo-api:", "todo-api:latest", "エラー"],
      "<code>:-</code> はデフォルト値。"),
    Q("compose.override.yaml があるとき、api の LOG_LEVEL は？", ["debug（override の値で上書きされる）", "info", "両方", "エラー"],
      "environment はキーごとに上書きされる。ports などのリストは足し合わされる。"),
  ])

L(id=39, title="profiles と CI での結合テスト", goal="必要なものだけ起動する・CI でも同じ環境",
  points=[
    "<code>profiles: [\"tools\"]</code> を付けたサービスは、普段は起動しない。<code>docker compose --profile tools up</code> のときだけ起動する（DB 管理画面やメールの確認ツールなど）。",
    "結合テスト：<code>docker compose up -d --wait</code> で、healthcheck が通るまで待ってから次へ進める。",
    "CI でも同じ compose を使えば、「手元では通るのに CI で落ちる」が減る。最後は <code>down -v</code> で片付ける（<code>if: always()</code> で失敗時も）。",
    "本番には compose ではなく、ECS や Kubernetes を使うのが一般的（自動復旧・スケール・ローリング更新のため）。compose は開発とテストの道具。"
  ],
  lang="yaml",
  verify="compose-profiles",
  code=r'''# compose.yaml
services:
  db:
    image: postgres:17
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: app
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app"]
      interval: 2s
      retries: 30

  redis:
    image: redis:8
    ports:
      - "6379:6379"

  adminer:                 # DB を画面で見るツール（普段は起動しない）
    image: adminer
    profiles: ["tools"]
    ports:
      - "8081:8080"
---
# .github/workflows/integration.yml
name: integration
on: [pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version-file: .nvmrc
          cache: npm
      - run: npm ci
      - run: docker compose up -d --wait db redis
      - run: npm run test:integration
        env:
          DATABASE_URL: postgres://app:secret@localhost:5432/app
          REDIS_URL: redis://localhost:6379
      - if: always()
        run: docker compose down -v''',
  quiz=[
    Q("<code>docker compose up</code>（profile 指定なし）で起動するのは？", ["db と redis（adminer は起動しない）", "3 つ全部", "adminer だけ", "何も起動しない"],
      "profiles を持つサービスは、その profile を指定したときだけ。"),
    Q("<code>up -d --wait</code> の <code>--wait</code> は？", ["サービスが起動して healthcheck が通るまで待ってからコマンドを終える", "1 分待つ", "ログを表示し続ける", "前のコンテナが止まるのを待つ"],
      "これがないと、DB の準備ができる前にテストが始まって落ちることがある。"),
    Q("CI の最後の <code>if: always()</code> の意味は？", ["前のステップが失敗しても、片付け（down -v）は必ず実行する", "毎回スキップする", "成功したときだけ実行する", "並列に実行する"],
      "GitHub のランナーは使い捨てだが、セルフホストのランナーでは片付けが大事。"),
  ])
