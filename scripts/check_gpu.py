import shutil
import subprocess

import torch


def run_nvidia_smi():
    """Print nvidia-smi output when the binary is available in the container."""
    if shutil.which("nvidia-smi") is None:
        print("nvidia-smi: not found")
        return

    result = subprocess.run(
        [
            "nvidia-smi",
            "--query-gpu=name,driver_version,memory.total",
            "--format=csv,noheader",
        ],
        check=False,
        text=True,
        capture_output=True,
    )
    print("nvidia-smi:")
    print(result.stdout.strip() or result.stderr.strip())


def main():
    print("PyTorch:", torch.__version__)
    print("CUDA available:", torch.cuda.is_available())
    print("CUDA runtime:", torch.version.cuda)
    print("GPU count:", torch.cuda.device_count())

    for index in range(torch.cuda.device_count()):
        props = torch.cuda.get_device_properties(index)
        total_gib = props.total_memory / 1024**3
        print(f"GPU {index}: {props.name} ({total_gib:.1f} GiB)")

    if torch.cuda.is_available():
        x = torch.ones((1024, 1024), device="cuda")
        y = x @ x
        print("CUDA tensor test:", float(y[0, 0]))

    run_nvidia_smi()


if __name__ == "__main__":
    main()
