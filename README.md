# RMG-LGA Course Project

This repository is our machine learning course project based on LGA (Local Geometry Attention) for robust time series forecasting.

## Project Goal

We reproduce the LGA baseline and add a small innovation named **RMG-LGA** to improve robustness under realistic corruptions (shift, spike, combined).

## Our Innovation: RMG-LGA

Compared with original LGA score, we add a margin-based penalty:

`score = -d_i - gamma * max(0, d_i - m)`

- `d_i`: query-key local geometry distance
- `gamma`: penalty strength
- `m` (`rmg_margin`): margin threshold

Intuition: keys far from local geometry center receive stronger suppression.

## Main Code Changes

- `layers/PatchTST_backbone.py`
  - Added RMG score branch in `LGA`
  - Added `compute_mahalanobis_distance` and `compute_rmg_attention`
- `models/PatchTST.py`
  - Passes `rmg`, `gamma`, `rmg_margin` into backbone
- `run.py`
  - Added CLI args: `--rmg`, `--gamma`, `--rmg_margin`

## Environment

```bash
pip install -r requirements.txt
```

For Excel summary export:

```bash
pip install openpyxl
```

## Data Layout

Expected dataset structure:

```text
dataset/
├── ETT-small/
│   ├── ETTh1.csv
│   ├── ETTh2.csv
│   ├── ETTm1.csv
│   └── ETTm2.csv
├── weather/
│   └── weather.csv
└── electricity/
    └── electricity.csv
```

## Run Experiments

Single run example:

```bash
python run.py --is_training 1 --model PatchTST --data ETTh1 --root_path ./dataset/ETT-small/ --data_path ETTh1.csv --seq_len 336 --pred_len 96 --enc_in 7 --lga --rmg --gamma 2.0 --rmg_margin 1.0
```

Batch scripts (all horizons, LGA vs RMG):

- `scripts/ETTh1_lga_rmg_batch.sh`
- `scripts/ETTh2_lga_rmg_batch.sh`
- `scripts/ETTm1_lga_rmg_batch.sh`
- `scripts/ETTm2_lga_rmg_batch.sh`
- `scripts/weather_lga_rmg_batch.sh`

Tip: use `EXPORT_XLSX=0` during long runs to avoid export dependency interruptions.

## Export Result Summary

Per-dataset summary:

```bash
python scripts/export_etth1_lga_rmg_summary.py --dataset ETTh1 --seq-len 336 --noise-dir noise_results --out-xlsx noise_results/ETTh1_LGA_vs_RMG_all_horizons.xlsx
```

Project-level merged summary:

`noise_results/LGA_vs_RMG_master_summary.xlsx`

## Acknowledgement

This project is built on top of the official LGA implementation and related open-source time-series forecasting codebases.
