import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn

from n2_cam_xuc_cnn import CamXucCNN, chuan_bi, ma_tran_nham_lan, ve_du_doan
from tien_ich import ADAM_EPS_KERAS, DungSom, danh_gia, dat_seed, do_chinh_xac_lop, huan_luyen, khoi_tao_keras, luu_hinh, luu_ket_qua, nap, tang_cuong_keras, tham_so_dong_lenh, thiet_bi, ve_lich_su

LR = 0.0001
BATCH_SIZE = 128
EPOCHS = 100
EARLY_STOPPING_AFTER_EPOCHS = 5
ROTATION_RANGE = 45
SHIFT_RANGE = 0.2


def tang_cuong(x):
    return tang_cuong_keras(x, ROTATION_RANGE, SHIFT_RANGE, True)


def ve_mau_tang_cuong(x, duong_dan):
    goc = torch.as_tensor(x[:1]).repeat(8, 1, 1, 1)
    bien = tang_cuong(goc).numpy()
    fig, cac_ax = plt.subplots(1, 9, figsize=(15, 2))
    cac_ax[0].imshow(x[0, 0], cmap="gray")
    cac_ax[0].set_title("original", fontsize=9)
    for ax, b in zip(cac_ax[1:], bien):
        ax.imshow(b[0], cmap="gray")
    for ax in cac_ax:
        ax.axis("off")
    luu_hinh(fig, duong_dan)


if __name__ == "__main__":
    a = tham_so_dong_lenh("n4_cam_xuc_tang_cuong", EPOCHS)
    dat_seed(a.seed)
    x_train, y_train, x_test, y_test = chuan_bi(a)
    ve_mau_tang_cuong(x_train, a.ra / "tang_cuong.png")
    mo_hinh = khoi_tao_keras(CamXucCNN()).to(thiet_bi())
    ce = nn.CrossEntropyLoss()
    nap_test = nap(x_test, y_test, 512, False)
    toi_uu = torch.optim.Adam(mo_hinh.parameters(), lr=LR, eps=ADAM_EPS_KERAS)
    lich_su = huan_luyen(mo_hinh, nap(x_train, y_train, BATCH_SIZE, True), nap_test, ce, toi_uu, 2 if a.nhanh else a.epochs, do_chinh_xac_lop,
                         tang_cuong=tang_cuong, dung_som=DungSom(EARLY_STOPPING_AFTER_EPOCHS))
    diem = danh_gia(mo_hinh, nap_test, ce, do_chinh_xac_lop)
    print("Test loss:", diem["loss"])
    print("Test accuracy:", diem["acc"])
    ve_du_doan(mo_hinh, x_test, y_test, np.random.default_rng(a.seed), a.ra / "du_doan.png")
    ve_lich_su(lich_su, a.ra / "lich_su.png", "Emotion recognition CNN + augmentation + EarlyStopping (PyTorch)")
    luu_ket_qua(a.ra, {"lich_su": lich_su, "test": diem, "ma_tran_nham_lan": ma_tran_nham_lan(mo_hinh, x_test, y_test)})
