import matplotlib.pyplot as plt
import numpy as np

from dung_chung import luu_hinh

TU_VUNG = ["hay", "mình", "đi", "ăn", "bún_cá", "phở", "nha", "sáng"]
KHO = {
    "D1": ["hay", "mình", "đi", "ăn", "bún_cá"],
    "D2": ["mình", "đi", "ăn", "phở", "nha"],
    "D3": ["mình", "ăn", "sáng", "nha"],
}
CAU_GOC = {"D1": "Hay mình đi ăn bún cá", "D2": "Mình đi ăn phở nha", "D3": "Mình ăn sáng nha"}


def tan_so():
    return np.array([[cau.count(t) for t in TU_VUNG] for cau in KHO.values()], dtype=float)


def tinh_tf():
    f = tan_so()
    return f / f.max(axis=1, keepdims=True)


def so_tai_lieu_chua():
    return (tan_so() > 0).sum(axis=0)


def tinh_idf(log=np.log10):
    return log(len(KHO) / so_tai_lieu_chua())


def tinh_tf_idf(log=np.log10):
    return tinh_tf() * tinh_idf(log)


def cosine(M):
    chuan = np.linalg.norm(M, axis=1, keepdims=True)
    return (M @ M.T) / (chuan @ chuan.T)


def ve_tf_idf():
    M = tinh_tf_idf()
    fig, ax = plt.subplots(figsize=(8.5, 2.8))
    anh = ax.imshow(M, cmap="Blues", vmin=0, vmax=M.max() * 1.15)
    ax.set_xticks(range(len(TU_VUNG)), TU_VUNG)
    ax.set_yticks(range(len(KHO)), list(KHO))
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f"{M[i, j]:.4f}", ha="center", va="center", fontsize=9, color="white" if M[i, j] > 0.35 else "black")
    fig.colorbar(anh, ax=ax, fraction=0.025)
    ax.set_title("Ma trận TF-IDF (log cơ số 10)", fontsize=10)
    return luu_hinh(fig, "p1_bai1_tf_idf.png")


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    print("f =\n", tan_so())
    print("TF =\n", tinh_tf())
    print("df =", so_tai_lieu_chua())
    print("IDF log10 =", tinh_idf())
    print("TF-IDF =\n", tinh_tf_idf())
    print("TF-IDF ln =\n", tinh_tf_idf(np.log))
    print("cosine =\n", cosine(tinh_tf_idf()))
    print("Da luu:", ve_tf_idf().name)
