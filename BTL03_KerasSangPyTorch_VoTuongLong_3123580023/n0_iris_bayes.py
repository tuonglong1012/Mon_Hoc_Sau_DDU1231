import numpy as np
import torch
from sklearn import datasets
from sklearn.naive_bayes import GaussianNB

from tien_ich import luu_ket_qua, tham_so_dong_lenh

TY_LE_TRAIN = 60


def chia(seed):
    iris = datasets.load_iris()
    rng = np.random.default_rng(seed)
    train_indx = rng.choice(range(0, 150), int(iris.target.shape[0] / 100 * TY_LE_TRAIN), replace=False)
    test_indx = np.array([i for i in np.arange(0, 150, 1) if i not in train_indx])
    return iris.data[train_indx], iris.target[train_indx], iris.data[test_indx], iris.target[test_indx]


def uoc_luong(x, y):
    x, y = torch.as_tensor(x, dtype=torch.float64), torch.as_tensor(y)
    return [(x[y == k].mean(0), torch.cov(x[y == k].T), (y == k).double().mean()) for k in range(3)]


def du_doan_gauss_day_du(tham_so, x):
    x = torch.as_tensor(x, dtype=torch.float64)
    diem = torch.stack([torch.distributions.MultivariateNormal(mu, sigma).log_prob(x) + torch.log(p) for mu, sigma, p in tham_so], 1)
    return diem.argmax(1).numpy()


def du_doan_gauss_ngay_tho(x_train, y_train, x):
    xt, yt, x = torch.as_tensor(x_train), torch.as_tensor(y_train), torch.as_tensor(x)
    diem = []
    for k in range(3):
        mu, var = xt[yt == k].mean(0), xt[yt == k].var(0, unbiased=False) + 1e-9 * xt.var(0, unbiased=False).max()
        diem.append(torch.distributions.Normal(mu, var.sqrt()).log_prob(x).sum(1) + torch.log((yt == k).double().mean()))
    return torch.stack(diem, 1).argmax(1).numpy()


if __name__ == "__main__":
    a = tham_so_dong_lenh("n0_iris_bayes", 0)
    x_train, y_train, x_test, y_test = chia(a.seed)
    print(x_train.shape, y_train.shape, x_test.shape, y_test.shape)
    tham_so = uoc_luong(x_train, y_train)
    for k, (mu, sigma, _) in enumerate(tham_so):
        print(f"mu_{k} =", mu.numpy().round(4))
        print(f"sigma_{k} =\n", sigma.numpy().round(4))
    y_sklearn = GaussianNB().fit(x_train, y_train).predict(x_test)
    y_ngay_tho = du_doan_gauss_ngay_tho(x_train, y_train, x_test)
    y_day_du = du_doan_gauss_day_du(tham_so, x_test)
    kq = {
        "so_train": len(y_train), "so_test": len(y_test),
        "acc_sklearn_gnb": float((y_test == y_sklearn).mean()),
        "acc_torch_gnb": float((y_test == y_ngay_tho).mean()),
        "acc_torch_gauss_day_du": float((y_test == y_day_du).mean()),
        "trung_sklearn": int((y_sklearn == y_ngay_tho).sum()),
        "mu": [t[0].numpy().round(4).tolist() for t in tham_so],
    }
    print("Testing classification accuracy: %.4f (sklearn), %.4f (torch GaussianNB), %.4f (torch full covariance)" % (kq["acc_sklearn_gnb"], kq["acc_torch_gnb"], kq["acc_torch_gauss_day_du"]))
    luu_ket_qua(a.ra, kq)
