import argparse
import json
import math
import random
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset

THU_MUC = Path(__file__).resolve().parent
ADAM_EPS_KERAS = 1e-7
BN_MOMENTUM_KERAS = 0.01
BN_EPS_KERAS = 1e-3


def tham_so_dong_lenh(ten, epochs_mac_dinh):
    p = argparse.ArgumentParser()
    p.add_argument("--du_lieu", default=str(THU_MUC / "data"))
    p.add_argument("--ra", default=str(THU_MUC / "ket_qua"))
    p.add_argument("--epochs", type=int, default=epochs_mac_dinh)
    p.add_argument("--nhanh", action="store_true")
    p.add_argument("--seed", type=int, default=2018)
    a = p.parse_args()
    a.ra = Path(a.ra) / ten
    a.ra.mkdir(parents=True, exist_ok=True)
    a.du_lieu = Path(a.du_lieu)
    return a


def thiet_bi():
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def dat_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def khoi_tao_keras(mo_hinh):
    for m in mo_hinh.modules():
        if isinstance(m, (nn.Linear, nn.Conv2d)):
            nn.init.xavier_uniform_(m.weight)
            if m.bias is not None:
                nn.init.zeros_(m.bias)
        elif isinstance(m, nn.LSTM):
            for ten, w in m.named_parameters():
                if ten.startswith("weight_ih"):
                    for k in range(4):
                        nn.init.xavier_uniform_(w.data[k * m.hidden_size : (k + 1) * m.hidden_size])
                elif ten.startswith("weight_hh"):
                    for k in range(4):
                        nn.init.orthogonal_(w.data[k * m.hidden_size : (k + 1) * m.hidden_size])
                elif ten.startswith("bias_ih"):
                    nn.init.zeros_(w)
                    w.data[m.hidden_size : 2 * m.hidden_size] = 1.0
                elif ten.startswith("bias_hh"):
                    nn.init.zeros_(w)
        elif isinstance(m, nn.BatchNorm2d):
            m.momentum = BN_MOMENTUM_KERAS
            m.eps = BN_EPS_KERAS
    return mo_hinh


def tom_tat(mo_hinh, dau_vao):
    dong = []
    moc = []

    def ghi(ten):
        def ham(m, vao, ra):
            hinh = tuple(ra.shape) if torch.is_tensor(ra) else tuple(ra[0].shape)
            so = sum(p.numel() for p in m.parameters(recurse=False))
            dong.append((ten, type(m).__name__, hinh, so))
        return ham

    for ten, m in mo_hinh.named_modules():
        if ten and not list(m.children()):
            moc.append(m.register_forward_hook(ghi(ten)))
        elif isinstance(m, nn.LSTM):
            moc.append(m.register_forward_hook(ghi(ten)))
    che_do = mo_hinh.training
    mo_hinh.eval()
    with torch.no_grad():
        mo_hinh(dau_vao)
    mo_hinh.train(che_do)
    for h in moc:
        h.remove()
    tong = sum(p.numel() for p in mo_hinh.parameters())
    hoc = sum(p.numel() for p in mo_hinh.parameters() if p.requires_grad)
    van_ban = [f"{'Layer':<28}{'Type':<20}{'Output shape':<26}{'Param #':>10}"]
    van_ban += [f"{t:<28}{k:<20}{str(h):<26}{s:>10,}" for t, k, h, s in dong]
    van_ban.append(f"Total params: {tong:,}  (trainable: {hoc:,})")
    return "\n".join(van_ban), tong


def nap(x, y, batch_size, xao_tron):
    return DataLoader(TensorDataset(torch.as_tensor(x), torch.as_tensor(y)), batch_size=batch_size, shuffle=xao_tron)


def do_chinh_xac_lop(dau_ra, y):
    return (dau_ra.argmax(1) == y).float().sum().item()


class DungSom:
    def __init__(self, patience, min_delta=0.0):
        self.patience, self.min_delta, self.tot_nhat, self.cho = patience, min_delta, math.inf, 0

    def __call__(self, gia_tri):
        if gia_tri < self.tot_nhat - self.min_delta:
            self.tot_nhat, self.cho = gia_tri, 0
            return False
        self.cho += 1
        return self.cho >= self.patience


class GiamLRKhiChung:
    def __init__(self, toi_uu, factor, patience, min_lr, min_delta=1e-4):
        self.toi_uu, self.factor, self.patience, self.min_lr, self.min_delta = toi_uu, factor, patience, min_lr, min_delta
        self.tot_nhat, self.cho = math.inf, 0

    def __call__(self, gia_tri):
        if gia_tri < self.tot_nhat - self.min_delta:
            self.tot_nhat, self.cho = gia_tri, 0
            return
        self.cho += 1
        if self.cho >= self.patience:
            for g in self.toi_uu.param_groups:
                g["lr"] = max(g["lr"] * self.factor, self.min_lr)
            self.cho = 0


class LuuTotNhat:
    def __init__(self, thu_muc):
        self.thu_muc, self.tot_nhat, self.duong_dan = Path(thu_muc), math.inf, None
        self.thu_muc.mkdir(parents=True, exist_ok=True)

    def __call__(self, mo_hinh, epoch, ls):
        if ls["val_loss"] < self.tot_nhat:
            self.tot_nhat = ls["val_loss"]
            ten = f"{epoch:06d}-{ls['loss']:.4f}-{ls.get('acc', 0):.4f}-{ls['val_loss']:.4f}-{ls.get('val_acc', 0):.4f}.pt"
            self.duong_dan = self.thu_muc / ten
            torch.save(mo_hinh.state_dict(), self.duong_dan)


def mot_vong(mo_hinh, nap_du_lieu, ham_mat_mat, toi_uu=None, do_chinh_xac=None, tang_cuong=None, so_batch_toi_da=None):
    tb = thiet_bi()
    hoc = toi_uu is not None
    mo_hinh.train(hoc)
    tong_loss, tong_dung, tong_mau = 0.0, 0.0, 0
    with torch.set_grad_enabled(hoc):
        for i, (x, y) in enumerate(nap_du_lieu):
            if so_batch_toi_da and i >= so_batch_toi_da:
                break
            x, y = x.to(tb, non_blocking=True), y.to(tb, non_blocking=True)
            if tang_cuong is not None and hoc:
                x = tang_cuong(x)
            dau_ra = mo_hinh(x)
            loss = ham_mat_mat(dau_ra, y)
            if hoc:
                toi_uu.zero_grad(set_to_none=True)
                loss.backward()
                toi_uu.step()
            n = x.shape[0]
            tong_loss += loss.item() * n
            tong_mau += n
            if do_chinh_xac:
                tong_dung += do_chinh_xac(dau_ra.detach(), y)
    kq = {"loss": tong_loss / max(tong_mau, 1)}
    if do_chinh_xac:
        kq["acc"] = tong_dung / max(tong_mau, 1)
    return kq


def huan_luyen(mo_hinh, nap_train, nap_val, ham_mat_mat, toi_uu, epochs, do_chinh_xac=None, tang_cuong=None,
               dung_som=None, giam_lr=None, luu=None, nhat_ky=None, so_batch_toi_da=None, in_ra=True):
    lich_su = {"loss": [], "val_loss": [], "lr": []}
    if do_chinh_xac:
        lich_su["acc"], lich_su["val_acc"] = [], []
    bat_dau = time.time()
    for ep in range(1, epochs + 1):
        t0 = time.time()
        tr = mot_vong(mo_hinh, nap_train, ham_mat_mat, toi_uu, do_chinh_xac, tang_cuong, so_batch_toi_da)
        va = mot_vong(mo_hinh, nap_val, ham_mat_mat, None, do_chinh_xac, None, so_batch_toi_da)
        ls = {"loss": tr["loss"], "val_loss": va["loss"]}
        if do_chinh_xac:
            ls["acc"], ls["val_acc"] = tr["acc"], va["acc"]
        for k, v in ls.items():
            lich_su[k].append(v)
        lich_su["lr"].append(toi_uu.param_groups[0]["lr"])
        if nhat_ky is not None:
            for k, v in ls.items():
                nhat_ky.add_scalar(k, v, ep)
            nhat_ky.add_scalar("lr", toi_uu.param_groups[0]["lr"], ep)
        if in_ra:
            print(f"Epoch {ep}/{epochs} - {time.time() - t0:.1f}s - " + " - ".join(f"{k}: {v:.4f}" for k, v in ls.items()), flush=True)
        if luu:
            luu(mo_hinh, ep, ls)
        dung = dung_som(ls["val_loss"]) if dung_som else False
        if giam_lr:
            giam_lr(ls["val_loss"])
        if dung:
            print(f"Early stopping at epoch {ep}", flush=True)
            break
    lich_su["thoi_gian_phut"] = (time.time() - bat_dau) / 60
    lich_su["so_epoch"] = len(lich_su["loss"])
    print(f"> training time is {lich_su['thoi_gian_phut']:.4f} minutes", flush=True)
    return lich_su


def danh_gia(mo_hinh, nap_du_lieu, ham_mat_mat, do_chinh_xac=None, so_batch_toi_da=None):
    return mot_vong(mo_hinh, nap_du_lieu, ham_mat_mat, None, do_chinh_xac, None, so_batch_toi_da)


def du_doan(mo_hinh, x, batch_size=512):
    tb = thiet_bi()
    mo_hinh.eval()
    ra = []
    with torch.no_grad():
        for i in range(0, len(x), batch_size):
            ra.append(mo_hinh(torch.as_tensor(x[i : i + batch_size]).to(tb)).cpu())
    return torch.cat(ra)


def tang_cuong_keras(x, xoay=45.0, dich=0.2, lat_ngang=True):
    n = x.shape[0]
    goc = (torch.rand(n, device=x.device) * 2 - 1) * math.radians(xoay)
    tx = (torch.rand(n, device=x.device) * 2 - 1) * dich * 2
    ty = (torch.rand(n, device=x.device) * 2 - 1) * dich * 2
    cos, sin = torch.cos(goc), torch.sin(goc)
    lat = torch.where(torch.rand(n, device=x.device) < 0.5, -1.0, 1.0) if lat_ngang else torch.ones(n, device=x.device)
    theta = torch.stack([torch.stack([cos * lat, -sin, tx], 1), torch.stack([sin * lat, cos, ty], 1)], 1)
    luoi = F.affine_grid(theta, x.shape, align_corners=False)
    return F.grid_sample(x, luoi, mode="bilinear", padding_mode="border", align_corners=False)


def ve_lich_su(lich_su, duong_dan, tieu_de):
    co_acc = "acc" in lich_su
    fig, cac_ax = plt.subplots(1, 2 if co_acc else 1, figsize=(11 if co_acc else 6, 3.6))
    cac_ax = np.atleast_1d(cac_ax)
    ep = np.arange(1, len(lich_su["loss"]) + 1)
    cac_ax[0].plot(ep, lich_su["loss"], label="train")
    cac_ax[0].plot(ep, lich_su["val_loss"], label="validation")
    cac_ax[0].set_title("Loss")
    if co_acc:
        cac_ax[1].plot(ep, lich_su["acc"], label="train")
        cac_ax[1].plot(ep, lich_su["val_acc"], label="validation")
        cac_ax[1].set_title("Accuracy")
    for ax in cac_ax:
        ax.set_xlabel("Epoch")
        ax.grid(alpha=0.3)
        ax.legend()
    fig.suptitle(tieu_de)
    fig.tight_layout()
    fig.savefig(duong_dan, dpi=140, bbox_inches="tight")
    plt.close(fig)


def luu_ket_qua(thu_muc, ket_qua):
    with open(Path(thu_muc) / "ket_qua.json", "w", encoding="utf-8") as f:
        json.dump(ket_qua, f, ensure_ascii=False, indent=1, default=float)


def luu_hinh(fig, duong_dan):
    fig.savefig(duong_dan, dpi=140, bbox_inches="tight")
    plt.close(fig)
