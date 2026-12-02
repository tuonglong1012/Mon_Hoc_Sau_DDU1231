from collections import OrderedDict

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn

import du_lieu
from tien_ich import ADAM_EPS_KERAS, danh_gia, dat_seed, do_chinh_xac_lop, du_doan, huan_luyen, khoi_tao_keras, luu_hinh, luu_ket_qua, nap, tham_so_dong_lenh, thiet_bi, tom_tat, ve_lich_su

NUM_CLASSES = 2
LR = 0.0001
BATCH_SIZE = 128
CAU_HINH_CONV = [(1, 16, 2), (16, 32, 3), (32, 64, 3), (64, 128, 3), (128, 256, 3)]


class GioiTinhCNN(nn.Module):
    def __init__(self):
        super().__init__()
        cac_lop = []
        for k, (vao, ra, so_conv) in enumerate(CAU_HINH_CONV, 1):
            for j in range(1, so_conv + 1):
                cac_lop += [(f"conv{k}_{j}", nn.Conv2d(vao if j == 1 else ra, ra, 3, padding="same")), (f"relu{k}_{j}", nn.ReLU())]
            cac_lop += [(f"pool{k}", nn.MaxPool2d(2)), (f"conv_dropout{k}", nn.Dropout(0.2))]
        self.conv = nn.Sequential(OrderedDict(cac_lop))
        self.mlp = nn.Sequential(OrderedDict([
            ("flatten", nn.Flatten()), ("fc1", nn.Linear(256 * 2 * 2, 1024)), ("relu_fc1", nn.ReLU()), ("fc_dropout1", nn.Dropout(0.2)),
            ("fc2", nn.Linear(1024, 1024)), ("relu_fc2", nn.ReLU()), ("fc_dropout2", nn.Dropout(0.2)),
            ("fc3_softmax", nn.Linear(1024, NUM_CLASSES)),
        ]))

    def forward(self, x):
        return self.mlp(self.conv(x))


def chuan_bi(a):
    x_train, y_train, x_test, y_test = du_lieu.gioi_tinh(a.du_lieu, gia=a.nhanh)
    doi = lambda x: np.ascontiguousarray(np.transpose(x, (0, 3, 1, 2))).astype("float32")
    return doi(x_train), y_train.argmax(1), doi(x_test), y_test.argmax(1)


def int2gender(num):
    return "female" if num == 0 else "male"


def ve_du_doan(mo_hinh, x_test, y_test, rng, duong_dan):
    chon = rng.choice(x_test.shape[0], size=6, replace=False)
    pred = du_doan(mo_hinh, x_test[chon]).argmax(1).numpy()
    fig, cac_ax = plt.subplots(1, 6, figsize=(13, 2.8))
    for ax, i, p in zip(cac_ax, chon, pred):
        ax.imshow(x_test[i, 0], cmap="gray")
        ax.set_title(f"true = {int2gender(y_test[i])}\npred = {int2gender(p)}", fontsize=9)
        ax.axis("off")
    luu_hinh(fig, duong_dan)


if __name__ == "__main__":
    a = tham_so_dong_lenh("n2_gioi_tinh_cnn", 30)
    dat_seed(a.seed)
    x_train, y_train, x_test, y_test = chuan_bi(a)
    print("x_train", x_train.shape, "x_test", x_test.shape, "pixel range", float(x_train.min()), float(x_train.max()))
    mo_hinh = khoi_tao_keras(GioiTinhCNN()).to(thiet_bi())
    bang_tom_tat, so_tham_so = tom_tat(mo_hinh, torch.zeros(1, 1, 64, 64, device=thiet_bi()))
    print(bang_tom_tat)
    ce = nn.CrossEntropyLoss()
    nap_test = nap(x_test, y_test, 512, False)
    toi_uu = torch.optim.Adam(mo_hinh.parameters(), lr=LR, eps=ADAM_EPS_KERAS)
    lich_su = huan_luyen(mo_hinh, nap(x_train, y_train, BATCH_SIZE, True), nap_test, ce, toi_uu, 1 if a.nhanh else a.epochs, do_chinh_xac_lop)
    diem = danh_gia(mo_hinh, nap_test, ce, do_chinh_xac_lop)
    print("Test loss:", diem["loss"])
    print("Test accuracy:", diem["acc"])
    ve_du_doan(mo_hinh, x_test, y_test, np.random.default_rng(a.seed), a.ra / "du_doan.png")
    ve_lich_su(lich_su, a.ra / "lich_su.png", "Human gender CNN (PyTorch)")
    luu_ket_qua(a.ra, {"lich_su": lich_su, "test": diem, "so_tham_so": so_tham_so, "tom_tat": bang_tom_tat, "so_train": len(y_train), "so_test": len(y_test)})
