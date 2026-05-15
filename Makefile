# よく使う Docker 操作の短縮コマンドです。
# 変更ポイント: CONFIG と TRAIN_ENTRY をプロジェクトの実験コードに合わせて変更します。

PYTHON := uv run python
RUN := docker compose run --rm app
CONFIG ?= configs/experiment.yaml
TRAIN_ENTRY ?= src/train.py
SESSION ?= research-docker-template
TMUX_CMD ?= make train

.PHONY: build shell train gpu-check run lock tmux tmux-train tmux-attach tmux-list down

build:
	docker compose build

shell:
	$(RUN)

train:
	$(RUN) $(PYTHON) $(TRAIN_ENTRY) --config $(CONFIG)

gpu-check:
	$(RUN) $(PYTHON) scripts/check_gpu.py

run:
	$(RUN) $(PYTHON) $(FILE)

lock:
	uv lock

tmux:
	tmux new-session -A -s $(SESSION)

tmux-train:
	tmux new-session -d -s $(SESSION) "cd $(CURDIR) && $(TMUX_CMD)"

tmux-attach:
	tmux attach -t $(SESSION)

tmux-list:
	tmux ls

down:
	docker compose down
