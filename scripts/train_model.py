"""
Run this before starting the API:
    python scripts/train_model.py

Downloads creditcard.csv from Kaggle and trains the Isolation Forest.
Requires: kaggle CLI configured with your API key.
"""
import subprocess
import os
from pathlib import Path


def main():
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)

    csv_path = data_dir / "creditcard.csv"

    if not csv_path.exists():
        print("Downloading Kaggle dataset...")
        subprocess.run([
            "kaggle", "datasets", "download",
            "-d", "mlg-ulb/creditcardfraud",
            "-p", str(data_dir),
            "--unzip"
        ], check=True)
    else:
        print("Dataset already downloaded.")

    from app.ml.train import train
    train(data_path=str(csv_path))


if __name__ == "__main__":
    main()
