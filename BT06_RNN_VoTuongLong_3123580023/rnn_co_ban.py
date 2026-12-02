from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

THU_MUC_HINH = Path(__file__).resolve().parent / "hinh"


def one_hot(ky_tu, tu_vung):
    x = np.zeros((len(tu_vung), 1))
    x[tu_vung.index(ky_tu), 0] = 1.0
    return x


def softmax(z):
    e = np.exp(z - z.max())
    return e / e.sum()


def lan_truyen_tien(cac_x, tham_so, a0=None):
    w_ax, w_aa, w_ya, b_a, b_y = (tham_so[k] for k in ("W_ax", "W_aa", "W_ya", "b_a", "b_y"))
    a = np.zeros((w_aa.shape[0], 1)) if a0 is None else a0
    bo_nho = {"x": [], "a": [a], "z_a": []}
    for x in cac_x:
        z_a = w_aa @ a + w_ax @ x + b_a
        a = np.tanh(z_a)
        bo_nho["x"].append(x)
        bo_nho["z_a"].append(z_a)
        bo_nho["a"].append(a)
    z_y = w_ya @ a + b_y
    bo_nho["z_y"] = z_y
    bo_nho["y_hat"] = softmax(z_y)
    return bo_nho


def mat_mat(y_hat, y):
    return float(-np.sum(y * np.log(y_hat)))


def lan_truyen_nguoc(bo_nho, y, tham_so):
    w_aa, w_ya = tham_so["W_aa"], tham_so["W_ya"]
    T = len(bo_nho["x"])
    dz_y = bo_nho["y_hat"] - y
    grad = {
        "W_ya": dz_y @ bo_nho["a"][T].T,
        "b_y": dz_y.copy(),
        "W_ax": np.zeros_like(tham_so["W_ax"]),
        "W_aa": np.zeros_like(w_aa),
        "b_a": np.zeros_like(tham_so["b_a"]),
    }
    da = w_ya.T @ dz_y
    cac_buoc = []
    for t in range(T, 0, -1):
        a_t, a_truoc, x_t = bo_nho["a"][t], bo_nho["a"][t - 1], bo_nho["x"][t - 1]
        dz_a = da * (1 - a_t ** 2)
        dw_ax, dw_aa = dz_a @ x_t.T, dz_a @ a_truoc.T
        grad["W_ax"] += dw_ax
        grad["W_aa"] += dw_aa
        grad["b_a"] += dz_a
        cac_buoc.append({"t": t, "da": da.copy(), "dz_a": dz_a, "dW_ax": dw_ax, "dW_aa": dw_aa})
        da = w_aa.T @ dz_a
    return grad, cac_buoc, dz_y


def cap_nhat(tham_so, grad, eta):
    return {k: tham_so[k] - eta * grad[k] for k in tham_so}


def luu_hinh(fig, ten):
    THU_MUC_HINH.mkdir(exist_ok=True)
    duong_dan = THU_MUC_HINH / ten
    fig.savefig(duong_dan, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return duong_dan
