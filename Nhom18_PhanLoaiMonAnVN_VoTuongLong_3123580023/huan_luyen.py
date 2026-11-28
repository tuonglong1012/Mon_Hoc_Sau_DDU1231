import json
import random
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from cau_hinh import (BATCH, KICH_THUOC_ANH, KIEN_NHAN, LABEL_SMOOTHING, SO_LOP, SO_LUONG_WORKER, THI_NGHIEM,
                      TOC_DO_HOC, WEIGHT_DECAY)
from danh_gia import du_doan, tinh_chi_so
from du_lieu import tao_cac_tap
from mo_hinh import che_do_huan_luyen, dem_tham_so, tao_mo_hinh


def dat_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def tao_loader(tap, xao_tron, seed, thiet_bi):
    may_sinh = torch.Generator().manual_seed(seed)
    return DataLoader(tap, batch_size=BATCH, shuffle=xao_tron, drop_last=xao_tron and len(tap) > BATCH, num_workers=SO_LUONG_WORKER,
                      pin_memory=thiet_bi.type == "cuda", persistent_workers=SO_LUONG_WORKER > 0,
                      generator=may_sinh)


@torch.no_grad()
def do_do_tre(mo_hinh, thiet_bi, so_lan=30):
    mo_hinh = mo_hinh.to(thiet_bi).eval()
    x = torch.randn(1, 3, KICH_THUOC_ANH, KICH_THUOC_ANH, device=thiet_bi)
    for _ in range(5):
        mo_hinh(x)
    if thiet_bi.type == "cuda":
        torch.cuda.synchronize()
    bat_dau = time.perf_counter()
    for _ in range(so_lan):
        mo_hinh(x)
    if thiet_bi.type == "cuda":
        torch.cuda.synchronize()
    return (time.perf_counter() - bat_dau) / so_lan * 1000


def chay(ma, seed, bang, mang, thu_muc_ra, so_epoch, lop):
    cau_hinh = THI_NGHIEM[ma]
    thu_muc_ra = Path(thu_muc_ra)
    thu_muc_ra.mkdir(parents=True, exist_ok=True)
    dat_seed(seed)
    thiet_bi = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.backends.cudnn.benchmark = True

    cac_tap = tao_cac_tap(mang, bang, cau_hinh["augmentation"], cau_hinh["tap_con"])
    loader_train = tao_loader(cac_tap["train"], True, seed, thiet_bi)
    loader_val = tao_loader(cac_tap["val"], False, seed, thiet_bi)
    loader_test = tao_loader(cac_tap["test"], False, seed, thiet_bi)

    mo_hinh = tao_mo_hinh(cau_hinh["mo_hinh"], SO_LOP, cau_hinh["pretrained"], cau_hinh["dong_bang"])
    mo_hinh = mo_hinh.to(thiet_bi).to(memory_format=torch.channels_last)
    tong_tham_so, tham_so_hoc = dem_tham_so(mo_hinh)
    toi_uu = torch.optim.AdamW([p for p in mo_hinh.parameters() if p.requires_grad], lr=TOC_DO_HOC,
                               weight_decay=WEIGHT_DECAY)
    lich = torch.optim.lr_scheduler.OneCycleLR(toi_uu, max_lr=TOC_DO_HOC, total_steps=so_epoch * len(loader_train),
                                               pct_start=0.1)
    ham_mat_mat = nn.CrossEntropyLoss(label_smoothing=LABEL_SMOOTHING)
    bo_scale = torch.amp.GradScaler(thiet_bi.type, enabled=thiet_bi.type == "cuda")

    nhat_ky, tot_nhat, epoch_tot_nhat, khong_tien_bo = [], -1.0, 0, 0
    file_mo_hinh = thu_muc_ra / "mo_hinh_tot_nhat.pt"
    bat_dau = time.time()
    for epoch in range(1, so_epoch + 1):
        che_do_huan_luyen(mo_hinh, cau_hinh["dong_bang"])
        tong_mat_mat, tong_dung, tong_mau, dau_epoch = 0.0, 0, 0, time.time()
        for x, y in loader_train:
            x = x.to(thiet_bi, non_blocking=True).contiguous(memory_format=torch.channels_last)
            y = y.to(thiet_bi, non_blocking=True)
            with torch.autocast(thiet_bi.type, enabled=thiet_bi.type == "cuda"):
                logits = mo_hinh(x)
                mat_mat = ham_mat_mat(logits, y)
            toi_uu.zero_grad(set_to_none=True)
            bo_scale.scale(mat_mat).backward()
            bo_scale.step(toi_uu)
            bo_scale.update()
            lich.step()
            tong_mat_mat += mat_mat.item() * len(y)
            tong_dung += (logits.argmax(1) == y).sum().item()
            tong_mau += len(y)
        y_val, logits_val = du_doan(mo_hinh, loader_val, thiet_bi)
        chi_so_val = tinh_chi_so(y_val, logits_val)
        mat_mat_val = float(nn.functional.cross_entropy(torch.from_numpy(logits_val), torch.from_numpy(y_val)))
        nhat_ky.append(dict(epoch=epoch, train_loss=tong_mat_mat / tong_mau, train_acc=tong_dung / tong_mau,
                            val_loss=mat_mat_val, val_acc=chi_so_val["accuracy"], val_macro_f1=chi_so_val["macro_f1"],
                            lr=lich.get_last_lr()[0], giay=time.time() - dau_epoch))
        pd.DataFrame(nhat_ky).to_csv(thu_muc_ra / "nhat_ky.csv", index=False)
        print(f"{ma} seed{seed} epoch {epoch:2d} train_loss {nhat_ky[-1]['train_loss']:.4f} "
              f"val_loss {mat_mat_val:.4f} val_f1 {chi_so_val['macro_f1']:.4f} {nhat_ky[-1]['giay']:.0f}s", flush=True)
        if chi_so_val["macro_f1"] > tot_nhat:
            tot_nhat, epoch_tot_nhat, khong_tien_bo = chi_so_val["macro_f1"], epoch, 0
            torch.save(mo_hinh.state_dict(), file_mo_hinh)
        else:
            khong_tien_bo += 1
            if khong_tien_bo >= KIEN_NHAN:
                break
    thoi_gian = time.time() - bat_dau

    mo_hinh.load_state_dict(torch.load(file_mo_hinh, map_location=thiet_bi))
    y_val, logits_val = du_doan(mo_hinh, loader_val, thiet_bi)
    y_test, logits_test = du_doan(mo_hinh, loader_test, thiet_bi)
    np.savez_compressed(thu_muc_ra / "du_doan_test.npz", y=y_test, logits=logits_test.astype(np.float16))
    ket_qua = dict(
        ma=ma, seed=seed, **cau_hinh,
        so_anh=dict(train=len(cac_tap["train"]), val=len(cac_tap["val"]), test=len(cac_tap["test"])),
        so_epoch_toi_da=so_epoch, so_epoch_da_chay=len(nhat_ky), epoch_tot_nhat=epoch_tot_nhat,
        thoi_gian_huan_luyen_giay=round(thoi_gian, 1),
        tong_tham_so=tong_tham_so, tham_so_huan_luyen=tham_so_hoc,
        val=tinh_chi_so(y_val, logits_val), test=tinh_chi_so(y_test, logits_test),
        do_tre_ms_gpu=round(do_do_tre(mo_hinh, thiet_bi), 2) if thiet_bi.type == "cuda" else None,
        do_tre_ms_cpu=round(do_do_tre(mo_hinh, torch.device("cpu")), 2),
        thiet_bi=torch.cuda.get_device_name(0) if thiet_bi.type == "cuda" else "cpu",
        phien_ban_torch=torch.__version__, lop=lop,
    )
    with open(thu_muc_ra / "ket_qua.json", "w", encoding="utf-8") as f:
        json.dump(ket_qua, f, ensure_ascii=False, indent=1)
    return ket_qua
