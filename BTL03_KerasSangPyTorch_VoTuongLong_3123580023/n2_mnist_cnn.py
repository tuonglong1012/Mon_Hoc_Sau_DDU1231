from collections import OrderedDict

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
from sklearn.decomposition import PCA

import du_lieu
from n1_mnist_mlp import ve_du_doan
from tien_ich import danh_gia, dat_seed, do_chinh_xac_lop, du_doan, huan_luyen, khoi_tao_keras, luu_hinh, luu_ket_qua, nap, tham_so_dong_lenh, thiet_bi, tom_tat, ve_lich_su

NUM_CLASSES = 10
LR = 0.01
BATCH_SIZE = 128


def khoi_conv(vao, ra, ten, dropout=0.2):
    return [(f"conv{ten}", nn.Conv2d(vao, ra, 3, padding="same")), (f"relu{ten}", nn.ReLU()), (f"pool{ten}", nn.MaxPool2d(2)), (f"conv_dropout{ten}", nn.Dropout(dropout))]


class MnistCNN(nn.Module):
    def __init__(self):
        super().__init__()
        cac_lop = khoi_conv(1, 64, 1) + khoi_conv(64, 128, 2) + khoi_conv(128, 256, 3)
        self.conv = nn.Sequential(OrderedDict(cac_lop))
        self.flatten = nn.Flatten()
        self.fc1 = nn.Linear(256 * 3 * 3, 512)
        self.fc_dropout1 = nn.Dropout(0.2)
        self.fc2 = nn.Linear(512, 512)
        self.fc_dropout2 = nn.Dropout(0.2)
        self.fc3_10ways_softmax = nn.Linear(512, NUM_CLASSES)

    def dac_trung_pool3(self, x):
        return self.conv[:-1](x)

    def dac_trung_fc2(self, x):
        x = self.fc_dropout1(torch.relu(self.fc1(self.flatten(self.conv(x)))))
        return torch.relu(self.fc2(x))

    def forward(self, x):
        return self.fc3_10ways_softmax(self.fc_dropout2(self.dac_trung_fc2(x)))


class DacTrung(nn.Module):
    def __init__(self, mo_hinh, loai):
        super().__init__()
        self.mo_hinh, self.loai = mo_hinh, loai

    def forward(self, x):
        if self.loai == "fc2":
            return self.mo_hinh.dac_trung_fc2(x)
        return self.mo_hinh.dac_trung_pool3(x).mean(dim=(2, 3))


def ve_pca(cac_dac_trung, nhan, duong_dan):
    fig, cac_ax = plt.subplots(1, len(cac_dac_trung), figsize=(6 * len(cac_dac_trung), 5.4))
    ket_qua = {}
    for ax, (ten, dt) in zip(cac_ax, cac_dac_trung):
        pca = PCA(n_components=2)
        z = pca.fit_transform(dt)
        diem = ax.scatter(z[:, 0], z[:, 1], c=nhan, cmap="viridis", s=1, alpha=0.5)
        ax.set_title(f"{ten} {dt.shape[1]}-D → PCA 2-D", fontsize=11)
        ax.set_xlabel("PC1")
        ax.set_ylabel("PC2")
        ket_qua[ten] = {"so_chieu": int(dt.shape[1]), "phuong_sai_giai_thich": pca.explained_variance_ratio_.round(4).tolist()}
    fig.colorbar(diem, ax=cac_ax, label="digit", fraction=0.02)
    luu_hinh(fig, duong_dan)
    return ket_qua


if __name__ == "__main__":
    a = tham_so_dong_lenh("n2_mnist_cnn", 30)
    dat_seed(a.seed)
    (x_train, y_train), (x_test, y_test) = du_lieu.mnist(a.du_lieu, gia=a.nhanh)
    x_train = x_train.reshape(-1, 1, 28, 28).astype("float32") / 255
    x_test = x_test.reshape(-1, 1, 28, 28).astype("float32") / 255
    print(x_train.shape[0], "train samples")
    print(x_test.shape[0], "test samples")
    print("one-hot of 2 with 3 classes:", np.eye(3)[2])
    mo_hinh = khoi_tao_keras(MnistCNN()).to(thiet_bi())
    bang_tom_tat, so_tham_so = tom_tat(mo_hinh, torch.zeros(1, 1, 28, 28, device=thiet_bi()))
    print(bang_tom_tat)
    ce = nn.CrossEntropyLoss()
    nap_test = nap(x_test, y_test, 1000, False)
    lich_su = huan_luyen(mo_hinh, nap(x_train, y_train, BATCH_SIZE, True), nap_test, ce, torch.optim.SGD(mo_hinh.parameters(), lr=LR), 1 if a.nhanh else a.epochs, do_chinh_xac_lop)
    diem = danh_gia(mo_hinh, nap_test, ce, do_chinh_xac_lop)
    print("Test loss:", diem["loss"])
    print("Test accuracy:", diem["acc"])
    ve_du_doan(mo_hinh, x_test, y_test, np.random.default_rng(a.seed), a.ra / "du_doan.png")
    fc2 = du_doan(DacTrung(mo_hinh, "fc2"), x_train).numpy()
    gap = du_doan(DacTrung(mo_hinh, "gap"), x_train).numpy()
    print("fc2 features:", fc2.shape, "GAP(pool3) features:", gap.shape)
    pca = ve_pca([("Ảnh gốc", x_train.reshape(len(x_train), -1)), ("fc2", fc2), ("GAP(pool3)", gap)], y_train, a.ra / "pca.png")
    ve_lich_su(lich_su, a.ra / "lich_su.png", "MNIST CNN (PyTorch)")
    luu_ket_qua(a.ra, {"lich_su": lich_su, "test": diem, "so_tham_so": so_tham_so, "tom_tat": bang_tom_tat, "pca": pca})
