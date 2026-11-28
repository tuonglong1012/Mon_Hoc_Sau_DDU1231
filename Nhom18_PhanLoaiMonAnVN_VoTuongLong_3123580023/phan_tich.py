import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from cau_hinh import THI_NGHIEM, THU_MUC_HINH, THU_MUC_KET_QUA
from danh_gia import ma_tran_nham_lan

MAU = {"E0": "#7f7f7f", "E1": "#1f77b4", "E2": "#d62728", "E3": "#2ca02c", "E4": "#9467bd", "E5": "#17becf",
       "E6": "#ff7f0e"}
TEN_NGAN = {"E0": "E0 CNN nhỏ", "E1": "E1 Full", "E2": "E2 −pretrained", "E3": "E3 −augmentation",
            "E4": "E4 đóng băng backbone", "E5": "E5 Full, 20% train", "E6": "E6 −pretrained, 20% train"}
CHI_SO = ["macro_f1", "accuracy", "balanced_accuracy", "top5_accuracy"]


def doc_ket_qua(thu_muc=THU_MUC_KET_QUA):
    ket_qua = {}
    for f in sorted(Path(thu_muc).glob("E*_seed*/ket_qua.json")):
        k = json.load(open(f, encoding="utf-8"))
        k["nhat_ky"] = pd.read_csv(f.parent / "nhat_ky.csv")
        du_doan = np.load(f.parent / "du_doan_test.npz")
        k["y"], k["logits"] = du_doan["y"], du_doan["logits"].astype(np.float32)
        ket_qua[(k["ma"], k["seed"])] = k
    return ket_qua


def bang_tong_hop(ket_qua):
    hang = []
    for ma in THI_NGHIEM:
        cac_lan = [k for (m, _), k in ket_qua.items() if m == ma]
        if not cac_lan:
            continue
        dong = dict(ma=ma, ten=TEN_NGAN[ma], so_seed=len(cac_lan), so_anh_train=cac_lan[0]["so_anh"]["train"])
        for c in CHI_SO:
            gia_tri = np.array([k["test"][c] for k in cac_lan])
            dong[f"{c}_tb"] = gia_tri.mean()
            dong[f"{c}_std"] = gia_tri.std(ddof=1) if len(gia_tri) > 1 else np.nan
        dong["val_macro_f1_tb"] = np.mean([k["val"]["macro_f1"] for k in cac_lan])
        dong["epoch_tot_nhat_tb"] = np.mean([k["epoch_tot_nhat"] for k in cac_lan])
        dong["phut_huan_luyen_tb"] = np.mean([k["thoi_gian_huan_luyen_giay"] for k in cac_lan]) / 60
        dong["tong_tham_so"] = cac_lan[0]["tong_tham_so"]
        dong["tham_so_huan_luyen"] = cac_lan[0]["tham_so_huan_luyen"]
        dong["do_tre_ms_gpu"] = np.mean([k["do_tre_ms_gpu"] for k in cac_lan])
        dong["do_tre_ms_cpu"] = np.mean([k["do_tre_ms_cpu"] for k in cac_lan])
        nk = [k["nhat_ky"] for k in cac_lan]
        dong["khoang_cach_train_val_acc"] = np.mean([n.train_acc.iloc[-1] - n.val_acc.iloc[-1] for n in nk])
        hang.append(dong)
    return pd.DataFrame(hang)


def gia_tri_seed(ket_qua, ma, chi_so="macro_f1"):
    return {s: k["test"][chi_so] for (m, s), k in ket_qua.items() if m == ma}


def chenh_lech(ket_qua, a, b):
    ga, gb = gia_tri_seed(ket_qua, a), gia_tri_seed(ket_qua, b)
    chung = sorted(set(ga) & set(gb))
    hieu = np.array([ga[s] - gb[s] for s in chung])
    return dict(so_sanh=f"{a} - {b}", tb_a=float(np.mean(list(ga.values()))), tb_b=float(np.mean(list(gb.values()))),
                chenh_tb=float(np.mean(list(ga.values())) - np.mean(list(gb.values()))),
                seed_chung=chung, chenh_theo_seed=hieu.round(4).tolist(),
                std_chenh=float(hieu.std(ddof=1)) if len(hieu) > 1 else None,
                cung_dau_moi_seed=bool((np.sign(hieu) == np.sign(hieu[0])).all()) if len(hieu) else None)


def tra_loi_rq(ket_qua):
    rq1 = dict(
        pretrained_vs_scratch_100=chenh_lech(ket_qua, "E1", "E2"),
        pretrained_vs_scratch_20=chenh_lech(ket_qua, "E5", "E6"),
        full_vs_cnn_nho=chenh_lech(ket_qua, "E1", "E0"),
        mat_khi_con_20_pretrained=chenh_lech(ket_qua, "E1", "E5"),
        mat_khi_con_20_scratch=chenh_lech(ket_qua, "E2", "E6"),
    )
    rq1["khoang_cach_tang_khi_it_du_lieu"] = rq1["pretrained_vs_scratch_20"]["chenh_tb"] > \
        rq1["pretrained_vs_scratch_100"]["chenh_tb"]
    rq2 = dict(dong_gop_augmentation=chenh_lech(ket_qua, "E1", "E3"),
               dong_gop_fine_tune_toan_bo=chenh_lech(ket_qua, "E1", "E4"))
    return dict(RQ1=rq1, RQ2=rq2)


def ve_duong_hoc(ket_qua, file):
    hinh, truc = plt.subplots(1, 3, figsize=(16, 4.6))
    for ma in THI_NGHIEM:
        if (ma, 42) not in ket_qua:
            continue
        nk = ket_qua[(ma, 42)]["nhat_ky"]
        truc[0].plot(nk.epoch, nk.train_loss, color=MAU[ma], label=TEN_NGAN[ma])
        truc[1].plot(nk.epoch, nk.val_loss, color=MAU[ma], label=TEN_NGAN[ma])
        truc[2].plot(nk.epoch, nk.val_macro_f1, color=MAU[ma], label=TEN_NGAN[ma])
    for t, tieu_de in zip(truc, ["Loss train", "Loss validation", "Macro-F1 validation"]):
        t.set_title(tieu_de)
        t.set_xlabel("Epoch")
        t.grid(alpha=0.3)
    truc[2].legend(fontsize=8, loc="lower right")
    hinh.tight_layout()
    hinh.savefig(file, dpi=150)
    plt.close(hinh)


def ve_overfitting(ket_qua, file):
    cac_ma = [m for m in ["E1", "E2", "E3", "E5", "E6"] if (m, 42) in ket_qua]
    hinh, truc = plt.subplots(1, len(cac_ma), figsize=(3.4 * len(cac_ma), 3.4), sharey=True)
    for t, ma in zip(truc, cac_ma):
        nk = ket_qua[(ma, 42)]["nhat_ky"]
        t.plot(nk.epoch, nk.train_acc, color=MAU[ma], label="train")
        t.plot(nk.epoch, nk.val_acc, color=MAU[ma], linestyle="--", label="validation")
        t.set_title(TEN_NGAN[ma], fontsize=10)
        t.set_xlabel("Epoch")
        t.grid(alpha=0.3)
    truc[0].set_ylabel("Accuracy")
    truc[0].legend(fontsize=8)
    hinh.tight_layout()
    hinh.savefig(file, dpi=150)
    plt.close(hinh)


def ve_so_sanh(bang, file):
    hinh, truc = plt.subplots(figsize=(10, 4.6))
    x = np.arange(len(bang))
    truc.bar(x, bang.macro_f1_tb, yerr=bang.macro_f1_std.fillna(0), capsize=4,
             color=[MAU[m] for m in bang.ma])
    for i, (tb, sd) in enumerate(zip(bang.macro_f1_tb, bang.macro_f1_std)):
        nhan = f"{tb:.3f}" if np.isnan(sd) else f"{tb:.3f}\n±{sd:.3f}"
        truc.text(i, tb + 0.015, nhan, ha="center", fontsize=9)
    truc.axhline(0.7754, color="black", linestyle=":", linewidth=1)
    truc.text(-0.45, 0.7754 + 0.012, "Accuracy bài báo gốc 0,7754", ha="left", fontsize=8)
    truc.set_xticks(x, bang.ten, rotation=20, ha="right", fontsize=9)
    truc.set_ylabel("Macro-F1 trên test")
    truc.set_ylim(0, 1)
    truc.grid(axis="y", alpha=0.3)
    hinh.tight_layout()
    hinh.savefig(file, dpi=150)
    plt.close(hinh)


def ve_luong_du_lieu(ket_qua, file):
    hinh, truc = plt.subplots(figsize=(5.5, 4))
    for ma_day, ma_it, ten in [("E1", "E5", "Pretrained"), ("E2", "E6", "Scratch")]:
        y = [np.mean(list(gia_tri_seed(ket_qua, ma_it).values())), np.mean(list(gia_tri_seed(ket_qua, ma_day).values()))]
        so_anh = [ket_qua[(ma_it, 42)]["so_anh"]["train"], ket_qua[(ma_day, 42)]["so_anh"]["train"]]
        truc.plot(so_anh, y, "o-", color=MAU[ma_day], label=ten)
        for a, b in zip(so_anh, y):
            truc.text(a, b + 0.02, f"{b:.3f}", ha="center", fontsize=9)
    truc.set_xlabel("Số ảnh train")
    truc.set_ylabel("Macro-F1 trên test")
    truc.set_ylim(0, 1)
    truc.grid(alpha=0.3)
    truc.legend()
    hinh.tight_layout()
    hinh.savefig(file, dpi=150)
    plt.close(hinh)


def ve_ma_tran(k, lop, file):
    cm = ma_tran_nham_lan(k["y"], k["logits"].argmax(1), len(lop))
    cm_chuan = cm / cm.sum(1, keepdims=True)
    hinh, truc = plt.subplots(figsize=(12, 10.5))
    anh = truc.imshow(cm_chuan, cmap="Blues", vmin=0, vmax=1)
    for i in range(len(lop)):
        for j in range(len(lop)):
            if cm[i, j] and (i == j or cm_chuan[i, j] >= 0.05):
                truc.text(j, i, f"{cm_chuan[i, j]:.2f}", ha="center", va="center", fontsize=6,
                          color="white" if cm_chuan[i, j] > 0.5 else "black")
    truc.set_xticks(range(len(lop)), lop, rotation=90, fontsize=8)
    truc.set_yticks(range(len(lop)), lop, fontsize=8)
    truc.set_xlabel("Dự đoán")
    truc.set_ylabel("Nhãn thật")
    hinh.colorbar(anh, fraction=0.04)
    hinh.tight_layout()
    hinh.savefig(file, dpi=150)
    plt.close(hinh)
    return cm


def cap_nham_nhieu_nhat(cm, lop, so_cap=10):
    tam = cm.astype(float).copy()
    np.fill_diagonal(tam, 0)
    chi_so = np.dstack(np.unravel_index(np.argsort(-tam, axis=None)[:so_cap], tam.shape))[0]
    return [dict(that=lop[i], du_doan=lop[j], so_anh=int(cm[i, j]), ty_le=round(cm[i, j] / cm[i].sum(), 4))
            for i, j in chi_so]


def f1_theo_lop_tb(ket_qua, ma):
    return np.mean([k["test"]["f1_theo_lop"] for (m, _), k in ket_qua.items() if m == ma], axis=0)


def ve_f1_theo_lop(ket_qua, lop, file):
    f1_e1, f1_e2 = f1_theo_lop_tb(ket_qua, "E1"), f1_theo_lop_tb(ket_qua, "E2")
    thu_tu = np.argsort(f1_e1)
    hinh, truc = plt.subplots(figsize=(8, 9))
    y = np.arange(len(lop))
    truc.barh(y - 0.2, f1_e2[thu_tu], height=0.4, color=MAU["E2"], label=TEN_NGAN["E2"])
    truc.barh(y + 0.2, f1_e1[thu_tu], height=0.4, color=MAU["E1"], label=TEN_NGAN["E1"])
    truc.set_yticks(y, [lop[i] for i in thu_tu], fontsize=8)
    truc.set_xlabel("F1 trên test (trung bình 3 seed)")
    truc.set_xlim(0, 1)
    truc.grid(axis="x", alpha=0.3)
    truc.legend(loc="lower right", fontsize=8)
    hinh.tight_layout()
    hinh.savefig(file, dpi=150)
    plt.close(hinh)
    return {lop[i]: dict(E1=round(float(f1_e1[i]), 4), E2=round(float(f1_e2[i]), 4)) for i in thu_tu}


def dinh_dang(tb, sd):
    return f"{tb:.4f}" if np.isnan(sd) else f"{tb:.4f} ± {sd:.4f}"


if __name__ == "__main__":
    THU_MUC_HINH.mkdir(exist_ok=True)
    ket_qua = doc_ket_qua()
    lop = ket_qua[("E1", 42)]["lop"]
    bang = bang_tong_hop(ket_qua)
    bang.round(4).to_csv(THU_MUC_KET_QUA / "bang_tong_hop.csv", index=False)
    rq = tra_loi_rq(ket_qua)
    ve_duong_hoc(ket_qua, THU_MUC_HINH / "duong_hoc.png")
    ve_overfitting(ket_qua, THU_MUC_HINH / "train_val_accuracy.png")
    ve_so_sanh(bang, THU_MUC_HINH / "so_sanh_thi_nghiem.png")
    ve_luong_du_lieu(ket_qua, THU_MUC_HINH / "luong_du_lieu.png")
    cm = ve_ma_tran(ket_qua[("E1", 42)], lop, THU_MUC_HINH / "ma_tran_nham_lan_E1.png")
    f1_lop = ve_f1_theo_lop(ket_qua, lop, THU_MUC_HINH / "f1_theo_lop.png")
    phan_tich = dict(rq=rq, cap_nham_E1_seed42=cap_nham_nhieu_nhat(cm, lop), f1_theo_lop=f1_lop,
                     lop_yeu_nhat_E1=list(f1_lop)[:5])
    with open(THU_MUC_KET_QUA / "phan_tich.json", "w", encoding="utf-8") as f:
        json.dump(phan_tich, f, ensure_ascii=False, indent=1)
    for _, d in bang.iterrows():
        print(f"{d.ma} n={d.so_seed} f1 {dinh_dang(d.macro_f1_tb, d.macro_f1_std)} acc "
              f"{dinh_dang(d.accuracy_tb, d.accuracy_std)} top5 {d.top5_accuracy_tb:.4f} "
              f"gap {d.khoang_cach_train_val_acc:.3f} ep {d.epoch_tot_nhat_tb:.1f}")
    for nhom in rq.values():
        for ten, v in nhom.items():
            print(ten, v if isinstance(v, bool) else (round(v["chenh_tb"], 4), v["chenh_theo_seed"]))
    print("nham", [(c["that"], c["du_doan"], c["so_anh"]) for c in phan_tich["cap_nham_E1_seed42"][:5]])
    print("yeu", [(l, f1_lop[l]["E1"]) for l in phan_tich["lop_yeu_nhat_E1"]])
