import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
from scipy.stats import multivariate_normal

from tien_ich import danh_gia, dat_seed, huan_luyen, khoi_tao_keras, luu_hinh, luu_ket_qua, nap, tham_so_dong_lenh, thiet_bi

TOT_TRAIN = 1001
LR = 0.01
BATCH_SIZE = 128


def luoi_gauss(A):
    x1, x2 = np.mgrid[-3.0:3.0:A, -3.0:3.0:A]
    x1x2 = np.column_stack([x1.flat, x2.flat])
    y = multivariate_normal.pdf(x1x2, mean=np.array([0.0, 0.0]), cov=np.diag([1, 1])).reshape(x1.shape)
    return x1, x2, x1x2.astype(np.float32), y.flatten().astype(np.float32)


class GaussMLP(nn.Module):
    def __init__(self, B=16):
        super().__init__()
        self.fc = nn.Linear(2, B)
        self.gauss_apxm = nn.Linear(B, 1)

    def forward(self, x):
        return torch.sigmoid(self.gauss_apxm(torch.sigmoid(self.fc(x)))).squeeze(1)


def mot_lan(x_train, y_train, x_test, y_test, A, B, C, rng, nhanh):
    mo_hinh = khoi_tao_keras(GaussMLP(B)).to(thiet_bi())
    sel_indx = rng.choice(range(1, TOT_TRAIN), size=A, replace=False)
    mse = nn.MSELoss()
    huan_luyen(mo_hinh, nap(x_train[sel_indx], y_train[sel_indx], BATCH_SIZE, True), nap(x_test, y_test, 1024, False), mse,
               torch.optim.SGD(mo_hinh.parameters(), lr=LR), 2 if nhanh else C, in_ra=False)
    return danh_gia(mo_hinh, nap(x_train, y_train, 2048, False), mse)["loss"], danh_gia(mo_hinh, nap(x_test, y_test, 2048, False), mse)["loss"]


def ve_du_lieu(thu_muc):
    fig = plt.figure(figsize=(10, 4))
    for k, (A, ten) in enumerate(((32j, "training data"), (10j, "testing data"))):
        x1, x2, _, y = luoi_gauss(A)
        ax = fig.add_subplot(1, 2, k + 1, projection="3d")
        ax.plot_surface(x1, x2, y.reshape(x1.shape))
        ax.set_title(ten)
    return luu_hinh(fig, thu_muc / "du_lieu.png")


def ve_khao_sat(cac_kq, thu_muc):
    fig, cac_ax = plt.subplots(1, 3, figsize=(15, 3.8))
    for ax, (ten, nhan, kq) in zip(cac_ax, cac_kq):
        ax.plot(kq["gia_tri"], kq["train"], marker="o", label="training")
        ax.plot(kq["gia_tri"], kq["test"], marker="o", label="testing")
        ax.set_title(ten)
        ax.set_xlabel(nhan)
        ax.set_ylabel("Error (MSE)")
        ax.grid(alpha=0.3)
        ax.legend()
    if cac_kq[1][2]["gia_tri"]:
        cac_ax[1].set_xscale("log", base=2)
    return luu_hinh(fig, thu_muc / "khao_sat_ABC.png")


if __name__ == "__main__":
    a = tham_so_dong_lenh("n1_xap_xi_ham_mlp", 100)
    dat_seed(a.seed)
    rng = np.random.default_rng(a.seed)
    _, _, x_train, y_train = luoi_gauss(32j)
    _, _, x_test, y_test = luoi_gauss(10j)
    ve_du_lieu(a.ra)
    khao_sat = {}
    cac_A = list(range(100, TOT_TRAIN, 100))
    cac_B = [8, 16, 32, 64, 128, 256, 512]
    cac_C = list(range(10, 200, 10))
    if a.nhanh:
        cac_A, cac_B, cac_C = cac_A[:2], cac_B[:2], cac_C[:2]
    for ten, cac_gia_tri, cau_hinh in (("A", cac_A, lambda v: (v, 16, 100)), ("B", cac_B, lambda v: (800, v, 100)), ("C", cac_C, lambda v: (800, 128, v))):
        kq = {"gia_tri": [], "train": [], "test": []}
        for v in cac_gia_tri:
            tr, te = mot_lan(x_train, y_train, x_test, y_test, *cau_hinh(v), rng, a.nhanh)
            kq["gia_tri"].append(v)
            kq["train"].append(tr)
            kq["test"].append(te)
            print(f"{ten} = {v}: train MSE = {tr:.6f}, test MSE = {te:.6f}", flush=True)
        khao_sat[ten] = kq
    ve_khao_sat([("Number of training samples (A)", "#-samples", khao_sat["A"]), ("Number of hidden nodes (B)", "Number of hidden nodes", khao_sat["B"]), ("Number of epochs (C)", "Epochs", khao_sat["C"])], a.ra)
    luu_ket_qua(a.ra, khao_sat)
