# BTL03: Chuyển code Keras sang PyTorch

Võ Tường Long, MSSV 3123580023. Chuyển 13 notebook Keras trong `examples/` sang PyTorch, giữ nguyên kiến trúc, siêu tham số và cách đánh giá.

| Notebook Keras | File PyTorch | Nội dung |
|---|---|---|
| 0. Getting Started / getting_started | `n0_bat_dau.py` | Kiểm tra phiên bản, GPU |
| 0. Getting Started / Iris_Bayesian | `n0_iris_bayes.py` | Naive Bayes Gaussian trên Iris (tensor PyTorch) |
| 1. MLP / Func_apxm_MLP | `n1_xap_xi_ham_mlp.py` | Xấp xỉ hàm Gauss, khảo sát số mẫu, số nút ẩn, số epoch |
| 1. MLP / MNIST_MLP | `n1_mnist_mlp.py` | MLP phân loại MNIST |
| 2. CNN+MLP / 1_MNIST_CNN | `n2_mnist_cnn.py` | CNN phân loại MNIST |
| 2. CNN+MLP / 2_Human_Gender_CNN | `n2_gioi_tinh_cnn.py` | CNN nhận dạng giới tính (WIKI) |
| 2. CNN+MLP / 3_Emotion_Reg_CNN | `n2_cam_xuc_cnn.py` | CNN nhận dạng cảm xúc (FER2013) |
| 3. CNN+LSTM / MNIST_CNN_LSTM | `n3_mnist_cnn_lstm.py` | CNN + LSTM tính tổng chuỗi chữ số |
| 4. Training Utilities / 2_Human_Gender_CNN | `n4_gioi_tinh_tien_ich.py` | EarlyStopping, ReduceLROnPlateau, ModelCheckpoint, TensorBoard |
| 4. Training Utilities / 3_Emotion_Reg_CNN | `n4_cam_xuc_tang_cuong.py` | Tăng cường dữ liệu kiểu ImageDataGenerator + EarlyStopping |
| 5. Others / 1_segnet | `n5_segnet.py` | SegNet phân đoạn bàn tay từ ảnh độ sâu |
| 5. Others / 2_obj_detection | `n5_phat_hien_xe.py` | Phát hiện xe bằng mạng tích chập hoàn toàn |
| colab_getting_started | `n0_colab.py` | Thông tin máy, đọc ảnh, lưu và nạp checkpoint |

Dùng chung: `tien_ich.py` (khởi tạo trọng số kiểu Keras, vòng huấn luyện, callback, tăng cường dữ liệu, vẽ hình), `du_lieu.py` (nạp dữ liệu). Kết quả chạy trên Kaggle GPU ở `ket_qua/<tên file>/` (`ket_qua.json`, hình, nhật ký ở `ket_qua/nhat_ky/`).

## Cách chạy

```
pip install -r requirements.txt
py n2_mnist_cnn.py --du_lieu data --ra ket_qua
py n2_mnist_cnn.py --nhanh
```

- `--nhanh`: dữ liệu giả, 1 epoch, 2 batch (chạy thử trên CPU). `--epochs`, `--seed` (mặc định 2018).
- Dữ liệu trong `data/`: `mnist/` (tự tải), `wiki/*.npy` (giới tính), `fer2013.csv` (Kaggle `deadskull7/fer2013`), `segnet/`, `obj_detection/`.
- Chạy toàn bộ trên Kaggle: `kaggle/chay/` (kernel tự clone nhánh, tải dữ liệu, chạy lần lượt mọi file).
