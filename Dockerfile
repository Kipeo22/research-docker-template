# syntax=docker/dockerfile:1.7

# 変更ポイント:
# - Python バージョンを変える場合は、ここ と pyproject.toml の requires-python を同時に変更します。
# - CUDA/PyTorch 公式イメージを使いたい場合は、FROM を pytorch/pytorch:* などに差し替えます。
# - このテンプレートでは PyTorch の CUDA wheel を uv/pip で入れ、GPU driver は実行時に
#   NVIDIA Container Toolkit から渡す構成にしています。
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:${PATH}"

WORKDIR /workspace

# 研究サーバー上でコンテナに入って作業する時に便利な最小ツールです。
# イメージを軽くしたい場合は vim/tmux/htop を削って構いません。
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        git \
        htop \
        tmux \
        vim \
    && rm -rf /var/lib/apt/lists/*

# uv のバージョンを固定して、別サーバーでも依存解決の挙動を揃えます。
# 更新する場合は README に記録しておくと再現性を保ちやすくなります。
COPY --from=ghcr.io/astral-sh/uv:0.11.14 /uv /uvx /bin/

# 依存関係ファイルだけを先にコピーすると、コード変更時に Docker cache が効きます。
# uv.lock を作成した後は、下の RUN を `uv sync --frozen --no-dev --no-install-project`
# に変えると依存関係を完全固定できます。
COPY pyproject.toml ./
RUN uv sync --no-dev --no-install-project

# 実験コード、設定、スクリプトをコピーします。
# docker-compose.yml では data/ と results/ だけを mount するため、コードや config を
# 変更した後は `docker compose build` または `make build` を実行し直してください。
COPY . .

# 研究用途では、まず shell に入って環境確認や実験を実行する運用が扱いやすいです。
CMD ["bash"]
