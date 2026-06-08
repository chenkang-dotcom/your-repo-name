import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description="Plot ETTh1 LGA vs RMG average gain by horizon.")
    parser.add_argument(
        "--xlsx",
        type=Path,
        default=Path("noise_results/ETTh1_LGA_vs_RMG_all_horizons.xlsx"),
        help="Path to summary Excel file.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("noise_results/ETTh1_LGA_vs_RMG_avg_gain.png"),
        help="Output figure path.",
    )
    args = parser.parse_args()

    df = pd.read_excel(args.xlsx, sheet_name="AvgGain_By_Horizon")
    df = df.sort_values("pred_len")

    x = range(len(df))
    width = 0.36

    plt.figure(figsize=(8, 4.5))
    plt.bar([i - width / 2 for i in x], df["Avg_MSE_Gain"], width=width, label="Avg MSE Gain")
    plt.bar([i + width / 2 for i in x], df["Avg_MAE_Gain"], width=width, label="Avg MAE Gain")
    plt.axhline(0.0, color="black", linewidth=1)
    plt.xticks(list(x), [str(v) for v in df["pred_len"]])
    plt.xlabel("Prediction Length")
    plt.ylabel("Gain (LGA - RMG)")
    plt.title("ETTh1: Average Gain of RMG over LGA")
    plt.legend()
    plt.tight_layout()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(args.out, dpi=200)
    print(f"Figure saved to: {args.out}")


if __name__ == "__main__":
    main()
