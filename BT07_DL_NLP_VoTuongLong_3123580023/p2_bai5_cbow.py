import matplotlib.pyplot as plt
import numpy as np

from dung_chung import KHO_P2, N_CHIEU, TU_VUNG_P2, cot_one_hot, cua_so, khoi, luu_hinh, noi_tu_nut, nut, one_hot, softmax, trong_so_minh_hoa
from p2_bai4_skip_gram import noi_day_du

TAI_LIEU = "D1"
TU_MUC_TIEU = "học"
K = 1


def tu_ngu_canh():
    for tu, nc in cua_so(KHO_P2[TAI_LIEU], K):
        if tu == TU_MUC_TIEU:
            return nc
    return []


def bang_kich_thuoc(v=len(TU_VUNG_P2), n=N_CHIEU):
    c = len(tu_ngu_canh())
    return [
        ["x_c (one-hot mỗi từ ngữ cảnh)", f"(1 × V) = (1 × {v}), có C = {c} vector"],
        ["X (ghép C vector ngữ cảnh)", f"(C × V) = ({c} × {v})"],
        ["W (ma trận nhúng, dùng chung)", f"(V × N) = ({v} × {n})"],
        ["v_c = x_c·W", f"(1 × N) = (1 × {n}) mỗi từ"],
        ["h = (1/C)·Σ v_c", f"(1 × N) = (1 × {n})"],
        ["W′ (tầng ẩn → ra)", f"(N × V) = ({n} × {v})"],
        ["u = h·W′, ŷ = softmax(u)", f"(1 × V) = (1 × {v})"],
        ["y (one-hot từ mục tiêu)", f"(1 × V) = (1 × {v})"],
    ]


def minh_hoa():
    W, W2 = trong_so_minh_hoa()
    cac_x = {c: one_hot(c, TU_VUNG_P2) for c in tu_ngu_canh()}
    cac_v = {c: x @ W for c, x in cac_x.items()}
    h = np.mean(list(cac_v.values()), axis=0)
    u = h @ W2
    y_hat = softmax(u)
    return {"W": W, "W2": W2, "cac_x": cac_x, "cac_v": cac_v, "h": h, "u": u, "y_hat": y_hat, "L": float(-np.log(y_hat[TU_VUNG_P2.index(TU_MUC_TIEU)])), "du_doan": TU_VUNG_P2[int(np.argmax(y_hat))]}


def ve_so_do():
    fig, ax = plt.subplots(figsize=(10, 7.2))
    x_vao, x_an, x_ra = 1.8, 5.0, 8.2
    cac_y_an = [0.6, 0, -0.6]
    mau = ["#3949AB", "#E64A19"]
    for c, y_giua, m in zip(tu_ngu_canh(), [1.75, -1.75], mau):
        cac_y = cot_one_hot(ax, x_vao, y_giua, one_hot(c, TU_VUNG_P2), TU_VUNG_P2, khoang=0.36, r=0.15)
        noi_tu_nut(ax, x_vao, cac_y[TU_VUNG_P2.index(c)], x_an, cac_y_an, mau=m, ra=0.15)
        ax.text(x_vao + 0.35, y_giua + 1.25 if y_giua > 0 else y_giua - 1.5, f"one-hot(“{c}”), 1 × 8", fontsize=8.5, color=m)
    for i, y in enumerate(cac_y_an):
        nut(ax, x_an, y, f"h{chr(0x2081 + i)}", mau="#FFF3E0", r=0.22, co=9)
    ax.text(x_an, 1.0, "h = (x₁·W + x₂·W) / 2\n(1 × 3), trung bình", ha="center", fontsize=8.5)
    cac_y_ra = cot_one_hot(ax, x_ra, 0, one_hot(TU_MUC_TIEU, TU_VUNG_P2), TU_VUNG_P2, nhan="phai")
    noi_day_du(ax, cac_y_an, x_an, cac_y_ra, x_ra)
    ax.text(x_ra, 1.95, f"ŷ = softmax(h·W′)\nnhãn: one-hot(“{TU_MUC_TIEU}”)", ha="center", fontsize=8.5)
    khoi(ax, 5.0, 2.75, 2.0, 0.42, "W (8 × 3), dùng chung", "#E8F5E9", co=8)
    khoi(ax, 6.6, -1.6, 1.5, 0.42, "W′ (3 × 8)", "#E8F5E9", co=8)
    ax.text(x_vao, -3.85, "Tầng vào (C = 2)", ha="center", fontsize=9, weight="bold")
    ax.text(x_an, -3.85, "Tầng ẩn (N = 3)", ha="center", fontsize=9, weight="bold")
    ax.text(x_ra, -3.85, "Tầng ra", ha="center", fontsize=9, weight="bold")
    ax.set_xlim(0.2, 9.6)
    ax.set_ylim(-4.0, 3.4)
    ax.axis("off")
    return luu_hinh(fig, "p2_bai5_cbow.png")


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    kq = minh_hoa()
    print("so tu ngu canh:", len(tu_ngu_canh()))
    print("h =", kq["h"], "y_hat =", kq["y_hat"], "L =", round(kq["L"], 4))
    print("Da luu:", ve_so_do().name)
