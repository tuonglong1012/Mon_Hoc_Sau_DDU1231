import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn

import du_lieu
from tien_ich import danh_gia, dat_seed, do_chinh_xac_lop, du_doan, huan_luyen, khoi_tao_keras, luu_hinh, luu_ket_qua, nap, tham_so_dong_lenh, thiet_bi, tom_tat, ve_lich_su

NUM_CLASSES = 10
LR = 0.01
BATCH_SIZE = 128


class MnistMLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.flatten = nn.Flatten()
        self.fc1 = nn.Linear(28 * 28, 512)
        self.dropout1 = nn.Dropout(0.2)
        self.fc2 = nn.Linear(512, 512)
        self.dropout2 = nn.Dropout(0.2)
        self.fc3_10ways_softmax = nn.Linear(512, NUM_CLASSES)

    def dac_trung_fc2(self, x):
        x = self.dropout1(torch.relu(self.fc1(self.flatten(x))))
        return torch.relu(self.fc2(x))

    def forward(self, x):
        return self.fc3_10ways_softmax(self.dropout2(self.dac_trung_fc2(x)))


def ve_du_doan(mo_hinh, x_test, y_test, rng, duong_dan):
    chon = rng.choice(x_test.shape[0], size=6, replace=False)
    xac_suat = torch.softmax(du_doan(mo_hinh, x_test[chon]), 1).numpy()
    fig, cac_ax = plt.subplots(1, 6, figsize=(13, 2.6))
    for ax, i, p in zip(cac_ax, chon, xac_suat):
        ax.imshow(x_test[i].reshape(28, 28), cmap="gray")
        ax.set_title(f"true = {y_test[i]}, pred = {p.argmax()}", fontsize=9)
        ax.axis("off")
    luu_hinh(fig, duong_dan)
    return xac_suat


if __name__ == "__main__":
    a = tham_so_dong_lenh("n1_mnist_mlp", 30)
    dat_seed(a.seed)
    (x_train, y_train), (x_test, y_test) = du_lieu.mnist(a.du_lieu, gia=a.nhanh)
    x_train = (x_train.reshape(-1, 28, 28).astype("float32") / 255)
    x_test = (x_test.reshape(-1, 28, 28).astype("float32") / 255)
    print(x_train.shape[0], "train samples")
    print(x_test.shape[0], "test samples")
    mo_hinh = khoi_tao_keras(MnistMLP()).to(thiet_bi())
    bang_tom_tat, so_tham_so = tom_tat(mo_hinh, torch.zeros(1, 28, 28, device=thiet_bi()))
    print(bang_tom_tat)
    ce = nn.CrossEntropyLoss()
    nap_train, nap_test = nap(x_train, y_train, BATCH_SIZE, True), nap(x_test, y_test, 1000, False)
    lich_su = huan_luyen(mo_hinh, nap_train, nap_test, ce, torch.optim.SGD(mo_hinh.parameters(), lr=LR), 1 if a.nhanh else a.epochs, do_chinh_xac_lop)
    diem = danh_gia(mo_hinh, nap_test, ce, do_chinh_xac_lop)
    print("Test loss:", diem["loss"])
    print("Test accuracy:", diem["acc"])
    xac_suat = ve_du_doan(mo_hinh, x_test, y_test, np.random.default_rng(a.seed), a.ra / "du_doan.png")
    mau = torch.as_tensor(x_test[:1]).to(thiet_bi())
    mo_hinh.eval()
    with torch.no_grad():
        y_feat, y_pred = mo_hinh.dac_trung_fc2(mau), torch.softmax(mo_hinh(mau), 1)
    print("input", tuple(mau.shape), "-> fc2", tuple(y_feat.shape), "+ output", tuple(y_pred.shape), "sum =", float(y_pred.sum()))
    ve_lich_su(lich_su, a.ra / "lich_su.png", "MNIST MLP (PyTorch)")
    luu_ket_qua(a.ra, {"lich_su": lich_su, "test": diem, "so_tham_so": so_tham_so, "tom_tat": bang_tom_tat, "tong_xac_suat": float(xac_suat.sum(1).mean()), "fc2_shape": list(y_feat.shape)})
