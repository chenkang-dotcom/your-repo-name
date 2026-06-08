export CUDA_VISIBLE_DEVICES=0

model_name=PatchTST

# RMG-LGA on ETTh1 (336 -> 96), for quick TSRBench validation
python -u run.py \
  --is_training 1 \
  --root_path ./dataset/ETT-small/ \
  --data_path ETTh1.csv \
  --model_id ETTh1_336_96_rmg \
  --model $model_name \
  --data ETTh1 \
  --features M \
  --seq_len 336 \
  --pred_len 96 \
  --e_layers 3 \
  --enc_in 7 \
  --d_model 16 \
  --d_ff 128 \
  --n_heads 4 \
  --fc_dropout 0.3 \
  --dropout 0.3 \
  --des 'RMG-LGA' \
  --lga \
  --rmg \
  --gamma 1.0 \
  --rmg_margin 1.0 \
  --itr 1 \
  --eps 1e-2 \
  --d_G 32 \
  --batch_size 128 \
  --train_epochs 100 \
  --patience 10 \
  --schedulefree \
  --learning_rate 1e-3

# TSRBench noise test (shift / spike / combined)
python -u run.py \
  --is_training 0 \
  --test_noise \
  --root_path ./dataset/ETT-small/ \
  --data_path ETTh1.csv \
  --model_id ETTh1_336_96_rmg \
  --model $model_name \
  --data ETTh1 \
  --features M \
  --seq_len 336 \
  --pred_len 96 \
  --e_layers 3 \
  --enc_in 7 \
  --d_model 16 \
  --d_ff 128 \
  --n_heads 4 \
  --fc_dropout 0.3 \
  --dropout 0.3 \
  --des 'RMG-LGA' \
  --lga \
  --rmg \
  --gamma 1.0 \
  --rmg_margin 1.0 \
  --itr 1 \
  --eps 1e-2 \
  --d_G 32 \
  --batch_size 128 \
  --schedulefree \
  --learning_rate 1e-3
