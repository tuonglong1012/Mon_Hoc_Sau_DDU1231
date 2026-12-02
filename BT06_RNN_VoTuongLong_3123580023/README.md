# BT06 - Mạng nơ-ron truy hồi (RNN)

Sinh viên: Võ Tường Long - MSSV: 3123580023

| File | Nội dung |
|---|---|
| `rnn_co_ban.py` | Hàm dùng chung: one-hot, softmax, lan truyền xuôi, BPTT, cập nhật trọng số, lưu hình |
| `bai3_do_thi_tinh_toan.py` | Bài 3: vẽ đồ thị tính toán RNN trải theo thời gian |
| `bai4_lan_truyen_nguoc.py` | Bài 4: bảng kích thước, kiểm tra gradient bằng sai phân, khảo sát vanishing / exploding |
| `bai5_mlp_mo_phong_rnn.py` | Bài 5: dựng MLP cho cùng đầu ra với RNN, đếm tham số theo độ dài chuỗi |
| `bai7_goodbye.py` | Bài 7: lan truyền xuôi, BPTT, cập nhật trọng số cho "Goo" -> "d", đối chiếu PyTorch |
| `tao_bao_cao.py` | Sinh báo cáo Word `BT06_RNN_VoTuongLong_3123580023.docx` ra thư mục cha của repo (không lưu trong git) |
| `hinh/` | Hình vẽ sinh ra từ các script |

Bài 1, 2, 6 là câu hỏi lý thuyết, trả lời trong báo cáo.

## Chạy

```bash
pip install -r requirements.txt
python bai3_do_thi_tinh_toan.py
python bai4_lan_truyen_nguoc.py
python bai5_mlp_mo_phong_rnn.py
python bai7_goodbye.py
python tao_bao_cao.py
```
