import time

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn

import du_lieu
from tien_ich import dat_seed, khoi_tao_keras, luu_hinh, luu_ket_qua, tham_so_dong_lenh, thiet_bi, tom_tat, ve_lich_su

MAX_TO_ADD = 8
SIZE = 28
SEED_DU_LIEU = 2018
LR = 0.01
BATCH_SIZE = 128


def tao_chuoi(so_mau, so_anh_goc, nhan_goc):
    chi_so = np.full((so_mau, MAX_TO_ADD), -1, dtype=np.int64)
    tong = np.zeros(so_mau, dtype=np.float32)
    for i in range(so_mau):
        num_to_add = int(np.ceil(np.random.rand() * MAX_TO_ADD))
        indices = np.random.choice(so_anh_goc, size=num_to_add)
        chi_so[i, :num_to_add] = indices
        tong[i] = np.sum(nhan_goc[indices])
    return chi_so, tong


class BoNapChuoi:
    def __init__(self, anh_goc, chi_so, tong, batch_size, xao_tron):
        tb = thiet_bi()
        self.anh = torch.as_tensor(anh_goc, dtype=torch.float32, device=tb)
        self.chi_so = torch.as_tensor(chi_so, device=tb)
        self.tong = torch.as_tensor(tong, device=tb)
        self.batch_size, self.xao_tron = batch_size, xao_tron

    def lay(self, chon):
        idx = self.chi_so[chon]
        x = self.anh[idx.clamp(min=0)] * (idx >= 0).float()[..., None, None]
        return x.unsqueeze(2), self.tong[chon]

    def __iter__(self):
        n = len(self.tong)
        thu_tu = torch.randperm(n, device=self.tong.device) if self.xao_tron else torch.arange(n, device=self.tong.device)
        for i in range(0, n, self.batch_size):
            yield self.lay(thu_tu[i : i + self.batch_size])


class TimeDistributedCNN(nn.Module):
    def __init__(self):
        super().__init__()
        cac_lop = []
        for k, (vao, ra) in enumerate(((1, 64), (64, 128), (128, 256)), 1):
            cac_lop += [nn.Conv2d(vao, ra, 3, padding="same"), nn.ReLU(), nn.MaxPool2d(2), nn.Dropout(0.2)]
        self.cnn = nn.Sequential(*cac_lop, nn.Flatten())

    def forward(self, x):
        b, t = x.shape[:2]
        return self.cnn(x.reshape(b * t, *x.shape[2:])).reshape(b, t, -1)


class MnistCNNLSTM(nn.Module):
    def __init__(self):
        super().__init__()
        self.time_distributed_cnn = TimeDistributedCNN()
        self.lstm1 = nn.LSTM(256 * 3 * 3, 128, batch_first=True)
        self.lstm2 = nn.LSTM(128, 128, batch_first=True)
        self.lstm_dropout = nn.Dropout(0.22)
        self.fc_out = nn.Linear(128, 1)

    def forward(self, x):
        x = self.time_distributed_cnn(x)
        x, _ = self.lstm1(x)
        x, _ = self.lstm2(x)
        return self.fc_out(self.lstm_dropout(x[:, -1])).squeeze(1)


def mot_vong(mo_hinh, bo_nap, ham_mat_mat, toi_uu=None, so_batch_toi_da=None):
    mo_hinh.train(toi_uu is not None)
    tong, n = 0.0, 0
    with torch.set_grad_enabled(toi_uu is not None):
        for i, (x, y) in enumerate(bo_nap):
            if so_batch_toi_da and i >= so_batch_toi_da:
                break
            loss = ham_mat_mat(mo_hinh(x), y)
            if toi_uu:
                toi_uu.zero_grad(set_to_none=True)
                loss.backward()
                toi_uu.step()
            tong += loss.item() * len(y)
            n += len(y)
    return tong / n


def ve_vi_du(mo_hinh, bo_nap, chon, duong_dan):
    x, y = bo_nap.lay(torch.as_tensor(chon, device=thiet_bi()))
    mo_hinh.eval()
    with torch.no_grad():
        uoc = mo_hinh(x).cpu().numpy()
    x = x.cpu().numpy()
    fig, cac_ax = plt.subplots(len(chon), MAX_TO_ADD, figsize=(12, 1.7 * len(chon)))
    for r in range(len(chon)):
        for c in range(MAX_TO_ADD):
            cac_ax[r, c].imshow(x[r, c, 0], cmap="gray")
            cac_ax[r, c].axis("off")
        cac_ax[r, 0].set_title(f"actual = {int(y[r])}, estimated = {uoc[r]:.3f}", fontsize=9, loc="left")
    luu_hinh(fig, duong_dan)
    return [{"thuc": float(y[r]), "uoc_luong": float(uoc[r])} for r in range(len(chon))]


if __name__ == "__main__":
    a = tham_so_dong_lenh("n3_mnist_cnn_lstm", 30)
    dat_seed(a.seed)
    (x_raw_train, y_train_temp), (x_raw_test, y_test_temp) = du_lieu.mnist(a.du_lieu, gia=a.nhanh)
    x_raw_train, x_raw_test = x_raw_train.astype("float32") / 255, x_raw_test.astype("float32") / 255
    np.random.seed(SEED_DU_LIEU)
    cs_train, y_train = tao_chuoi(len(x_raw_train), len(x_raw_train), y_train_temp)
    cs_test, y_test = tao_chuoi(len(x_raw_test), len(x_raw_test), y_test_temp)
    print("x_train shape:", (len(y_train), MAX_TO_ADD, 1, SIZE, SIZE), "y_train shape:", y_train.shape)
    print("x_test shape:", (len(y_test), MAX_TO_ADD, 1, SIZE, SIZE), "y_test shape:", y_test.shape)
    nap_train = BoNapChuoi(x_raw_train, cs_train, y_train, BATCH_SIZE, True)
    nap_test = BoNapChuoi(x_raw_test, cs_test, y_test, 512, False)
    mo_hinh = khoi_tao_keras(MnistCNNLSTM()).to(thiet_bi())
    bang_tom_tat, so_tham_so = tom_tat(mo_hinh, torch.zeros(1, MAX_TO_ADD, 1, SIZE, SIZE, device=thiet_bi()))
    print(bang_tom_tat)
    mae = nn.L1Loss()
    toi_uu = torch.optim.SGD(mo_hinh.parameters(), lr=LR)
    so_epoch = 1 if a.nhanh else a.epochs
    gioi_han = 2 if a.nhanh else None
    lich_su = {"loss": [], "val_loss": []}
    bat_dau = time.time()
    for ep in range(1, so_epoch + 1):
        t0 = time.time()
        lich_su["loss"].append(mot_vong(mo_hinh, nap_train, mae, toi_uu, gioi_han))
        lich_su["val_loss"].append(mot_vong(mo_hinh, nap_test, mae, None, gioi_han))
        print(f"Epoch {ep}/{so_epoch} - {time.time() - t0:.1f}s - loss: {lich_su['loss'][-1]:.4f} - val_loss: {lich_su['val_loss'][-1]:.4f}", flush=True)
    lich_su["thoi_gian_phut"] = (time.time() - bat_dau) / 60
    print("> training time is %.4f minutes" % lich_su["thoi_gian_phut"])
    diem = mot_vong(mo_hinh, nap_test, mae, None, gioi_han)
    print("Mean absolute error of testing set:", diem)
    vi_du = ve_vi_du(mo_hinh, nap_test, np.random.default_rng(a.seed).choice(len(y_test), 4, replace=False), a.ra / "vi_du.png")
    ve_lich_su(lich_su, a.ra / "lich_su.png", "MNIST CNN + LSTM, MAE (PyTorch)")
    luu_ket_qua(a.ra, {"lich_su": lich_su, "test_mae": diem, "so_tham_so": so_tham_so, "tom_tat": bang_tom_tat, "vi_du": vi_du,
                       "mae_doan_trung_binh": float(np.abs(y_test - y_train.mean()).mean())})
