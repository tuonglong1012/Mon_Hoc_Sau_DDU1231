import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn

import du_lieu
from tien_ich import (ADAM_EPS_KERAS, danh_gia, dat_seed, du_doan, huan_luyen, khoi_tao_keras, luu_hinh, luu_ket_qua, nap,
                      tham_so_dong_lenh, thiet_bi, tom_tat, ve_lich_su)

N_CLASSES = 7
KERNEL = 3
IMG_H = IMG_W = 96
LR = 0.0001
BATCH_SIZE = 8
MAU_LOP = [[0, 0, 0], [0, 0, 0.5], [0, 0.5, 0], [0.5, 0, 0], [0.5, 0, 0.5], [0.5, 0.5, 0], [1, 1, 1]]
TEN_LOP = ["palm", "finger 1", "finger 2", "finger 3", "finger 4", "finger 5", "background"]
MA_HOA = [[64, 64], [128, 128], [256, 256, 256], [512, 512, 512], [512, 512, 512]]
GIAI_MA = [[512, 512, 512], [512, 512, 256], [256, 256, 128], [128, 64], [64]]


def conv_bn_relu(vao, ra):
    return [nn.Conv2d(vao, ra, KERNEL, padding="same"), nn.BatchNorm2d(ra), nn.ReLU()]


class SegNet(nn.Module):
    def __init__(self):
        super().__init__()
        lop, vao = [], 1
        for khoi in MA_HOA:
            for ra in khoi:
                lop += conv_bn_relu(vao, ra)
                vao = ra
            lop.append(nn.MaxPool2d(2))
        self.encoding_layers = nn.Sequential(*lop)
        lop = []
        for khoi in GIAI_MA:
            lop.append(nn.Upsample(scale_factor=2, mode="nearest"))
            for ra in khoi:
                lop += conv_bn_relu(vao, ra)
                vao = ra
        lop += [nn.Conv2d(vao, N_CLASSES, 1), nn.BatchNorm2d(N_CLASSES)]
        self.decoding_layers = nn.Sequential(*lop)

    def forward(self, x):
        return self.decoding_layers(self.encoding_layers(x))


def do_chinh_xac_diem_anh(dau_ra, y):
    return (dau_ra.argmax(1) == y).float().mean(dim=(1, 2)).sum().item()


def class_to_rgb(output_dis):
    return np.array(MAU_LOP)[output_dis]


def ve_mau(x, y, duong_dan, chi_so):
    fig, cac_ax = plt.subplots(1, N_CLASSES + 1, figsize=(18, 3))
    cac_ax[0].imshow(x[chi_so, 0], cmap="gray")
    cac_ax[0].set_title("depth")
    for k in range(N_CLASSES):
        cac_ax[k + 1].imshow(y[chi_so] == k, cmap="gray")
        cac_ax[k + 1].set_title(TEN_LOP[k])
    for ax in cac_ax:
        ax.axis("off")
    luu_hinh(fig, duong_dan)


def ve_du_doan(x, y, du_doan_lop, cac_chi_so, duong_dan):
    fig, cac_ax = plt.subplots(len(cac_chi_so), 3, figsize=(7.5, 2.6 * len(cac_chi_so)))
    for r, i in enumerate(cac_chi_so):
        cac_ax[r, 0].imshow(x[i, 0], cmap="gray")
        cac_ax[r, 1].imshow(class_to_rgb(y[i]))
        cac_ax[r, 2].imshow(class_to_rgb(du_doan_lop[r]))
        for c, ten in enumerate(("depth", "ground truth", "SegNet (PyTorch)")):
            cac_ax[r, c].set_title(ten, fontsize=9)
            cac_ax[r, c].axis("off")
    luu_hinh(fig, duong_dan)


if __name__ == "__main__":
    a = tham_so_dong_lenh("n5_segnet", 15)
    dat_seed(a.seed)
    x_train, y_train = du_lieu.phan_doan_tay(a.du_lieu, "train", IMG_H, gia=a.nhanh)
    x_test, y_test = du_lieu.phan_doan_tay(a.du_lieu, "test", IMG_H, gia=a.nhanh)
    x_train, x_test = x_train.transpose(0, 3, 1, 2).copy(), x_test.transpose(0, 3, 1, 2).copy()
    print("x_train:", x_train.shape, "y_train:", y_train.shape, "x_test:", x_test.shape, "y_test:", y_test.shape)
    ve_mau(x_test, y_test, a.ra / "du_lieu.png", min(1000, len(x_test) - 1))
    tan_suat = np.bincount(y_train.ravel(), minlength=N_CLASSES) / y_train.size
    mo_hinh = khoi_tao_keras(SegNet()).to(thiet_bi())
    bang_tom_tat, so_tham_so = tom_tat(mo_hinh, torch.zeros(1, 1, IMG_H, IMG_W, device=thiet_bi()))
    print(bang_tom_tat)
    ham_mat_mat = nn.CrossEntropyLoss()
    toi_uu = torch.optim.Adam(mo_hinh.parameters(), lr=LR, eps=ADAM_EPS_KERAS)
    nap_train = nap(x_train, y_train, BATCH_SIZE, True)
    nap_test = nap(x_test, y_test, BATCH_SIZE, False)
    gioi_han = 2 if a.nhanh else None
    lich_su = huan_luyen(mo_hinh, nap_train, nap_test, ham_mat_mat, toi_uu, 1 if a.nhanh else a.epochs,
                         do_chinh_xac=do_chinh_xac_diem_anh, so_batch_toi_da=gioi_han)
    diem = danh_gia(mo_hinh, nap_test, ham_mat_mat, do_chinh_xac_diem_anh, gioi_han)
    print("Test loss:", diem["loss"])
    print("Test accuracy:", diem["acc"])
    cac_chi_so = np.random.default_rng(a.seed).choice(len(x_test), 3, replace=False)
    du_doan_lop = du_doan(mo_hinh, x_test[cac_chi_so]).argmax(1).numpy()
    ve_du_doan(x_test, y_test, du_doan_lop, cac_chi_so, a.ra / "du_doan.png")
    tat_ca = du_doan(mo_hinh, x_test, 64).argmax(1).numpy() if not a.nhanh else du_doan_lop
    y_so = y_test if not a.nhanh else y_test[cac_chi_so]
    iou = []
    for k in range(N_CLASSES):
        giao = np.logical_and(tat_ca == k, y_so == k).sum()
        hop = np.logical_or(tat_ca == k, y_so == k).sum()
        iou.append(float(giao / hop) if hop else float("nan"))
    print("IoU per class:", [round(v, 4) for v in iou])
    ve_lich_su(lich_su, a.ra / "lich_su.png", "SegNet (PyTorch)")
    luu_ket_qua(a.ra, {"lich_su": lich_su, "test_loss": diem["loss"], "test_acc": diem["acc"], "iou": iou, "ten_lop": TEN_LOP,
                       "tan_suat_lop_train": tan_suat.tolist(), "so_tham_so": so_tham_so, "tom_tat": bang_tom_tat,
                       "so_mau": {"train": len(x_train), "test": len(x_test)}})
