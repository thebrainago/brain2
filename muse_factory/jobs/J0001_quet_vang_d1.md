# J0001 — Quét tín hiệu vàng D1 (vang/ma/chay_quet.py D1), ~675 tổ hợp

- id: J0001
- loai: backtest
- status: todo
- tai_khoan: 
- uu_tien: 1
- uoc_tinh_usage: 8-12%
- tao: 2026-12-14
- ket_qua_mong_doi: bảng quét D1 không swap + top có swap + SUMMARY.md

## Mục tiêu
Chạy lại toàn bộ lượt quét tín hiệu vàng trên khung D1 của repo brain2 trong **bản sao riêng trên máy Muse** (script ghi đè `vang/ket_qua` và `vang/bao_cao`, nên chỉ chạy trong clone của bạn), rồi nộp các bảng kết quả + một bản tóm tắt để phía nhận đối chiếu với kết quả đã có.

## Dữ liệu & mã
- Repo công khai https://github.com/thebrainago/brain2 — chỉ cần các thư mục `vang`, `reports/mt5_v27/gia_xm`, `muse_factory`:
  `git clone --depth 1 --filter=blob:none --sparse https://github.com/thebrainago/brain2.git brain2_work && cd brain2_work && git sparse-checkout set vang reports/mt5_v27/gia_xm muse_factory`
- Dữ liệu D1 vàng: `reports/mt5_v27/gia_xm/GOLD_i_D1.csv` (khoảng 240 KB). Khung D1 không cần M5/M1 parquet.

## Các bước
1. Tạo môi trường: `python3 -m venv /work/venv && . /work/venv/bin/activate && pip install numpy pandas scipy numba` (cần domain pypi.org / files.pythonhosted.org — chạm ở preflight).
2. Ghi lại: `git rev-parse HEAD` (commit brain2), `python --version`, `pip freeze | grep -i -E "numpy|pandas|numba|scipy"` vào NOTES.md.
3. Chạy trong clone: `cd brain2_work && nohup python -m vang.ma.chay_quet D1 > /work/quet_D1.log 2>&1 &`. Chờ bằng `sleep 300` giữa các lần kiểm tra. Lần chạy đầu của numba biên dịch chậm — bình thường. Nếu lỗi do phiên bản numpy/pandas: sửa tối thiểu (ghi lại thành `/work/out/sua_ma.patch` bằng `git diff`), **không** sửa logic quét.
4. Khi xong, copy vào `/work/out/`: toàn bộ `vang/ket_qua/quet_D1_khong_swap.csv`, `quet_gop_khong_swap_*.csv`, `quet_top_co_swap_*.csv`, `tom_tat.json`, `vang/bao_cao/QUET_TIN_HIEU.md`, `QUET_TOP_CO_SWAP.md`, và `quet_D1.log` (đổi đuôi .log là được). Mỗi file ≤ 5 MB; nếu lớn hơn thì nén bằng cách chỉ giữ top 2000 dòng theo chỉ số chính + ghi rõ trong NOTES.
5. Viết `SUMMARY.md` (≤ 60 dòng, tiếng Việt): số tổ hợp đã chạy, thời gian chạy, dòng "mua và giữ" làm mốc, **top 15 tổ hợp** theo chỉ số điều chỉnh rủi ro mà file CSV có (nêu rõ cột bạn dùng), số tổ hợp vượt mốc mua-giữ sau phí, và cảnh báo quét nhiều tổ hợp trên cùng dữ liệu (thiên lệch chọn lọc/overfit; kết quả này **chưa** phải bằng chứng lợi thế).
6. Hand-in theo phần HAND-IN (loại `backtest`; `--input "brain2|git https://github.com/thebrainago/brain2@<commit>"`).

## Tiêu chí hoàn thành
- CSV quét D1 có khoảng 675 dòng tổ hợp (ghi số thực tế).
- SUMMARY.md + NOTES.md + MANIFEST hợp lệ trên repo muse.

## Giới hạn
Không cài MT5. Không chạy các khung H1/M15/M5 (cần dữ liệu nặng không có trên máy). Không sửa brain2.
