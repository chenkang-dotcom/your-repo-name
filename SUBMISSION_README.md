# Source Code Submission Guide

This folder is a cleaned source-code submission package for the project.

## Included

- Core source code:
  - `run.py`
  - `models/`
  - `layers/`
  - `exp/`
  - `utils/`
  - `data/`
  - `scripts/`
- Project docs/dependencies:
  - `README.md`
  - `requirements.txt`

## Not Included

- Large datasets: `dataset/`
- Trained checkpoints: `checkpoints/`
- Generated outputs/logs:
  - `logs/`
  - `noise_results/`
  - `results/`
  - `test_results/`
  - `*.log`

## Environment

```bash
pip install -r requirements.txt
```

## Example run

```bash
python run.py --is_training 1 --lga
```

## Batch scripts used in this project

- `scripts/ETTh1_lga_rmg_batch.sh`
- `scripts/ETTh2_lga_rmg_batch.sh`
- `scripts/ETTm1_lga_rmg_batch.sh`
- `scripts/ETTm2_lga_rmg_batch.sh`
- `scripts/weather_lga_rmg_batch.sh`

By default, these scripts skip Excel export (`EXPORT_XLSX=0`) unless explicitly enabled.
