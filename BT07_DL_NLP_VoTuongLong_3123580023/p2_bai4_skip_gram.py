import matplotlib.pyplot as plt
import numpy as np

from dung_chung import KHO_P2, N_CHIEU, TU_VUNG_P2, cot_one_hot, cua_so, khoi, luu_hinh, noi_tu_nut, nut, one_hot, softmax, trong_so_minh_hoa

TAI_LIEU = "D3"
TU_MUC_TIEU = "tôi"
K = 1


def cac_cap():
    for tu, nc in cua_so(KHO_P2[TAI_LIEU], K):
        if tu == TU_MUC_TIEU:
            return [(tu, c) for c in nc]
    return []


def bang_kich_thuoc(v=len(TU_VUNG_P2), n=N_CHIEU):
    return [
        ["x (one-hot từ mục tiêu)", f"(1 × V) = (1 × {v})"],
        ["W (ma trận nhúng, tầng vào → ẩn)", f"(V × N) = ({v} × {n})"],
        ["h = x·W (vector biểu diễn từ)", f"(1 × N) = (1 × {n})"],
        ["W′ (tầng ẩn → ra)", f"(N × V) = ({n} × {v})"],
        ["u = h·W′ (điểm số)", f"(1 × V) = (1 × {v})"],
        ["ŷ = softmax(u)", f"(1 × V) = (1 × {v})"],
        ["y_c (one-hot mỗi từ ngữ cảnh)", f"(1 × V) = (1 × {v}), có {2 * K} vector"],
    ]


def minh_hoa():
    W, W2 = trong_so_minh_hoa()
    x = one_hot(TU_MUC_TIEU, TU_VUNG_P2)
    h = x @ W
    u = h @ W2
    y_hat = softmax(u)
    mat_mat = [(c, float(-np.log(y_hat[TU_VUNG_P2.index(c)]))) for _, c in cac_cap()]
    return {"W": W, "W2": W2, "x": x, "h": h, "u": u, "y_hat": y_hat, "mat_mat": mat_mat, "L": sum(m for _, m in mat_mat)}


def noi_day_du(ax, cac_a, xa, cac_b, xb, r=0.17):
    for ya in cac_a:
        for yb in cac_b:
            ax.plot([xa + r, xb - r], [ya, yb], color="#B0BEC5", lw=0.5, zorder=0)


def ve_so_do():
    fig, ax = plt.subplots(figsize=(11, 5.6))
    x_vao, x_an, cac_x_ra = 1.6, 4.8, [7.7, 10.2]
    i_vao = TU_VUNG_P2.index(TU_MUC_TIEU)
    cac_y_vao = cot_one_hot(ax, x_vao, 0, one_hot(TU_MUC_TIEU, TU_VUNG_P2), TU_VUNG_P2)
    cac_y_an = [0.6, 0, -0.6]
    noi_tu_nut(ax, x_vao, cac_y_vao[i_vao], x_an, cac_y_an)
    ax.text((x_vao + x_an) / 2, -1.75, f"x·W = hàng “{TU_MUC_TIEU}” của W", ha="center", fontsize=8, color="#1565C0")
    for (_, c), xr in zip(cac_cap(), cac_x_ra):
        cac_y_ra = cot_one_hot(ax, xr, 0, one_hot(c, TU_VUNG_P2), TU_VUNG_P2, nhan="phai" if xr == cac_x_ra[-1] else None)
        noi_day_du(ax, cac_y_an, x_an, cac_y_ra, xr)
        ax.text(xr, 2.05, f"ŷ = softmax(u)\nnhãn: one-hot(“{c}”)", ha="center", fontsize=8.5)
    for i, y in enumerate(cac_y_an):
        nut(ax, x_an, y, f"h{chr(0x2081 + i)}", mau="#FFF3E0", r=0.22, co=9)
    ax.text(x_vao, 2.05, f"x = one-hot(“{TU_MUC_TIEU}”)\n(1 × 8)", ha="center", fontsize=8.5)
    ax.text(x_an, 1.15, "h = x·W\n(1 × 3)", ha="center", fontsize=8.5)
    khoi(ax, 3.2, -2.35, 1.7, 0.5, "W (8 × 3)", "#E8F5E9")
    khoi(ax, 7.2, -2.35, 2.6, 0.5, "W′ (3 × 8), dùng chung", "#E8F5E9")
    ax.text(x_vao, -3.0, "Tầng vào", ha="center", fontsize=9, weight="bold")
    ax.text(x_an, -3.0, "Tầng ẩn (N = 3)", ha="center", fontsize=9, weight="bold")
    ax.text(9.0, -3.0, "Tầng ra (C = 2 cặp huấn luyện)", ha="center", fontsize=9, weight="bold")
    ax.set_xlim(0, 11.6)
    ax.set_ylim(-3.2, 2.5)
    ax.axis("off")
    return luu_hinh(fig, "p2_bai4_skip_gram.png")


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    print("so cap:", len(cac_cap()))
    kq = minh_hoa()
    print("h =", kq["h"], "y_hat =", kq["y_hat"], "L =", round(kq["L"], 4))
    print("Da luu:", ve_so_do().name)
