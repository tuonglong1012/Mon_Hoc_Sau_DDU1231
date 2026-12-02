from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

THU_MUC_HINH = Path(__file__).resolve().parent / "hinh"

TU_VUNG_P2 = ["cũng", "học", "hôm_nay", "hôm_qua", "không", "lập_trình", "ngày_mai", "tôi"]
KHO_P2 = {
    "D1": ["hôm_qua", "tôi", "học", "lập_trình"],
    "D2": ["hôm_nay", "tôi", "cũng", "học", "lập_trình"],
    "D3": ["ngày_mai", "tôi", "không", "học", "lập_trình"],
}
N_CHIEU = 3
SEED = 7


def one_hot(tu, tu_vung):
    v = np.zeros(len(tu_vung))
    v[tu_vung.index(tu)] = 1.0
    return v


def cua_so(cau, k):
    ket_qua = []
    for i, tu in enumerate(cau):
        ngu_canh = cau[max(0, i - k) : i] + cau[i + 1 : i + 1 + k]
        ket_qua.append((tu, ngu_canh))
    return ket_qua


def trong_so_minh_hoa(v=len(TU_VUNG_P2), n=N_CHIEU, seed=SEED):
    rng = np.random.default_rng(seed)
    return np.round(rng.uniform(-0.5, 0.5, (v, n)), 2), np.round(rng.uniform(-0.5, 0.5, (n, v)), 2)


def softmax(z):
    e = np.exp(z - z.max())
    return e / e.sum()


def luu_hinh(fig, ten):
    THU_MUC_HINH.mkdir(exist_ok=True)
    duong_dan = THU_MUC_HINH / ten
    fig.savefig(duong_dan, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return duong_dan


def nut(ax, x, y, chu, mau="#E3F2FD", r=0.22, co=8):
    ax.add_patch(Circle((x, y), r, fc=mau, ec="#37474F", lw=1))
    ax.text(x, y, chu, ha="center", va="center", fontsize=co)


def khoi(ax, x, y, rong, cao, chu, mau, co=9):
    ax.add_patch(FancyBboxPatch((x - rong / 2, y - cao / 2), rong, cao, boxstyle="round,pad=0.04", fc=mau, ec="#37474F", lw=1.2))
    ax.text(x, y, chu, ha="center", va="center", fontsize=co)


def mui_ten(ax, dau, cuoi, nhan=None, mau="#37474F", lech=(0, 0.18), co=9):
    ax.add_patch(FancyArrowPatch(dau, cuoi, arrowstyle="-|>", mutation_scale=13, lw=1.3, color=mau))
    if nhan:
        ax.text((dau[0] + cuoi[0]) / 2 + lech[0], (dau[1] + cuoi[1]) / 2 + lech[1], nhan, ha="center", fontsize=co, color="#B71C1C")


def cot_one_hot(ax, x, y_giua, vector, tu_vung, mau_1="#1565C0", nhan="trai", khoang=0.42, r=0.17):
    n = len(vector)
    cac_y = [y_giua + (n - 1) / 2 * khoang - i * khoang for i in range(n)]
    for yi, v, tu in zip(cac_y, vector, tu_vung):
        nut(ax, x, yi, f"{int(v)}", mau="#BBDEFB" if v else "white", r=r, co=8)
        if nhan:
            ax.text(x - r - 0.12 if nhan == "trai" else x + r + 0.12, yi, tu, ha="right" if nhan == "trai" else "left", va="center", fontsize=7, color=mau_1 if v else "#78909C")
    return cac_y


def noi_tu_nut(ax, xa, ya, xb, cac_yb, mau="#1565C0", ra=0.17, rb=0.22, lw=1.0):
    for yb in cac_yb:
        ax.plot([xa + ra, xb - rb], [ya, yb], color=mau, lw=lw, zorder=0)
