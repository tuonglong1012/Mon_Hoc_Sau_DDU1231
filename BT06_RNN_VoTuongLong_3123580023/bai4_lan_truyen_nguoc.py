import matplotlib.pyplot as plt
import numpy as np

from rnn_co_ban import lan_truyen_nguoc, lan_truyen_tien, luu_hinh, mat_mat

N_X = 6
N_A = 2
N_Y = 6
DO_DAI = 3
EPS = 1e-6
SEED = 0
N_A_KHAO_SAT = 16
DO_DAI_KHAO_SAT = 60
CAC_BAN_KINH_PHO = [0.5, 0.9, 1.0, 1.5]


def tham_so_ngau_nhien(rng, n_x=N_X, n_a=N_A, n_y=N_Y):
    return {
        "W_ax": rng.normal(0, 0.5, (n_a, n_x)),
        "W_aa": rng.normal(0, 0.5, (n_a, n_a)),
        "W_ya": rng.normal(0, 0.5, (n_y, n_a)),
        "b_a": rng.normal(0, 0.5, (n_a, 1)),
        "b_y": rng.normal(0, 0.5, (n_y, 1)),
    }


def bang_kich_thuoc():
    return [
        ["x⟨t⟩", f"(n_x, 1) = ({N_X}, 1)"],
        ["a⟨t⟩, z_a⟨t⟩, δ⟨t⟩", f"(n_a, 1) = ({N_A}, 1)"],
        ["ŷ, y, z_y, ∂L/∂z_y", f"(n_y, 1) = ({N_Y}, 1)"],
        ["W_ax, ∂L/∂W_ax", f"(n_a, n_x) = ({N_A}, {N_X})"],
        ["W_aa, ∂L/∂W_aa", f"(n_a, n_a) = ({N_A}, {N_A})"],
        ["W_ya, ∂L/∂W_ya", f"(n_y, n_a) = ({N_Y}, {N_A})"],
        ["b_a, ∂L/∂b_a", f"(n_a, 1) = ({N_A}, 1)"],
        ["b_y, ∂L/∂b_y", f"(n_y, 1) = ({N_Y}, 1)"],
        ["∂a⟨t⟩/∂a⟨t−1⟩ (Jacobian)", f"(n_a, n_a) = ({N_A}, {N_A})"],
        ["∂a⟨t⟩/∂W_aa (đầy đủ)", f"(n_a, n_a, n_a) = ({N_A}, {N_A}, {N_A})"],
    ]


def kiem_tra_gradient(seed=SEED):
    rng = np.random.default_rng(seed)
    tham_so = tham_so_ngau_nhien(rng)
    cac_x = [np.eye(N_X)[:, [rng.integers(N_X)]] for _ in range(DO_DAI)]
    y = np.eye(N_Y)[:, [rng.integers(N_Y)]]
    grad, _, _ = lan_truyen_nguoc(lan_truyen_tien(cac_x, tham_so), y, tham_so)
    ket_qua = []
    for ten, W in tham_so.items():
        so = np.zeros_like(W)
        for idx in np.ndindex(W.shape):
            goc = W[idx]
            W[idx] = goc + EPS
            l_cong = mat_mat(lan_truyen_tien(cac_x, tham_so)["y_hat"], y)
            W[idx] = goc - EPS
            l_tru = mat_mat(lan_truyen_tien(cac_x, tham_so)["y_hat"], y)
            W[idx] = goc
            so[idx] = (l_cong - l_tru) / (2 * EPS)
        sai_so = np.linalg.norm(grad[ten] - so) / max(np.linalg.norm(grad[ten]) + np.linalg.norm(so), 1e-12)
        ket_qua.append({"ten": ten, "shape": W.shape, "sai_so": float(sai_so)})
    return ket_qua


def chuan_gradient_theo_khoang_cach(ban_kinh, seed=SEED, do_dai=DO_DAI_KHAO_SAT, n_a=N_A_KHAO_SAT):
    rng = np.random.default_rng(seed)
    q, _ = np.linalg.qr(rng.normal(size=(n_a, n_a)))
    w_aa = ban_kinh * q
    w_ax = rng.normal(0, 0.05, (n_a, N_X))
    a = np.zeros((n_a, 1))
    cac_a = []
    for _ in range(do_dai):
        a = np.tanh(w_aa @ a + w_ax @ np.eye(N_X)[:, [rng.integers(N_X)]])
        cac_a.append(a)
    J = np.eye(n_a)
    chuan = []
    for k in range(do_dai):
        a_t = cac_a[do_dai - 1 - k]
        J = J @ (np.diag((1 - a_t ** 2).ravel()) @ w_aa)
        chuan.append(np.linalg.norm(J, 2))
    return np.array(chuan)


def ve_vanishing_exploding():
    fig, ax = plt.subplots(figsize=(8, 4.2))
    mau = ["#1565C0", "#2E7D32", "#F9A825", "#C62828"]
    for r, m in zip(CAC_BAN_KINH_PHO, mau):
        chuan = chuan_gradient_theo_khoang_cach(r)
        ax.semilogy(np.arange(1, len(chuan) + 1), chuan, color=m, lw=2, label=f"ρ(W_aa) = {r}")
    ax.set_xlabel("Khoảng cách k = T − t (số bước lan truyền ngược)")
    ax.set_ylabel("‖∂a⟨T⟩ / ∂a⟨T−k⟩‖₂ (thang log)")
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    return luu_hinh(fig, "bai4_vanishing_exploding.png")


if __name__ == "__main__":
    for d in kiem_tra_gradient():
        print(d["ten"], d["shape"], f"sai so tuong doi = {d['sai_so']:.2e}")
    for r in CAC_BAN_KINH_PHO:
        c = chuan_gradient_theo_khoang_cach(r)
        print(f"rho={r}: k=1 {c[0]:.3e}, k=10 {c[9]:.3e}, k=30 {c[29]:.3e}, k=60 {c[59]:.3e}")
    print("Da luu:", ve_vanishing_exploding().name)
