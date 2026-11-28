# Nhóm 18 – Phân loại món ăn Việt Nam từ ảnh bằng CNN

**Đề tài:** Phân loại món ăn Việt Nam từ ảnh bằng CNN: so sánh transfer learning với huấn luyện từ đầu và vai trò của tăng cường dữ liệu

**Môn:** Học sâu (Deep Learning) – DDU1231 – GV: Đỗ Như Tài – Trường Đại học Sài Gòn
**Thành viên:** Võ Tường Long – 3123580023 (nhóm trưởng, 100%)

## Câu hỏi nghiên cứu
- **RQ1:** Fine-tune ResNet-18 pretrained (ImageNet) có tăng Macro-F1 so với cùng ResNet-18 huấn luyện từ đầu không; khoảng cách thay đổi thế nào khi chỉ còn 20% dữ liệu train?
- **RQ2:** Augmentation và fine-tune toàn bộ backbone (so với chỉ head) đóng góp bao nhiêu vào Macro-F1?

| Mã | Thí nghiệm | Thay đổi duy nhất | RQ | Seed |
|---|---|---|---|---|
| E0 | Baseline: CNN nhỏ tự thiết kế (4 khối conv) | – | RQ1 | 42 |
| E1 | Full: ResNet-18 pretrained + fine-tune toàn bộ + augmentation | – | RQ1, RQ2 | 42, 43, 44 |
| E2 | −pretrained (scratch) | pretrained | RQ1 | 42, 43, 44 |
| E3 | −augmentation | augmentation | RQ2 | 42, 43, 44 |
| E4 | Đóng băng backbone, chỉ train head | fine-tune | RQ2 | 42 |
| E5 | E1 với 20% train | lượng dữ liệu | RQ1 | 42 |
| E6 | E2 với 20% train | lượng dữ liệu | RQ1 | 42 |

Cố định: cùng split, ảnh 224×224, AdamW (lr 1e-3, weight decay 0.05), OneCycle, label smoothing 0.1, batch 64, tối đa 15 epoch, early stopping theo Macro-F1 val (kiên nhẫn 4), mixed precision. Test chỉ dùng đánh giá cuối.

## Dữ liệu
- **30VNFoods** – 25 136 ảnh, 30 món – Kaggle [`quandang/vietnamese-foods`](https://www.kaggle.com/datasets/quandang/vietnamese-foods), giấy phép CC BY-NC-SA 4.0. Bài báo gốc: [IEEE 9530774](https://ieeexplore.ieee.org/abstract/document/9530774), GitHub [ds4v/30VNFoods](https://github.com/ds4v/30VNFoods).
- Giữ Train / Validate / Test gốc; loại ảnh lỗi và ảnh gần trùng (dHash 64 bit, Hamming ≤ 3) theo thứ tự ưu tiên test > val > train → [du_lieu_chia/chia_du_lieu.csv](du_lieu_chia/chia_du_lieu.csv) (cột `tap`, `ly_do_loai`, `trung_voi`, `tap_con` cho tập 20%).

## Cấu trúc
| File | Nội dung |
|---|---|
| `cau_hinh.py` | Hằng số, siêu tham số, ma trận thí nghiệm E0–E6, kế hoạch seed |
| `tach_du_lieu.py` | Liệt kê ảnh, kiểm ảnh lỗi, lọc trùng dHash, chia tập, tập con 20% |
| `eda.py` | Phân bố lớp, kích thước ảnh, ảnh mẫu, ví dụ trùng lặp |
| `du_lieu.py` | Bộ nhớ đệm ảnh 256×256 (memmap), Dataset, augmentation |
| `mo_hinh.py` | CNN nhỏ, ResNet-18 (pretrained / scratch / đóng băng) |
| `huan_luyen.py` | Vòng huấn luyện, early stopping, checkpoint, log CSV, đo độ trễ |
| `danh_gia.py` | Accuracy, Macro-F1, Balanced Accuracy, Top-5, ma trận nhầm lẫn |
| `chay_thi_nghiem.py` | Chạy các thí nghiệm theo mã + seed, tổng hợp `tong_hop.csv` |
| `kaggle/eda_chia/` | Kernel Kaggle chạy tách dữ liệu + EDA |
| `kaggle/huan_luyen/` | Kernel Kaggle GPU chạy huấn luyện |
| `du_lieu_chia/` | File chia dữ liệu + thống kê |
| `hinh/` | Hình EDA, biểu đồ |
| `ket_qua/` | Log, kết quả từng thí nghiệm (checkpoint không đưa lên GitHub) |

## Tái lập
Môi trường: Kaggle Notebook, GPU NVIDIA T4, Python 3, PyTorch (bản có sẵn của Kaggle). Seed ghi trong `cau_hinh.py`.

```bash
pip install -r requirements.txt
python tach_du_lieu.py --du_lieu <thu_muc_dataset>
python eda.py --du_lieu <thu_muc_dataset>
python chay_thi_nghiem.py --du_lieu <thu_muc_dataset>
python chay_thi_nghiem.py --du_lieu <thu_muc_dataset> --thi_nghiem E1 --seed 42
```

Chạy trên Kaggle từ máy cá nhân (cần `~/.kaggle/kaggle.json`):
```bash
kaggle kernels push -p kaggle/eda_chia
kaggle kernels push -p kaggle/huan_luyen --accelerator NvidiaTeslaT4
kaggle kernels output vtnglong/nhom18-mon-an-vn-huan-luyen -p ket_qua_kaggle
```

## Ghi nhận
Mã nguồn được viết với hỗ trợ của công cụ AI (Claude); sinh viên kiểm tra, chạy và phân tích kết quả.
