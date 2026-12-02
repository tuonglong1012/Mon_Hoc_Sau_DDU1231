import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from rnn_co_ban import luu_hinh

SO_BUOC = 3
MAU_X = "#E3F2FD"
MAU_A = "#FFF3E0"
MAU_Y = "#E8F5E9"


def o(ax, x, y, chu, mau, rong=1.1, cao=0.7):
    ax.add_patch(FancyBboxPatch((x - rong / 2, y - cao / 2), rong, cao, boxstyle="round,pad=0.05", fc=mau, ec="#37474F", lw=1.3))
    ax.text(x, y, chu, ha="center", va="center", fontsize=12)


def mui_ten(ax, dau, cuoi, nhan=None, lech=(0.0, 0.0), mau="#37474F"):
    ax.add_patch(FancyArrowPatch(dau, cuoi, arrowstyle="-|>", mutation_scale=14, lw=1.4, color=mau))
    if nhan:
        ax.text((dau[0] + cuoi[0]) / 2 + lech[0], (dau[1] + cuoi[1]) / 2 + lech[1], nhan, fontsize=10, color="#B71C1C", ha="center", va="center")


def ve_do_thi():
    fig, ax = plt.subplots(figsize=(11, 4.6))
    khoang = 2.6
    o(ax, 0, 2, "a⟨0⟩", MAU_A)
    for t in range(1, SO_BUOC + 1):
        cx = t * khoang
        o(ax, cx, 0, f"x⟨{t}⟩", MAU_X)
        o(ax, cx, 2, f"R\na⟨{t}⟩", MAU_A, cao=0.95)
        o(ax, cx, 4, f"ŷ⟨{t}⟩", MAU_Y)
        mui_ten(ax, (cx, 0.4), (cx, 1.48), "W_ax", (0.35, 0))
        mui_ten(ax, (cx, 2.52), (cx, 3.6), "W_ya, b_y", (0.55, 0))
        mui_ten(ax, (cx - khoang + 0.6, 2), (cx - 0.6, 2), "W_aa, b_a", (0, 0.28))
    ax.text(SO_BUOC * khoang + 1.2, 2, "…", fontsize=20, va="center")
    ax.text(SO_BUOC * khoang / 2 + 0.6, -0.95, "Cùng một bộ (W_ax, W_aa, W_ya, b_a, b_y) dùng lại ở mọi bước thời gian t", ha="center", fontsize=10, style="italic")
    ax.set_xlim(-0.8, SO_BUOC * khoang + 1.8)
    ax.set_ylim(-1.3, 4.6)
    ax.axis("off")
    return luu_hinh(fig, "bai3_do_thi_rnn.png")


if __name__ == "__main__":
    print("Da luu:", ve_do_thi().name)
