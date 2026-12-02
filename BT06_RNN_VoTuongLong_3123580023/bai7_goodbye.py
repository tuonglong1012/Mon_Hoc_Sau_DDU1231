import matplotlib.pyplot as plt
import numpy as np
import torch

from rnn_co_ban import cap_nhat, lan_truyen_nguoc, lan_truyen_tien, luu_hinh, mat_mat, one_hot

KHO_NGU_LIEU = "Goodbye"
CHUOI_VAO = "Goo"
KY_TU_DICH = "d"
ETA = 0.1
B_A = 0.65
B_Y = 0.65
W_AX = np.array([[0.48, 0.75, 0.43, 0.62, 0.61, 0.88], [0.17, 0.91, 0.08, 0.33, 0.50, 0.33]])
W_AA = np.array([[0.35, 0.26], [0.62, 0.81]])
W_YA = np.array([[0.74, 0.66], [0.58, 0.77], [0.22, 0.38], [0.67, 0.45], [0.85, 0.83], [0.34, 0.43]])


def tu_vung():
    return list(dict.fromkeys(KHO_NGU_LIEU))


def tham_so_ban_dau():
    return {
        "W_ax": W_AX.copy(),
        "W_aa": W_AA.copy(),
        "W_ya": W_YA.copy(),
        "b_a": np.full((2, 1), B_A),
        "b_y": np.full((6, 1), B_Y),
    }


def du_lieu():
    tv = tu_vung()
    return [one_hot(c, tv) for c in CHUOI_VAO], one_hot(KY_TU_DICH, tv)


def tinh_toan():
    cac_x, y = du_lieu()
    tham_so = tham_so_ban_dau()
    bo_nho = lan_truyen_tien(cac_x, tham_so)
    grad, cac_buoc, dz_y = lan_truyen_nguoc(bo_nho, y, tham_so)
    tham_so_moi = cap_nhat(tham_so, grad, ETA)
    bo_nho_moi = lan_truyen_tien(cac_x, tham_so_moi)
    tv = tu_vung()
    return {
        "tu_vung": tv,
        "cac_x": cac_x,
        "y": y,
        "tham_so": tham_so,
        "bo_nho": bo_nho,
        "L": mat_mat(bo_nho["y_hat"], y),
        "du_doan": tv[int(np.argmax(bo_nho["y_hat"]))],
        "grad": grad,
        "cac_buoc": cac_buoc,
        "dz_y": dz_y,
        "tham_so_moi": tham_so_moi,
        "bo_nho_moi": bo_nho_moi,
        "L_moi": mat_mat(bo_nho_moi["y_hat"], y),
        "du_doan_moi": tv[int(np.argmax(bo_nho_moi["y_hat"]))],
    }


def kiem_tra_pytorch():
    cac_x, y = du_lieu()
    p = {k: torch.tensor(v, dtype=torch.float64, requires_grad=True) for k, v in tham_so_ban_dau().items()}
    a = torch.zeros((2, 1), dtype=torch.float64)
    for x in cac_x:
        a = torch.tanh(p["W_aa"] @ a + p["W_ax"] @ torch.tensor(x) + p["b_a"])
    log_y_hat = torch.log_softmax(p["W_ya"] @ a + p["b_y"], dim=0)
    L = -(torch.tensor(y) * log_y_hat).sum()
    L.backward()
    kq = tinh_toan()
    sai_lech = max(float(np.abs(p[k].grad.numpy() - kq["grad"][k]).max()) for k in p)
    return L.item(), sai_lech


def ve_xac_suat(kq):
    tv = kq["tu_vung"]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    vi_tri = np.arange(len(tv))
    truoc, sau = kq["bo_nho"]["y_hat"].ravel(), kq["bo_nho_moi"]["y_hat"].ravel()
    ax.bar(vi_tri - 0.2, truoc, 0.4, label=f"Trước cập nhật (L = {kq['L']:.4f})", color="#90A4AE")
    ax.bar(vi_tri + 0.2, sau, 0.4, label=f"Sau 1 bước GD (L = {kq['L_moi']:.4f})", color="#1565C0")
    for i in range(len(tv)):
        ax.text(i - 0.2, truoc[i] + 0.004, f"{truoc[i]:.3f}", ha="center", fontsize=7)
        ax.text(i + 0.2, sau[i] + 0.004, f"{sau[i]:.3f}", ha="center", fontsize=7)
    ax.set_xticks(vi_tri, [f"“{c}”" + (" (đích)" if c == KY_TU_DICH else "") for c in tv])
    ax.set_ylabel("Xác suất ŷ")
    ax.set_ylim(0, max(truoc.max(), sau.max()) * 1.18)
    ax.legend(fontsize=8, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    return luu_hinh(fig, "bai7_xac_suat.png")


if __name__ == "__main__":
    np.set_printoptions(precision=6, suppress=True)
    kq = tinh_toan()
    print("Tu vung:", kq["tu_vung"])
    for t in range(1, 4):
        print(f"t={t} z_a={kq['bo_nho']['z_a'][t - 1].ravel()} a={kq['bo_nho']['a'][t].ravel()}")
    print("z_y =", kq["bo_nho"]["z_y"].ravel())
    print("y_hat =", kq["bo_nho"]["y_hat"].ravel(), "du doan:", kq["du_doan"], "L =", round(kq["L"], 6))
    for k, v in kq["grad"].items():
        print("dL/d" + k, "=\n", v)
    for k, v in kq["tham_so_moi"].items():
        print(k, "moi =\n", v)
    print("y_hat moi =", kq["bo_nho_moi"]["y_hat"].ravel(), "L moi =", round(kq["L_moi"], 6))
    L_torch, sai_lech = kiem_tra_pytorch()
    print("PyTorch L =", round(L_torch, 6), "sai lech gradient max =", sai_lech)
    print("Da luu:", ve_xac_suat(kq).name)
