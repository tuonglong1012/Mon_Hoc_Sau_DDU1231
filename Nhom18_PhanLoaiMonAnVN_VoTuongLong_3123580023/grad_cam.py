import argparse
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import matplotlib
import numpy as np
import torch

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from cau_hinh import (DATASET_KAGGLE, DO_LECH, FILE_CHIA, KICH_THUOC_ANH, KICH_THUOC_LUU, SO_LOP, THI_NGHIEM, THU_MUC_GOC,
                      THU_MUC_HINH, THU_MUC_KET_QUA, TRUNG_BINH)
from du_lieu import doc_anh_vuong, doc_bang_chia
from mo_hinh import tao_mo_hinh

SO_VI_DU = 6
THU_MUC_ANH = THU_MUC_GOC / "data" / "anh_vi_du"
THU_MUC_CHECKPOINT = THU_MUC_GOC / "checkpoints"


def chon_vi_du(y, logits, lop, so_vi_du=SO_VI_DU, seed=42):
    xac_suat = torch.softmax(torch.from_numpy(logits), 1).numpy()
    du_doan = xac_suat.argmax(1)
    tin_cay = xac_suat.max(1)
    may = np.random.default_rng(seed)
    dung = []
    for c in may.choice(SO_LOP, so_vi_du, replace=False):
        chi_so = np.where((y == c) & (du_doan == c))[0]
        dung.append(int(chi_so[np.argmax(tin_cay[chi_so])]))
    nham = np.zeros((SO_LOP, SO_LOP), int)
    np.add.at(nham, (y[y != du_doan], du_doan[y != du_doan]), 1)
    sai = []
    for k in np.argsort(-nham, axis=None)[:so_vi_du]:
        a, b = np.unravel_index(k, nham.shape)
        chi_so = np.where((y == a) & (du_doan == b))[0]
        sai.append(int(chi_so[np.argmax(tin_cay[chi_so])]))
    return dung, sai, xac_suat


def tai_anh(duong_dan_tuong_doi):
    dich = THU_MUC_ANH / "Images" / duong_dan_tuong_doi
    if dich.exists():
        return dich
    dich.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-m", "kaggle", "datasets", "download", DATASET_KAGGLE, "-f",
                    f"Images/{duong_dan_tuong_doi}", "-p", str(THU_MUC_ANH), "-q"], check=True,
                   stdout=subprocess.DEVNULL)
    nen = dich.parent / (dich.name + ".zip")
    if nen.exists():
        with zipfile.ZipFile(nen) as z:
            z.extractall(dich.parent)
        nen.unlink()
    return dich


def anh_dau_vao(duong_dan):
    anh = doc_anh_vuong(duong_dan, KICH_THUOC_LUU)
    le = (KICH_THUOC_LUU - KICH_THUOC_ANH) // 2
    anh = anh[le:le + KICH_THUOC_ANH, le:le + KICH_THUOC_ANH]
    x = torch.from_numpy(anh.astype(np.float32) / 255).permute(2, 0, 1)
    x = (x - torch.tensor(TRUNG_BINH)[:, None, None]) / torch.tensor(DO_LECH)[:, None, None]
    return anh, x[None]


def nap_mo_hinh(ma, seed=42):
    mo_hinh = tao_mo_hinh(THI_NGHIEM[ma]["mo_hinh"], SO_LOP, False, False)
    mo_hinh.load_state_dict(torch.load(THU_MUC_CHECKPOINT / f"{ma}_seed{seed}.pt", map_location="cpu"))
    return mo_hinh.eval()


def grad_cam(mo_hinh, x, lop_dich=None):
    luu = {}
    moc_tien = mo_hinh.layer4.register_forward_hook(lambda m, i, o: luu.update(dac_trung=o))
    moc_lui = mo_hinh.layer4.register_full_backward_hook(lambda m, gi, go: luu.update(gradient=go[0]))
    logits = mo_hinh(x)
    if lop_dich is None:
        lop_dich = int(logits.argmax(1))
    mo_hinh.zero_grad()
    logits[0, lop_dich].backward()
    moc_tien.remove()
    moc_lui.remove()
    trong_so = luu["gradient"].mean((2, 3), keepdim=True)
    ban_do = torch.relu((trong_so * luu["dac_trung"]).sum(1, keepdim=True))
    ban_do = torch.nn.functional.interpolate(ban_do, size=x.shape[-2:], mode="bilinear", align_corners=False)[0, 0]
    ban_do = ban_do / (ban_do.max() + 1e-8)
    return ban_do.detach().numpy(), lop_dich, torch.softmax(logits, 1)[0, lop_dich].item()


def ve_vi_du(cac_anh, tieu_de, file):
    hinh, truc = plt.subplots(2, SO_VI_DU, figsize=(2.6 * SO_VI_DU, 6.4))
    for t, anh, td in zip(truc.flat, cac_anh, tieu_de):
        t.imshow(anh)
        t.set_title(td, fontsize=8)
        t.axis("off")
    truc[0, 0].text(-0.12, 0.5, "Đúng", transform=truc[0, 0].transAxes, rotation=90, va="center", fontsize=11)
    truc[1, 0].text(-0.12, 0.5, "Sai", transform=truc[1, 0].transAxes, rotation=90, va="center", fontsize=11)
    hinh.tight_layout()
    hinh.savefig(file, dpi=150)
    plt.close(hinh)


def ve_grad_cam(hang, file):
    cot = ["Ảnh gốc", "Grad-CAM E1 (pretrained)", "Grad-CAM E2 (scratch)"]
    hinh, truc = plt.subplots(len(hang), 3, figsize=(8.4, 2.75 * len(hang)))
    for i, (anh, nhan_that, ket_qua_cam) in enumerate(hang):
        truc[i, 0].imshow(anh)
        truc[i, 0].set_title(f"Thật: {nhan_that}", fontsize=8)
        for j, (ban_do, ten_du_doan, p) in enumerate(ket_qua_cam, 1):
            truc[i, j].imshow(anh)
            truc[i, j].imshow(ban_do, cmap="jet", alpha=0.45)
            truc[i, j].set_title(f"Dự đoán: {ten_du_doan} ({p:.2f})", fontsize=8,
                                 color="black" if ten_du_doan == nhan_that else "red")
        if i == 0:
            for j, c in enumerate(cot):
                truc[i, j].text(0.5, 1.2, c, transform=truc[i, j].transAxes, ha="center", fontsize=10,
                                fontweight="bold")
        for t in truc[i]:
            t.axis("off")
    hinh.tight_layout()
    hinh.savefig(file, dpi=150)
    plt.close(hinh)


if __name__ == "__main__":
    ts = argparse.ArgumentParser()
    ts.add_argument("--so_dung_cam", type=int, default=3)
    ts.add_argument("--so_sai_cam", type=int, default=3)
    tham_so = ts.parse_args()

    ket_qua = json.load(open(THU_MUC_KET_QUA / "E1_seed42" / "ket_qua.json", encoding="utf-8"))
    lop = ket_qua["lop"]
    du_doan_test = np.load(THU_MUC_KET_QUA / "E1_seed42" / "du_doan_test.npz")
    y, logits = du_doan_test["y"], du_doan_test["logits"].astype(np.float32)
    bang = doc_bang_chia(FILE_CHIA)
    bang_test = bang[bang.tap == "test"].reset_index(drop=True)
    assert (bang_test.nhan.to_numpy() == y).all()

    dung, sai, xac_suat = chon_vi_du(y, logits, lop)
    cac_anh, tieu_de, chi_tiet = [], [], []
    for i in dung + sai:
        duong_dan = tai_anh(bang_test.duong_dan[i])
        anh, _ = anh_dau_vao(duong_dan)
        p = int(xac_suat[i].argmax())
        cac_anh.append(anh)
        tieu_de.append(f"Thật: {lop[y[i]]}\nDự đoán: {lop[p]} ({xac_suat[i, p]:.2f})")
        chi_tiet.append(dict(anh=bang_test.duong_dan[i], that=lop[y[i]], du_doan=lop[p],
                             xac_suat=round(float(xac_suat[i, p]), 4), dung=bool(p == y[i])))
    ve_vi_du(cac_anh, tieu_de, THU_MUC_HINH / "vi_du_dung_sai.png")

    mo_hinh = {ma: nap_mo_hinh(ma) for ma in ["E1", "E2"]}
    hang = []
    for i in dung[:tham_so.so_dung_cam] + sai[:tham_so.so_sai_cam]:
        anh, x = anh_dau_vao(tai_anh(bang_test.duong_dan[i]))
        ket_qua_cam = []
        for ma in ["E1", "E2"]:
            ban_do, lop_du_doan, p = grad_cam(mo_hinh[ma], x.clone().requires_grad_(True))
            ket_qua_cam.append((ban_do, lop[lop_du_doan], p))
        hang.append((anh, lop[y[i]], ket_qua_cam))
    ve_grad_cam(hang, THU_MUC_HINH / "grad_cam.png")
    with open(THU_MUC_KET_QUA / "vi_du_dung_sai.json", "w", encoding="utf-8") as f:
        json.dump(chi_tiet, f, ensure_ascii=False, indent=1)
    print("xong", len(chi_tiet), "anh")
