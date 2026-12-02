import shutil

import numpy as np
import torch
import torch.nn as nn

from n2_gioi_tinh_cnn import GioiTinhCNN, chuan_bi, ve_du_doan
from tien_ich import ADAM_EPS_KERAS, DungSom, GiamLRKhiChung, LuuTotNhat, danh_gia, dat_seed, do_chinh_xac_lop, huan_luyen, khoi_tao_keras, luu_ket_qua, nap, tham_so_dong_lenh, thiet_bi, ve_lich_su

LR = 0.001
BATCH_SIZE = 128
EPOCHS = 100000
EARLY_STOPPING_AFTER_EPOCHS = 5
REDUCE_LR_AFTER_EPOCHS = 5
REDUCE_LR_FACTOR = 0.1
MIN_LR = 0.0001

if __name__ == "__main__":
    a = tham_so_dong_lenh("n4_gioi_tinh_tien_ich", EPOCHS)
    dat_seed(a.seed)
    x_train, y_train, x_test, y_test = chuan_bi(a)
    mo_hinh = khoi_tao_keras(GioiTinhCNN()).to(thiet_bi())
    ce = nn.CrossEntropyLoss()
    toi_uu = torch.optim.Adam(mo_hinh.parameters(), lr=LR, eps=ADAM_EPS_KERAS)
    thu_muc_cp = a.ra / "checkpoints"
    shutil.rmtree(thu_muc_cp, ignore_errors=True)
    check_pointer = LuuTotNhat(thu_muc_cp)
    early_stopping = DungSom(EARLY_STOPPING_AFTER_EPOCHS)
    reduce_lr = GiamLRKhiChung(toi_uu, REDUCE_LR_FACTOR, REDUCE_LR_AFTER_EPOCHS, MIN_LR)
    try:
        from torch.utils.tensorboard import SummaryWriter
        tf_board = SummaryWriter(str(a.ra / "logs"))
    except ImportError:
        tf_board = None
    nap_test = nap(x_test, y_test, 512, False)
    lich_su = huan_luyen(mo_hinh, nap(x_train, y_train, BATCH_SIZE, True), nap_test, ce, toi_uu, 2 if a.nhanh else a.epochs, do_chinh_xac_lop,
                         dung_som=early_stopping, giam_lr=reduce_lr, luu=check_pointer, nhat_ky=tf_board)
    if tf_board:
        tf_board.close()
    diem_cuoi = danh_gia(mo_hinh, nap_test, ce, do_chinh_xac_lop)
    mo_hinh.load_state_dict(torch.load(check_pointer.duong_dan, map_location=thiet_bi()))
    diem_tot = danh_gia(mo_hinh, nap_test, ce, do_chinh_xac_lop)
    print("Checkpoint:", check_pointer.duong_dan.name)
    print("Last epoch  -> val loss %.4f, val acc %.4f" % (diem_cuoi["loss"], diem_cuoi["acc"]))
    print("Best weights -> Test loss %.4f, Test accuracy %.4f" % (diem_tot["loss"], diem_tot["acc"]))
    ve_du_doan(mo_hinh, x_test, y_test, np.random.default_rng(a.seed), a.ra / "du_doan.png")
    ve_lich_su(lich_su, a.ra / "lich_su.png", "Human gender CNN + training utilities (PyTorch)")
    luu_ket_qua(a.ra, {"lich_su": lich_su, "test_epoch_cuoi": diem_cuoi, "test_tot_nhat": diem_tot, "checkpoint": check_pointer.duong_dan.name,
                       "cac_checkpoint": sorted(p.name for p in thu_muc_cp.glob("*.pt"))})
