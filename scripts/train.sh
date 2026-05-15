#!/usr/bin/env bash
set -euo pipefail

# 変更ポイント: よく使う学習コマンドをここに固定しておくと、
# tmux や研究サーバー上で同じ条件を再実行しやすくなります。
uv run python src/train.py --config configs/experiment.yaml
