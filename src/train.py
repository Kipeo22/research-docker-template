import argparse
import json
import random
from pathlib import Path

import torch
import yaml

try:
    import wandb
except ImportError:
    wandb = None


def load_config(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def set_seed(seed):
    random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def choose_device(config_device):
    if config_device == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    return config_device


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/experiment.yaml")
    args = parser.parse_args()

    config = load_config(args.config)
    set_seed(config["experiment"]["seed"])

    device = choose_device(config["experiment"]["device"])
    output_dir = Path(config["paths"]["output_dir"])
    checkpoint_dir = output_dir / "checkpoints"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)

    print("=== Environment ===")
    print("PyTorch:", torch.__version__)
    print("CUDA available:", torch.cuda.is_available())
    print("Device:", device)

    # 変更ポイント:
    # ここから下を、実際の dataset/model/loss/optimizer/training loop に差し替えます。
    # テンプレートでは GPU/CPU の動作確認用に小さな線形回帰を 3 epoch だけ実行します。
    x = torch.randn(512, 10, device=device)
    true_w = torch.randn(10, 1, device=device)
    y = x @ true_w + 0.1 * torch.randn(512, 1, device=device)

    model = torch.nn.Linear(10, 1).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=config["training"]["lr"])
    criterion = torch.nn.MSELoss()

    run = None
    if config["wandb"]["enabled"]:
        if wandb is None:
            raise RuntimeError("wandb is enabled, but wandb is not installed.")
        run = wandb.init(
            project=config["wandb"]["project"],
            name=config["experiment"]["name"],
            config=config,
        )

    metrics = []
    print("\n=== Training ===")
    for epoch in range(config["training"]["epochs"]):
        optimizer.zero_grad()
        pred = model(x)
        loss = criterion(pred, y)
        loss.backward()
        optimizer.step()

        row = {"epoch": epoch + 1, "loss": float(loss.item())}
        metrics.append(row)
        print(f"Epoch {row['epoch']}: loss = {row['loss']:.6f}")

        if run is not None:
            wandb.log(row)

    metrics_path = output_dir / "metrics.json"
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    model_path = checkpoint_dir / "model.pt"
    torch.save(model.state_dict(), model_path)

    print("\n=== Outputs ===")
    print("Saved metrics:", metrics_path)
    print("Saved model:", model_path)

    if run is not None:
        wandb.save(str(metrics_path))
        wandb.save(str(model_path))
        wandb.finish()


if __name__ == "__main__":
    main()
