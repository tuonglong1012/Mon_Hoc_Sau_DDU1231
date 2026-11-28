import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

from cau_hinh import FILE_CHIA, THU_MUC_HINH
from tach_du_lieu import tim_thu_muc_anh

THU_TU_TAP = ["train", "val", "test"]


def ve_phan_bo_lop(bang, file_ra):
    dem = bang[bang.tap.isin(THU_TU_TAP)].groupby(["lop", "tap"]).size().unstack(fill_value=0)[THU_TU_TAP]
    dem = dem.loc[dem.sum(1).sort_values().index]
    fig, ax = plt.subplots(figsize=(10, 9))
    trai = np.zeros(len(dem))
    for tap, mau in zip(THU_TU_TAP, ["#4C72B0", "#DD8452", "#55A868"]):
        ax.barh(dem.index, dem[tap], left=trai, color=mau, label=tap)
        trai += dem[tap].to_numpy()
    ax.set_xlabel("So anh")
    ax.legend(loc="lower right")
    ax.set_title("Phan bo so anh theo mon va tap du lieu")
    fig.tight_layout()
    fig.savefig(file_ra, dpi=150)
    plt.close(fig)
    return dem


def ve_kich_thuoc(bang, file_ra):
    hop_le = bang[bang.rong > 0]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].scatter(hop_le.rong, hop_le.cao, s=2, alpha=0.3)
    ax[0].set_xscale("log")
    ax[0].set_yscale("log")
    ax[0].set_xlabel("Rong (px)")
    ax[0].set_ylabel("Cao (px)")
    ax[0].set_title("Kich thuoc anh goc")
    ax[1].hist(np.log2(hop_le.rong / hop_le.cao), bins=60)
    ax[1].set_xlabel("log2(rong / cao)")
    ax[1].set_title("Ty le khung hinh")
    fig.tight_layout()
    fig.savefig(file_ra, dpi=150)
    plt.close(fig)


def mo_anh(thu_muc_anh, duong_dan, canh=160):
    with Image.open(thu_muc_anh / duong_dan) as anh:
        anh.draft("RGB", (canh * 2, canh * 2))
        anh = anh.convert("RGB")
        ngan = min(anh.size)
        trai, tren = (anh.width - ngan) // 2, (anh.height - ngan) // 2
        return anh.crop((trai, tren, trai + ngan, tren + ngan)).resize((canh, canh))


def ve_anh_mau(bang, thu_muc_anh, file_ra):
    lop = sorted(bang.lop.unique())
    fig, ax = plt.subplots(5, 6, figsize=(13, 12))
    for o, ten in zip(ax.flat, lop):
        duong_dan = bang[(bang.lop == ten) & (bang.tap == "train")].duong_dan.iloc[0]
        o.imshow(mo_anh(thu_muc_anh, duong_dan))
        o.set_title(ten, fontsize=10)
        o.axis("off")
    fig.tight_layout()
    fig.savefig(file_ra, dpi=120)
    plt.close(fig)


def ve_trung_lap(bang, thu_muc_anh, file_ra, so_cap=6):
    trung = bang[bang.trung_voi != ""]
    trung = trung[trung.ly_do_loai == "trung_train_val_test"].head(so_cap)
    if len(trung) == 0:
        trung = bang[bang.trung_voi != ""].head(so_cap)
    if len(trung) == 0:
        return 0
    fig, ax = plt.subplots(2, len(trung), figsize=(2.3 * len(trung), 5), squeeze=False)
    for k, (_, hang) in enumerate(trung.iterrows()):
        ax[0, k].imshow(mo_anh(thu_muc_anh, hang.duong_dan))
        ax[0, k].set_title("Bi loai", fontsize=9)
        ax[1, k].imshow(mo_anh(thu_muc_anh, hang.trung_voi))
        ax[1, k].set_title("Trung voi (giu)", fontsize=9)
        ax[0, k].axis("off")
        ax[1, k].axis("off")
    fig.tight_layout()
    fig.savefig(file_ra, dpi=120)
    plt.close(fig)
    return len(trung)


def chay_eda(goc, file_chia, thu_muc_hinh):
    thu_muc_anh = tim_thu_muc_anh(goc)
    bang = pd.read_csv(file_chia, keep_default_na=False)
    thu_muc_hinh.mkdir(parents=True, exist_ok=True)
    dem = ve_phan_bo_lop(bang, thu_muc_hinh / "phan_bo_lop.png")
    ve_kich_thuoc(bang, thu_muc_hinh / "kich_thuoc_anh.png")
    ve_anh_mau(bang, thu_muc_anh, thu_muc_hinh / "anh_mau.png")
    ve_trung_lap(bang, thu_muc_anh, thu_muc_hinh / "vi_du_trung_lap.png")
    hop_le = bang[bang.rong > 0]
    train = dem["train"]
    thong_ke = dict(
        so_anh_moi_lop=dem.to_dict(orient="index"),
        train_it_nhat=dict(lop=train.idxmin(), so=int(train.min())),
        train_nhieu_nhat=dict(lop=train.idxmax(), so=int(train.max())),
        ty_le_mat_can_bang=round(float(train.max() / train.min()), 2),
        rong_trung_vi=float(hop_le.rong.median()),
        cao_trung_vi=float(hop_le.cao.median()),
        canh_ngan_nho_nhat=int(np.minimum(hop_le.rong, hop_le.cao).min()),
        ty_le_anh_nho_hon_224=round(float((np.minimum(hop_le.rong, hop_le.cao) < 224).mean()), 4),
    )
    with open(Path(file_chia).with_name("thong_ke_eda.json"), "w", encoding="utf-8") as f:
        json.dump(thong_ke, f, ensure_ascii=False, indent=1)
    return thong_ke


if __name__ == "__main__":
    ts = argparse.ArgumentParser()
    ts.add_argument("--du_lieu", required=True)
    ts.add_argument("--chia", default=str(FILE_CHIA))
    ts.add_argument("--hinh", default=str(THU_MUC_HINH))
    tham_so = ts.parse_args()
    thong_ke = chay_eda(Path(tham_so.du_lieu), Path(tham_so.chia), Path(tham_so.hinh))
    print(json.dumps({k: v for k, v in thong_ke.items() if k != "so_anh_moi_lop"}, indent=1))
