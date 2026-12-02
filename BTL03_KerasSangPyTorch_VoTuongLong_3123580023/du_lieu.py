import glob
import os
from pathlib import Path

import numpy as np
from PIL import Image

SO_LOP_CAM_XUC = 7
SO_DIEM_ANH_FER = 2304
MAU_PHAN_DOAN = {255: 0, 43: 1, 85: 2, 128: 3, 170: 4, 212: 5, 0: 6}


def mnist(thu_muc, gia=False):
    if gia:
        rng = np.random.default_rng(0)
        return (rng.integers(0, 256, (600, 28, 28), dtype=np.uint8), rng.integers(0, 10, 600)), (rng.integers(0, 256, (200, 28, 28), dtype=np.uint8), rng.integers(0, 10, 200))
    from torchvision.datasets import MNIST
    tr = MNIST(str(thu_muc / "mnist"), train=True, download=True)
    te = MNIST(str(thu_muc / "mnist"), train=False, download=True)
    return (tr.data.numpy(), tr.targets.numpy()), (te.data.numpy(), te.targets.numpy())


def gioi_tinh(thu_muc, gia=False):
    if gia:
        rng = np.random.default_rng(0)
        y = np.eye(2)[rng.integers(0, 2, 300)]
        return rng.random((300, 64, 64, 1)).astype(np.float32), y, rng.random((100, 64, 64, 1)).astype(np.float32), np.eye(2)[rng.integers(0, 2, 100)]
    d = Path(thu_muc) / "wiki"
    x_train = np.rot90(np.load(d / "64_64_11938_4098_train_x_onehot.npy"), k=3, axes=(1, 2))
    y_train = np.load(d / "64_64_11938_4098_train_y_onehot.npy")
    x_test = np.rot90(np.load(d / "64_64_5968_4098_val_x_onehot.npy"), k=3, axes=(1, 2))
    y_test = np.load(d / "64_64_5968_4098_val_y_onehot.npy")
    return x_train, y_train, x_test, y_test


def cam_xuc(thu_muc, gia=False):
    if gia:
        rng = np.random.default_rng(0)
        return rng.integers(0, 256, (300, 48, 48, 1)).astype(np.float32), np.eye(7)[rng.integers(0, 7, 300)], rng.integers(0, 256, (100, 48, 48, 1)).astype(np.float32), np.eye(7)[rng.integers(0, 7, 100)]
    d = Path(thu_muc) / "fer"
    if (d / "fer2013_training_onehot.csv").exists():
        tr = np.loadtxt(d / "fer2013_training_onehot.csv", delimiter=",")
        te = np.loadtxt(d / "fer2013_publictest_onehot.csv", delimiter=",")
    else:
        import pandas as pd
        bang = pd.read_csv(glob.glob(str(Path(thu_muc) / "**" / "fer2013.csv"), recursive=True)[0])

        def chuyen(phan):
            con = bang[bang["Usage"] == phan]
            x = np.stack([np.array(s.split(), dtype=np.float64) for s in con["pixels"]])
            return np.hstack([x, np.eye(SO_LOP_CAM_XUC)[con["emotion"].to_numpy()]])

        tr, te = chuyen("Training"), chuyen("PublicTest")
    x_tr = np.expand_dims(tr[:, :SO_DIEM_ANH_FER].reshape(-1, 48, 48), axis=3)
    x_te = np.expand_dims(te[:, :SO_DIEM_ANH_FER].reshape(-1, 48, 48), axis=3)
    return x_tr, tr[:, SO_DIEM_ANH_FER:], x_te, te[:, SO_DIEM_ANH_FER:]


def doi_mau_sang_lop(anh_nhan):
    nhan = np.full(anh_nhan.shape, 6, dtype=np.int64)
    for mau, lop in MAU_PHAN_DOAN.items():
        nhan[anh_nhan == mau] = lop
    return nhan


def phan_doan_tay(thu_muc, phan, kich_thuoc=96, gia=False):
    if gia:
        rng = np.random.default_rng(0)
        return rng.integers(0, 256, (40, kich_thuoc, kich_thuoc, 1)).astype(np.float32), rng.integers(0, 7, (40, kich_thuoc, kich_thuoc))
    goc = Path(thu_muc) / "segnet" / phan / "depth"
    tep = sorted(os.listdir(goc))
    x = np.zeros((len(tep), kich_thuoc, kich_thuoc, 1), dtype=np.float32)
    y = np.zeros((len(tep), kich_thuoc, kich_thuoc), dtype=np.int64)
    for i, ten in enumerate(tep):
        duong = goc / ten
        anh = Image.open(duong).resize((kich_thuoc, kich_thuoc), Image.NEAREST)
        nhan = Image.open(str(duong).replace("depth", "labels")).resize((kich_thuoc, kich_thuoc), Image.NEAREST)
        x[i, :, :, 0] = np.uint8(np.array(anh))
        y[i] = doi_mau_sang_lop(np.uint8(np.array(nhan)))
    return x, y


def xe(thu_muc, gia=False):
    if gia:
        rng = np.random.default_rng(0)
        return rng.integers(0, 256, (400, 64, 64, 3)).astype(np.uint8), np.where(rng.random(400) < 0.5, 1.0, -1.0)
    goc = Path(thu_muc) / "obj_detection"
    co_xe = glob.glob(str(goc / "vehicles" / "*" / "*.png"))
    khong_xe = glob.glob(str(goc / "non-vehicles" / "*" / "*.png"))
    y = np.concatenate([np.ones(len(co_xe)), np.zeros(len(khong_xe)) - 1])
    x = np.array([np.array(Image.open(t).convert("RGB")) for t in co_xe + khong_xe])
    return x, y
