from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image
from torch.utils.data import Dataset
from torchvision.transforms import v2

from cau_hinh import DO_LECH, KICH_THUOC_ANH, KICH_THUOC_LUU, TRUNG_BINH

CAC_TAP = ["train", "val", "test"]


def doc_anh_vuong(duong_dan, canh=KICH_THUOC_LUU):
    with Image.open(duong_dan) as anh:
        anh.draft("RGB", (canh * 2, canh * 2))
        anh = anh.convert("RGB")
        ty_le = canh / min(anh.size)
        anh = anh.resize((max(canh, round(anh.width * ty_le)), max(canh, round(anh.height * ty_le))), Image.BILINEAR)
        trai, tren = (anh.width - canh) // 2, (anh.height - canh) // 2
        return np.asarray(anh.crop((trai, tren, trai + canh, tren + canh)), dtype=np.uint8)


def doc_bang_chia(file_chia, gioi_han=0):
    bang = pd.read_csv(file_chia, keep_default_na=False)
    bang = bang[bang.tap.isin(CAC_TAP)]
    if gioi_han:
        bang = bang.groupby(["tap", "lop"], sort=False).head(gioi_han)
    bang = bang.reset_index(drop=True)
    bang["tap_con"] = bang.tap_con.astype(str).str.lower() == "true"
    return bang


def tao_bo_nho_dem(thu_muc_anh, bang, file_dem, so_tien_trinh):
    file_dem = Path(file_dem)
    hinh_dang = (len(bang), KICH_THUOC_LUU, KICH_THUOC_LUU, 3)
    if file_dem.exists():
        mang = np.load(file_dem, mmap_mode="r")
        if mang.shape == hinh_dang:
            return mang
    mang = np.lib.format.open_memmap(file_dem, mode="w+", dtype=np.uint8, shape=hinh_dang)
    danh_sach = [str(Path(thu_muc_anh) / d) for d in bang.duong_dan]
    with Pool(so_tien_trinh) as pool:
        for i, anh in enumerate(pool.imap(doc_anh_vuong, danh_sach, chunksize=32)):
            mang[i] = anh
    mang.flush()
    del mang
    return np.load(file_dem, mmap_mode="r")


def bien_doi(augmentation):
    chuan_hoa = [v2.ToDtype(torch.float32, scale=True), v2.Normalize(TRUNG_BINH, DO_LECH)]
    if augmentation:
        return v2.Compose([
            v2.RandomResizedCrop(KICH_THUOC_ANH, scale=(0.5, 1.0), antialias=True),
            v2.RandomHorizontalFlip(),
            v2.ColorJitter(0.2, 0.2, 0.2, 0.02),
            *chuan_hoa,
        ])
    return v2.Compose([v2.CenterCrop(KICH_THUOC_ANH), *chuan_hoa])


class TapAnh(Dataset):
    def __init__(self, mang, vi_tri, nhan, phep_bien_doi):
        self.mang = mang
        self.vi_tri = np.asarray(vi_tri)
        self.nhan = torch.as_tensor(np.asarray(nhan), dtype=torch.long)
        self.phep_bien_doi = phep_bien_doi

    def __len__(self):
        return len(self.vi_tri)

    def __getitem__(self, i):
        anh = torch.from_numpy(np.ascontiguousarray(self.mang[self.vi_tri[i]])).permute(2, 0, 1)
        return self.phep_bien_doi(anh), self.nhan[i]


def tao_cac_tap(mang, bang, augmentation, tap_con):
    cac_tap = {}
    for tap in CAC_TAP:
        dieu_kien = bang.tap == tap
        if tap == "train" and tap_con:
            dieu_kien &= bang.tap_con
        chon = bang.index[dieu_kien].to_numpy()
        phep = bien_doi(augmentation and tap == "train")
        cac_tap[tap] = TapAnh(mang, chon, bang.nhan.to_numpy()[chon], phep)
    return cac_tap
