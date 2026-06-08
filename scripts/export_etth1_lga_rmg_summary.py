import argparse
from pathlib import Path
import re

import pandas as pd


def build_file_re(dataset: str, seq_len: int):
    return re.compile(
        rf"^{dataset}_{seq_len}_(?P<pred>\d+)_(?P<variant>lga|rmg)_PatchTST_lga_True_rmg_(?P<rmgflag>True|False)_noise_results\.csv$"
    )


def load_files(noise_dir: Path, dataset: str, seq_len: int):
    file_re = build_file_re(dataset, seq_len)
    rows = []
    for f in sorted(noise_dir.glob(f"{dataset}_{seq_len}_*_PatchTST_lga_True_rmg_*_noise_results.csv")):
        m = file_re.match(f.name)
        if not m:
            continue
        pred_len = int(m.group("pred"))
        variant = m.group("variant")
        df = pd.read_csv(f)
        df["pred_len"] = pred_len
        df["variant"] = variant
        df["source_file"] = f.name
        rows.append(df)
    if not rows:
        raise FileNotFoundError(
            f"No {dataset} LGA/RMG noise result csv found in: {noise_dir} (seq_len={seq_len})"
        )
    return pd.concat(rows, ignore_index=True)


def build_compare_table(all_df: pd.DataFrame):
    lga = all_df[all_df["variant"] == "lga"].copy()
    rmg = all_df[all_df["variant"] == "rmg"].copy()

    keys = ["pred_len", "Noise_Type", "Noise_Level"]
    merged = lga.merge(rmg, on=keys, suffixes=("_LGA", "_RMG"))
    merged["MSE_Gain(LGA-RMG)"] = merged["MSE_Mean_LGA"] - merged["MSE_Mean_RMG"]
    merged["MAE_Gain(LGA-RMG)"] = merged["MAE_Mean_LGA"] - merged["MAE_Mean_RMG"]

    cols = [
        "pred_len",
        "Noise_Type",
        "Noise_Level",
        "MSE_Mean_LGA",
        "MSE_Mean_RMG",
        "MSE_Gain(LGA-RMG)",
        "MAE_Mean_LGA",
        "MAE_Mean_RMG",
        "MAE_Gain(LGA-RMG)",
        "MSE_Format_LGA",
        "MSE_Format_RMG",
        "MAE_Format_LGA",
        "MAE_Format_RMG",
        "source_file_LGA",
        "source_file_RMG",
    ]
    merged = merged[cols].sort_values(by=["pred_len", "Noise_Type", "Noise_Level"]).reset_index(drop=True)
    return merged


def build_avg_gain_by_horizon(compare_df: pd.DataFrame):
    # Exclude clean row for robustness-only aggregation.
    noisy = compare_df[compare_df["Noise_Type"] != "clean"].copy()
    agg = noisy.groupby("pred_len", as_index=False).agg(
        Avg_MSE_Gain=("MSE_Gain(LGA-RMG)", "mean"),
        Avg_MAE_Gain=("MAE_Gain(LGA-RMG)", "mean"),
    )
    return agg.sort_values("pred_len").reset_index(drop=True)


def main():
    parser = argparse.ArgumentParser(description="Export dataset LGA vs RMG comparison to Excel.")
    parser.add_argument("--noise-dir", type=Path, default=Path("noise_results"))
    parser.add_argument("--dataset", type=str, default="ETTh1", help="Dataset prefix in result filename, e.g. ETTh1/ETTh2.")
    parser.add_argument("--seq-len", type=int, default=336, help="Sequence length in result filename.")
    parser.add_argument(
        "--out-xlsx",
        type=Path,
        default=Path("noise_results/ETTh1_LGA_vs_RMG_all_horizons.xlsx"),
    )
    args = parser.parse_args()

    all_df = load_files(args.noise_dir, args.dataset, args.seq_len)
    compare_df = build_compare_table(all_df)
    avg_df = build_avg_gain_by_horizon(compare_df)

    args.out_xlsx.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(args.out_xlsx) as writer:
        all_df.sort_values(by=["pred_len", "variant", "Noise_Type", "Noise_Level"]).to_excel(
            writer, sheet_name="Raw_All", index=False
        )
        compare_df.to_excel(writer, sheet_name="Compare_All", index=False)
        avg_df.to_excel(writer, sheet_name="AvgGain_By_Horizon", index=False)

    print(f"Excel generated: {args.out_xlsx}")
    print(f"Compare rows: {len(compare_df)}")
    print(avg_df.to_string(index=False))


if __name__ == "__main__":
    main()
