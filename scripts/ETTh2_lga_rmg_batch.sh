#!/usr/bin/env bash
set -euo pipefail

export CUDA_VISIBLE_DEVICES="${CUDA_VISIBLE_DEVICES:-0}"

MODEL_NAME="PatchTST"
ROOT_PATH="./dataset/ETT-small/"
DATA_PATH="ETTh2.csv"
DATA_NAME="ETTh2"
SEQ_LEN=336
PRED_LENS=(96 192 336 720)

# You can override these from shell:
#   ITR=3 TRAIN_EPOCHS=30 BATCH_SIZE=128 bash scripts/ETTh2_lga_rmg_batch.sh
ITR="${ITR:-3}"
TRAIN_EPOCHS="${TRAIN_EPOCHS:-30}"
BATCH_SIZE="${BATCH_SIZE:-128}"
PATIENCE="${PATIENCE:-10}"
LR="${LR:-1e-3}"
GAMMA="${GAMMA:-1.0}"
RMG_MARGIN="${RMG_MARGIN:-1.0}"
EXPORT_XLSX="${EXPORT_XLSX:-0}"

mkdir -p logs noise_results

run_one_variant() {
  local pred_len="$1"
  local variant="$2"   # lga | rmg
  local model_id="ETTh2_${SEQ_LEN}_${pred_len}_${variant}"
  local extra_flags=""

  if [[ "$variant" == "rmg" ]]; then
    extra_flags="--rmg --gamma ${GAMMA} --rmg_margin ${RMG_MARGIN}"
  fi

  echo "============================================================"
  echo "[START] ${model_id} (train)"
  echo "============================================================"

  python -u run.py \
    --is_training 1 \
    --root_path "${ROOT_PATH}" \
    --data_path "${DATA_PATH}" \
    --model_id "${model_id}" \
    --model "${MODEL_NAME}" \
    --data "${DATA_NAME}" \
    --features M \
    --seq_len "${SEQ_LEN}" \
    --pred_len "${pred_len}" \
    --e_layers 3 \
    --enc_in 7 \
    --d_model 16 \
    --d_ff 128 \
    --n_heads 4 \
    --fc_dropout 0.3 \
    --dropout 0.3 \
    --lga \
    ${extra_flags} \
    --itr "${ITR}" \
    --eps 1e-2 \
    --d_G 32 \
    --batch_size "${BATCH_SIZE}" \
    --train_epochs "${TRAIN_EPOCHS}" \
    --patience "${PATIENCE}" \
    --schedulefree \
    --learning_rate "${LR}" \
    | tee "logs/${model_id}_train.log"

  echo "============================================================"
  echo "[START] ${model_id} (noise test)"
  echo "============================================================"

  python -u run.py \
    --is_training 0 \
    --test_noise \
    --root_path "${ROOT_PATH}" \
    --data_path "${DATA_PATH}" \
    --model_id "${model_id}" \
    --model "${MODEL_NAME}" \
    --data "${DATA_NAME}" \
    --features M \
    --seq_len "${SEQ_LEN}" \
    --pred_len "${pred_len}" \
    --e_layers 3 \
    --enc_in 7 \
    --d_model 16 \
    --d_ff 128 \
    --n_heads 4 \
    --fc_dropout 0.3 \
    --dropout 0.3 \
    --lga \
    ${extra_flags} \
    --itr "${ITR}" \
    --eps 1e-2 \
    --d_G 32 \
    --batch_size "${BATCH_SIZE}" \
    --schedulefree \
    --learning_rate "${LR}" \
    | tee "logs/${model_id}_noise.log"
}

for pred_len in "${PRED_LENS[@]}"; do
  run_one_variant "${pred_len}" "lga"
  run_one_variant "${pred_len}" "rmg"
done

if [[ "${EXPORT_XLSX}" == "1" ]]; then
  python scripts/export_etth1_lga_rmg_summary.py \
    --dataset ETTh2 \
    --seq-len 336 \
    --noise-dir noise_results \
    --out-xlsx noise_results/ETTh2_LGA_vs_RMG_all_horizons.xlsx
  echo "Done. Summary Excel: noise_results/ETTh2_LGA_vs_RMG_all_horizons.xlsx"
else
  echo "Done. EXPORT_XLSX=0 so skipped Excel export."
fi
