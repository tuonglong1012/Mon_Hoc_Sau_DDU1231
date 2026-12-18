import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

from cau_hinh import DO_LECH, KICH_THUOC_ANH, KICH_THUOC_LUU, SO_LOP, TEN_HIEN_THI, THI_NGHIEM, THU_MUC_GOC, TRUNG_BINH
from du_lieu import doc_anh_vuong
from mo_hinh import tao_mo_hinh

THU_MUC_CHECKPOINT = THU_MUC_GOC / "checkpoints"
FILE_LOP = THU_MUC_GOC / "du_lieu_chia" / "thong_ke_chia.json"
SO_DU_DOAN = 5


def doc_ten_lop():
    with open(FILE_LOP, encoding="utf-8") as f:
        return json.load(f)["lop"]


def anh_dau_vao(duong_dan):
    anh = doc_anh_vuong(duong_dan, KICH_THUOC_LUU)
    le = (KICH_THUOC_LUU - KICH_THUOC_ANH) // 2
    anh = anh[le:le + KICH_THUOC_ANH, le:le + KICH_THUOC_ANH]
    x = torch.from_numpy(anh.astype(np.float32) / 255).permute(2, 0, 1)
    x = (x - torch.tensor(TRUNG_BINH)[:, None, None]) / torch.tensor(DO_LECH)[:, None, None]
    return anh, x[None]


def nap_mo_hinh(ma="E1", seed=42, file_checkpoint=None):
    file_checkpoint = Path(file_checkpoint) if file_checkpoint else THU_MUC_CHECKPOINT / f"{ma}_seed{seed}.pt"
    mo_hinh = tao_mo_hinh(THI_NGHIEM[ma]["mo_hinh"], SO_LOP, False, False)
    mo_hinh.load_state_dict(torch.load(file_checkpoint, map_location="cpu"))
    return mo_hinh.eval()


@torch.no_grad()
def du_doan_anh(mo_hinh, duong_dan, so_du_doan=SO_DU_DOAN):
    lop = doc_ten_lop()
    _, x = anh_dau_vao(duong_dan)
    xac_suat = torch.softmax(mo_hinh(x), 1)[0]
    gia_tri, chi_so = xac_suat.topk(so_du_doan)
    return [(lop[i], TEN_HIEN_THI[lop[i]], float(g)) for g, i in zip(gia_tri, chi_so)]


if __name__ == "__main__":
    ts = argparse.ArgumentParser()
    ts.add_argument("anh", nargs="+")
    ts.add_argument("--thi_nghiem", default="E1")
    ts.add_argument("--seed", type=int, default=42)
    ts.add_argument("--checkpoint", default=None)
    tham_so = ts.parse_args()
    mo_hinh = nap_mo_hinh(tham_so.thi_nghiem, tham_so.seed, tham_so.checkpoint)
    for duong_dan in tham_so.anh:
        print(Path(duong_dan).name)
        for ma_lop, ten, p in du_doan_anh(mo_hinh, duong_dan):
            print(f"  {ma_lop:<18} {p * 100:5.1f}%")
