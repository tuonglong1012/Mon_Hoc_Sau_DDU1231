import numpy as np

import bai7_goodbye as b7
from rnn_co_ban import lan_truyen_tien, softmax

CAC_DO_DAI = [3, 10, 50, 100]


def xay_mlp(tham_so, T):
    w_ax, w_aa, w_ya, b_a, b_y = (tham_so[k] for k in ("W_ax", "W_aa", "W_ya", "b_a", "b_y"))
    n_a, n_x = w_ax.shape
    n = n_a + T * n_x
    cac_tang = []
    for t in range(T):
        W = np.zeros((n, n))
        W[:n_a, :n_a] = w_aa
        W[:n_a, n_a + t * n_x : n_a + (t + 1) * n_x] = w_ax
        W[n_a:, n_a:] = np.eye(T * n_x)
        b = np.zeros((n, 1))
        b[:n_a] = b_a
        cac_tang.append((W, b))
    W_ra = np.zeros((w_ya.shape[0], n))
    W_ra[:, :n_a] = w_ya
    return cac_tang, (W_ra, b_y), n_a


def mlp_lan_truyen_tien(cac_tang, tang_ra, n_a, cac_x):
    h = np.vstack([np.zeros((n_a, 1))] + cac_x)
    for W, b in cac_tang:
        z = W @ h + b
        h = np.vstack([np.tanh(z[:n_a]), z[n_a:]])
    W_ra, b_ra = tang_ra
    return softmax(W_ra @ h + b_ra)


def so_sanh_goodbye():
    cac_x, _ = b7.du_lieu()
    tham_so = b7.tham_so_ban_dau()
    y_rnn = lan_truyen_tien(cac_x, tham_so)["y_hat"]
    cac_tang, tang_ra, n_a = xay_mlp(tham_so, len(cac_x))
    y_mlp = mlp_lan_truyen_tien(cac_tang, tang_ra, n_a, cac_x)
    return y_rnn, y_mlp, float(np.abs(y_rnn - y_mlp).max())


def dem_tham_so(T, n_x=6, n_a=2, n_y=6):
    rnn = n_a * n_x + n_a * n_a + n_y * n_a + n_a + n_y
    n = n_a + T * n_x
    mlp_day_du = T * (n * n + n) + n_y * n + n_y
    mlp_khac_0 = T * (n_a * n_a + n_a * n_x + n_a) + n_y * n_a + n_y
    return {"T": T, "rnn": rnn, "mlp_khac_0": mlp_khac_0, "mlp_day_du": mlp_day_du}


if __name__ == "__main__":
    y_rnn, y_mlp, sai_lech = so_sanh_goodbye()
    print("y_hat RNN =", np.round(y_rnn.ravel(), 6))
    print("y_hat MLP =", np.round(y_mlp.ravel(), 6))
    print("sai lech max =", sai_lech)
    for T in CAC_DO_DAI:
        print(dem_tham_so(T))
