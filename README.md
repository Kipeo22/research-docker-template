# Research Docker Template

GPU サーバー上で研究・実験を始めるための Docker テンプレートです。
`gpu-docker-tutorial` の構成を元に、MNIST 固有の処理を外し、他の実験へ流用しやすい
最小構成にしています。

## まず変更する場所

新しい研究プロジェクトに使う時は、主に次を変更してください。

- `pyproject.toml`
  - `name`: プロジェクト名に変更
  - `dependencies`: 使うライブラリを追加
  - `requires-python`: Python バージョンを変える場合に変更
- `Dockerfile`
  - `FROM python:3.12-slim-bookworm`: Python/CUDA 環境を変える場合に変更
  - `apt-get install`: Linux パッケージが必要な場合に追加
- `docker-compose.yml`
  - `image`, `container_name`: プロジェクト名に変更
  - `WANDB_PROJECT`: W&B のプロジェクト名に変更
  - `NVIDIA_VISIBLE_DEVICES`: 使う GPU を制限する場合に変更
  - `volumes`: `./data` と `./results` の保存先を環境に合わせて変更
- `configs/experiment.yaml`
  - `experiment.name`: 実験名
  - `data.data_dir`: データセットの場所
  - `training`: epoch、batch size、learning rate など
  - `paths.output_dir`: checkpoint や metrics の保存先
  - `wandb.enabled`: W&B を使う場合は `true`
- `src/train.py`
  - サンプルの線形回帰部分を、実際の dataset/model/training loop に差し替え
- `scripts/train.sh` と `Makefile`
  - よく使う実行コマンドや config パスを変更

## フォルダ構成

```txt
research-docker-template/
├── Dockerfile              # Python/uv/Linux packages/Python deps を入れる
├── docker-compose.yml      # GPU、data/results の保存先、環境変数、起動方法を設定する
├── pyproject.toml          # Python バージョンと依存関係
├── Makefile                # よく使う Docker コマンドの短縮
├── configs/
│   └── experiment.yaml     # 実験条件
├── scripts/
│   ├── check_gpu.py        # コンテナから GPU が見えるか確認
│   └── train.sh            # 学習コマンドの固定
├── src/
│   └── train.py            # 学習エントリポイント
├── data/                   # データ置き場。Git/Docker image には含めない
├── results/                # 実験結果。Git/Docker image には含めない
└── notebooks/              # 必要なら notebook を置く
```

## 基本コマンド

初回ビルド:

```bash
make build
```

GPU 確認:

```bash
make gpu-check
```

コンテナに入る:

```bash
make shell
```

学習を実行:

```bash
make train
```

config を指定して実行:

```bash
make train CONFIG=configs/experiment.yaml
```

任意の Python ファイルを実行:

```bash
make run FILE="scripts/check_gpu.py"
```

tmux の detached session で学習を実行:

```bash
make tmux-train
```

tmux session に戻る:

```bash
make tmux-attach
```

Makefile を使わない場合:

```bash
docker compose build
docker compose run --rm app uv run python scripts/check_gpu.py
docker compose run --rm app uv run python src/train.py --config configs/experiment.yaml
```

## 依存関係の固定

最初は `pyproject.toml` だけで動くようにしています。依存関係を固定したい場合は、
ホストまたはコンテナ内で次を実行します。

```bash
make lock
```

`uv.lock` ができたら、`Dockerfile` のコメントに従って次の行を変更してください。

```dockerfile
RUN uv sync --no-dev --no-install-project
```

固定後:

```dockerfile
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
```

## data/results の bind mount が使えないサーバーの場合

このテンプレートでは、コードは Docker image にコピーし、データと結果だけを
プロジェクトフォルダへ保存します。コンテナ内ではそれぞれ `/workspace/data` と
`/workspace/results` として見えます。

サーバー設定によっては、保存先の bind mount が権限エラーになることがあります。
まずホスト側で保存先を作ってから再実行してください。

```bash
mkdir -p data results
docker compose run --rm app uv run python scripts/check_gpu.py
```

それでも失敗する場合は、そのサーバーでは home 配下の bind mount が制限されている
可能性があります。その場合は `docker-compose.yml` の `volumes` を Docker managed volume
構成に戻してください。

コードや config は Docker image に入るため、編集した後に毎回ビルドします。

```bash
make build
make train
```

## W&B を使う場合

`configs/experiment.yaml` の `wandb.enabled` を `true` に変更します。
API key は image に入れず、実行時に渡してください。

```bash
WANDB_API_KEY=... docker compose run --rm app
```

またはコンテナ内でログインします。

```bash
wandb login
```

## tmux で長時間実験する例

Makefile で tmux 上に学習を投げる場合:

```bash
make tmux-train
```

これは `research-docker-template` という tmux session をバックグラウンドで作り、
その中で `make train` を実行します。SSH 接続が切れても、tmux session と Docker
コンテナはサーバー側で動き続けます。

実行中の画面に戻る場合:

```bash
make tmux-attach
```

tmux から抜けて実行だけ残す場合は、tmux 内で次を押します。

```txt
Ctrl-b を押してから d
```

session 名を変える場合:

```bash
make tmux-train SESSION=exp1
make tmux-attach SESSION=exp1
```

任意のコマンドを tmux で実行する場合:

```bash
make tmux-train SESSION=check1 TMUX_CMD='make gpu-check'
make tmux-train SESSION=exp2 TMUX_CMD='make train CONFIG=configs/experiment.yaml'
```

tmux session の一覧を見る場合:

```bash
make tmux-list
```

手動で tmux に入ってから実行する場合:

```bash
tmux new -s exp1
docker compose run --rm app uv run python src/train.py --config configs/experiment.yaml
```

戻る時:

```bash
tmux attach -t exp1
```

## 実験コードを差し替える流れ

1. `configs/experiment.yaml` にデータパス、出力先、ハイパーパラメータを書く
2. `src/train.py` のサンプル計算を dataset/model/training loop に置き換える
3. `scripts/train.sh` と `Makefile` の `TRAIN_ENTRY` / `CONFIG` を必要に応じて変更する
4. `make build`
5. `make gpu-check`
6. `make train`

データはホスト側の `data/`、学習結果はホスト側の `results/` に保存されます。
`docker compose run --rm ...` の一時コンテナを消しても、データと結果はプロジェクト
フォルダに残ります。
