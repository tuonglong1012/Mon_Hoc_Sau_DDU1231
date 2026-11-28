import argparse
import json
import os
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

from cau_hinh import FILE_CHIA, NGUONG_TRUNG, SEED_CHIA, TY_LE_TAP_CON, TY_LE_VAL

TEN_TAP = {"train": "train", "training": "train", "validate": "val", "validation": "val", "val": "val",
           "valid": "val", "test": "test", "testing": "test"}
DUOI_ANH = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
BANG_BIT = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)


def tim_thu_muc_anh(goc):
    for thu_muc, con, _ in os.walk(goc):
        if sum(c.lower() in TEN_TAP for c in con) >= 2:
            return Path(thu_muc)
        if thu_muc.count(os.sep) - str(goc).count(os.sep) > 4:
            con.clear()
    raise FileNotFoundError("Khong tim thay thu muc anh")


def liet_ke_anh(thu_muc_anh):
    hang = []
    for thu_muc_tap in sorted(thu_muc_anh.iterdir()):
        tap = TEN_TAP.get(thu_muc_tap.name.lower())
        if tap is None or not thu_muc_tap.is_dir():
            continue
        for thu_muc_lop in sorted(thu_muc_tap.iterdir()):
            if not thu_muc_lop.is_dir():
                continue
            for f in sorted(thu_muc_lop.iterdir()):
                if f.suffix.lower() in DUOI_ANH:
                    hang.append(dict(duong_dan=f.relative_to(thu_muc_anh).as_posix(), lop=thu_muc_lop.name, tap_goc=tap))
    return pd.DataFrame(hang)


def doc_thong_tin(duong_dan):
    try:
        with Image.open(duong_dan) as anh:
            rong, cao = anh.size
            anh.draft("RGB", (64, 64))
            xam = np.asarray(anh.convert("L").resize((9, 8), Image.BILINEAR), dtype=np.int16)
        bit = xam[:, 1:] > xam[:, :-1]
        return True, rong, cao, np.packbits(bit).tobytes()
    except Exception:
        return False, 0, 0, bytes(8)


def khoang_cach(a, b):
    return BANG_BIT[a[:, None, :] ^ b[None, :, :]].sum(-1, dtype=np.int32)


def tim_trung(chi_so_a, chi_so_b, ma_bam, cung_tap):
    ket_qua = {}
    if len(chi_so_a) == 0 or len(chi_so_b) == 0:
        return ket_qua
    b = ma_bam[chi_so_b]
    for dau in range(0, len(chi_so_a), 256):
        khoi = chi_so_a[dau:dau + 256]
        d = khoang_cach(ma_bam[khoi], b)
        if cung_tap:
            vi_tri_a = np.arange(dau, dau + len(khoi))[:, None]
            d = np.where(np.arange(len(chi_so_b))[None, :] < vi_tri_a, d, 99)
        for hang, cot in zip(*np.nonzero(d <= NGUONG_TRUNG)):
            ket_qua.setdefault(int(khoi[hang]), int(chi_so_b[cot]))
    return ket_qua


def chia_theo_lop(bang, chi_so, ty_le, rng):
    chon = []
    for _, nhom in bang.loc[chi_so].groupby("lop"):
        so = max(1, int(round(len(nhom) * ty_le)))
        chon.extend(rng.choice(nhom.index.to_numpy(), so, replace=False).tolist())
    return sorted(chon)


def tach(goc, file_ra, so_tien_trinh):
    thu_muc_anh = tim_thu_muc_anh(goc)
    bang = liet_ke_anh(thu_muc_anh)
    with Pool(so_tien_trinh) as pool:
        thong_tin = pool.map(doc_thong_tin, [str(thu_muc_anh / d) for d in bang.duong_dan], chunksize=64)
    bang["doc_duoc"] = [t[0] for t in thong_tin]
    bang["rong"] = [t[1] for t in thong_tin]
    bang["cao"] = [t[2] for t in thong_tin]
    ma_bam = np.frombuffer(b"".join(t[3] for t in thong_tin), dtype=np.uint8).reshape(-1, 8)

    lop = sorted(bang.lop.unique())
    bang["nhan"] = bang.lop.map({ten: i for i, ten in enumerate(lop)})
    bang["tap"] = bang.tap_goc
    bang["ly_do_loai"] = ""
    bang["trung_voi"] = ""
    bang.loc[~bang.doc_duoc, ["tap", "ly_do_loai"]] = ["loai", "loi_doc_anh"]

    rng = np.random.default_rng(SEED_CHIA)
    co_val_goc = (bang.tap_goc == "val").any()
    if not co_val_goc:
        chi_so_train = bang.index[bang.tap == "train"]
        bang.loc[chia_theo_lop(bang, chi_so_train, TY_LE_VAL, rng), "tap"] = "val"

    def danh_dau(trung, ly_do):
        for i, j in trung.items():
            bang.loc[i, ["tap", "ly_do_loai", "trung_voi"]] = ["loai", ly_do, bang.duong_dan[j]]

    def lay(tap):
        return bang.index[bang.tap == tap].to_numpy()

    trung_trong_test = tim_trung(lay("test"), lay("test"), ma_bam, True)
    danh_dau(tim_trung(lay("val"), lay("test"), ma_bam, False), "trung_val_test")
    danh_dau(tim_trung(lay("val"), lay("val"), ma_bam, True), "trung_trong_val")
    danh_dau(tim_trung(lay("train"), np.concatenate([lay("test"), lay("val")]), ma_bam, False), "trung_train_val_test")
    danh_dau(tim_trung(lay("train"), lay("train"), ma_bam, True), "trung_trong_train")

    bang["tap_con"] = False
    bang.loc[chia_theo_lop(bang, lay("train"), TY_LE_TAP_CON, rng), "tap_con"] = True

    cot = ["duong_dan", "lop", "nhan", "tap", "tap_goc", "tap_con", "rong", "cao", "ly_do_loai", "trung_voi"]
    file_ra.parent.mkdir(parents=True, exist_ok=True)
    bang[cot].to_csv(file_ra, index=False, encoding="utf-8")

    thong_ke = dict(
        thu_muc_anh=thu_muc_anh.name,
        tong_anh=int(len(bang)),
        so_lop=len(lop),
        lop=lop,
        co_val_goc=bool(co_val_goc),
        so_anh_theo_tap_goc=bang.tap_goc.value_counts().to_dict(),
        so_anh_theo_tap=bang.tap.value_counts().to_dict(),
        ly_do_loai=bang.ly_do_loai[bang.ly_do_loai != ""].value_counts().to_dict(),
        trung_trong_test_giu_nguyen=len(trung_trong_test),
        so_anh_tap_con=int(bang.tap_con.sum()),
        nguong_hamming=NGUONG_TRUNG,
        seed=SEED_CHIA,
    )
    with open(file_ra.with_name("thong_ke_chia.json"), "w", encoding="utf-8") as f:
        json.dump(thong_ke, f, ensure_ascii=False, indent=1)
    return bang, thong_ke


if __name__ == "__main__":
    ts = argparse.ArgumentParser()
    ts.add_argument("--du_lieu", required=True)
    ts.add_argument("--ra", default=str(FILE_CHIA))
    ts.add_argument("--tien_trinh", type=int, default=4)
    tham_so = ts.parse_args()
    _, thong_ke = tach(Path(tham_so.du_lieu), Path(tham_so.ra), tham_so.tien_trinh)
    print(json.dumps({k: v for k, v in thong_ke.items() if k != "lop"}, indent=1))
