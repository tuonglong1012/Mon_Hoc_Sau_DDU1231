from collections import OrderedDict

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn

import du_lieu
from tien_ich import ADAM_EPS_KERAS, danh_gia, dat_seed, do_chinh_xac_lop, du_doan, huan_luyen, khoi_tao_keras, luu_hinh, luu_ket_qua, nap, tham_so_dong_lenh, thiet_bi, tom_tat, ve_lich_su

NUM_CLASSES = 7
LR = 0.0001
BATCH_SIZE = 128
CAM_XUC = ["angry", "disgust", "fear", "happy", "sad", "surprise", "neutral"]


def conv(ten, vao, ra, padding):
    return [(ten, nn.Conv2d(vao, ra, 3, padding=padding)), (f"relu_{ten}", nn.ReLU())]


class CamXucCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(OrderedDict(
            conv("conv1_1", 1, 64, "same") + conv("conv1_2", 64, 64, "valid")
            + [("pool1", nn.MaxPool2d(2)), ("conv_dropout1", nn.Dropout(0.25))]
            + conv("conv2_1", 64, 128, "same") + conv("conv2_2", 128, 128, "valid") + conv("conv2_3", 128, 218, "same") + conv("conv2_4", 218, 218, "valid")
            + [("pool2", nn.MaxPool2d(2)), ("conv_dropout2", nn.Dropout(0.25)), ("flatten", nn.Flatten()),
               ("fc1", nn.Linear(218 * 9 * 9, 1024)), ("relu_fc1", nn.ReLU()), ("fc_dropout1", nn.Dropout(0.5)),
               ("fc3_7ways_softmax", nn.Linear(1024, NUM_CLASSES))]
        ))

    def forward(self, x):
        return self.net(x)


def chuan_bi(a):
    x_tr, y_tr, x_te, y_te = du_lieu.cam_xuc(a.du_lieu, gia=a.nhanh)
    doi = lambda x: np.ascontiguousarray(np.transpose(x, (0, 3, 1, 2))).astype("float32")
    return doi(x_tr), y_tr.argmax(1), doi(x_te), y_te.argmax(1)


def get_emotion(chi_so):
    return CAM_XUC[int(chi_so)]


def ve_du_doan(mo_hinh, x_test, y_test, rng, duong_dan):
    chon = rng.choice(x_test.shape[0], size=6, replace=False)
    pred = du_doan(mo_hinh, x_test[chon]).argmax(1).numpy()
    fig, cac_ax = plt.subplots(1, 6, figsize=(13, 2.8))
    for ax, i, p in zip(cac_ax, chon, pred):
        ax.imshow(x_test[i, 0], cmap="gray")
        ax.set_title(f"true = {get_emotion(y_test[i])}\npred = {get_emotion(p)}", fontsize=9)
        ax.axis("off")
    luu_hinh(fig, duong_dan)


def ma_tran_nham_lan(mo_hinh, x_test, y_test):
    pred = du_doan(mo_hinh, x_test).argmax(1).numpy()
    M = np.zeros((NUM_CLASSES, NUM_CLASSES), dtype=int)
    np.add.at(M, (y_test, pred), 1)
    return M.tolist()


if __name__ == "__main__":
    a = tham_so_dong_lenh("n2_cam_xuc_cnn", 15)
    dat_seed(a.seed)
    x_train, y_train, x_test, y_test = chuan_bi(a)
    print("x_training", x_train.shape, "x_testing", x_test.shape)
    mo_hinh = khoi_tao_keras(CamXucCNN()).to(thiet_bi())
    bang_tom_tat, so_tham_so = tom_tat(mo_hinh, torch.zeros(1, 1, 48, 48, device=thiet_bi()))
    print(bang_tom_tat)
    ce = nn.CrossEntropyLoss()
    nap_test = nap(x_test, y_test, 512, False)
    toi_uu = torch.optim.Adam(mo_hinh.parameters(), lr=LR, eps=ADAM_EPS_KERAS)
    lich_su = huan_luyen(mo_hinh, nap(x_train, y_train, BATCH_SIZE, True), nap_test, ce, toi_uu, 1 if a.nhanh else a.epochs, do_chinh_xac_lop)
    diem = danh_gia(mo_hinh, nap_test, ce, do_chinh_xac_lop)
    print("Test loss:", diem["loss"])
    print("Test accuracy:", diem["acc"])
    ve_du_doan(mo_hinh, x_test, y_test, np.random.default_rng(a.seed), a.ra / "du_doan.png")
    ve_lich_su(lich_su, a.ra / "lich_su.png", "Emotion recognition CNN (PyTorch)")
    luu_ket_qua(a.ra, {"lich_su": lich_su, "test": diem, "so_tham_so": so_tham_so, "tom_tat": bang_tom_tat, "so_train": len(y_train), "so_test": len(y_test),
                       "ma_tran_nham_lan": ma_tran_nham_lan(mo_hinh, x_test, y_test)})
