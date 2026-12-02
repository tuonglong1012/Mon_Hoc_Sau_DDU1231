import numpy as np

from dung_chung import one_hot, softmax
from p1_bai1_tf_idf import TU_VUNG

TU_VAO = "phở"
W_E = np.array([
    [0.2, 0.1, 0.5, 0.2],
    [0.6, 0.5, 0.3, 0.3],
    [0.4, 0.2, 0.8, 0.9],
    [0.1, 0.7, 0.5, 0.3],
    [0.8, 0.4, 0.9, 0.1],
    [0.5, 0.1, 0.1, 0.3],
    [0.1, 0.6, 0.1, 0.7],
    [0.3, 0.2, 0.4, 0.5],
])
W_D = np.array([
    [0.3, 0.3, 0.6, 0.1, 0.7, 0.7, 0.3, 0.8],
    [0.2, 0.5, 0.4, 0.2, 0.7, 0.1, 0.5, 0.2],
    [0.1, 0.5, 0.3, 0.9, 0.9, 0.2, 0.3, 0.1],
    [0.3, 0.5, 0.2, 0.5, 0.1, 0.2, 0.6, 0.1],
])


def tinh_toan():
    x = one_hot(TU_VAO, TU_VUNG)
    h = x @ W_E
    y = h @ W_D
    return {"x": x, "h": h, "y": y, "p": softmax(y), "tu_lon_nhat": TU_VUNG[int(np.argmax(y))]}


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    kq = tinh_toan()
    for k in ("x", "h", "y", "p"):
        print(k, "=", kq[k])
    print("tu co diem cao nhat:", kq["tu_lon_nhat"].encode("ascii", "replace").decode())
