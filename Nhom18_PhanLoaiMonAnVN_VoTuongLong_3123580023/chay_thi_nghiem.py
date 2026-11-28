import argparse
import json
from pathlib import Path

import pandas as pd

from cau_hinh import FILE_CHIA, KE_HOACH_SEED, SO_EPOCH, THI_NGHIEM, THU_MUC_KET_QUA
from du_lieu import doc_bang_chia, tao_bo_nho_dem
from huan_luyen import chay
from tach_du_lieu import tim_thu_muc_anh


def tong_hop(thu_muc_ra):
    hang = []
    for f in sorted(Path(thu_muc_ra).glob("*/ket_qua.json")):
        k = json.load(open(f, encoding="utf-8"))
        hang.append(dict(ma=k["ma"], seed=k["seed"], ten=k["ten"], rq=k["rq"], pretrained=k["pretrained"],
                         augmentation=k["augmentation"], dong_bang=k["dong_bang"], tap_con=k["tap_con"],
                         so_anh_train=k["so_anh"]["train"], epoch_tot_nhat=k["epoch_tot_nhat"],
                         so_epoch_da_chay=k["so_epoch_da_chay"],
                         val_macro_f1=k["val"]["macro_f1"], test_macro_f1=k["test"]["macro_f1"],
                         test_accuracy=k["test"]["accuracy"], test_balanced_accuracy=k["test"]["balanced_accuracy"],
                         test_top5=k["test"]["top5_accuracy"], tong_tham_so=k["tong_tham_so"],
                         tham_so_huan_luyen=k["tham_so_huan_luyen"],
                         thoi_gian_huan_luyen_giay=k["thoi_gian_huan_luyen_giay"],
                         do_tre_ms_gpu=k["do_tre_ms_gpu"], do_tre_ms_cpu=k["do_tre_ms_cpu"], thiet_bi=k["thiet_bi"]))
    bang = pd.DataFrame(hang)
    bang.to_csv(Path(thu_muc_ra) / "tong_hop.csv", index=False)
    return bang


if __name__ == "__main__":
    ts = argparse.ArgumentParser()
    ts.add_argument("--du_lieu", required=True)
    ts.add_argument("--chia", default=str(FILE_CHIA))
    ts.add_argument("--ra", default=str(THU_MUC_KET_QUA))
    ts.add_argument("--thi_nghiem", nargs="+", default=list(THI_NGHIEM))
    ts.add_argument("--seed", nargs="*", type=int, default=None)
    ts.add_argument("--so_epoch", type=int, default=SO_EPOCH)
    ts.add_argument("--gioi_han", type=int, default=0)
    ts.add_argument("--bo_qua", nargs="*", default=[])
    ts.add_argument("--file_dem", default="/tmp/bo_nho_dem_anh.npy")
    ts.add_argument("--tien_trinh", type=int, default=4)
    tham_so = ts.parse_args()

    thu_muc_anh = tim_thu_muc_anh(Path(tham_so.du_lieu))
    bang = doc_bang_chia(tham_so.chia, tham_so.gioi_han)
    lop = bang.sort_values("nhan").drop_duplicates("nhan").lop.tolist()
    mang = tao_bo_nho_dem(thu_muc_anh, bang, tham_so.file_dem, tham_so.tien_trinh)
    print(f"cache {mang.shape}", flush=True)
    for ma in tham_so.thi_nghiem:
        for seed in (tham_so.seed or KE_HOACH_SEED[ma]):
            thu_muc = Path(tham_so.ra) / f"{ma}_seed{seed}"
            if (thu_muc / "ket_qua.json").exists() or thu_muc.name in tham_so.bo_qua:
                continue
            k = chay(ma, seed, bang, mang, thu_muc, tham_so.so_epoch, lop)
            print(f"XONG {ma} seed{seed} test_f1 {k['test']['macro_f1']:.4f} acc {k['test']['accuracy']:.4f}",
                  flush=True)
    print(tong_hop(tham_so.ra).to_string(), flush=True)
