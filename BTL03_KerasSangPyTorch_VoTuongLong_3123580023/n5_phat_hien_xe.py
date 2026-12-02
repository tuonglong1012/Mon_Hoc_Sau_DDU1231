import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
from PIL import Image
from sklearn.model_selection import train_test_split

import du_lieu
from tien_ich import (ADAM_EPS_KERAS, THU_MUC, danh_gia, dat_seed, huan_luyen, khoi_tao_keras, luu_hinh, luu_ket_qua, nap,
                      tham_so_dong_lenh, thiet_bi, tom_tat, ve_lich_su)

TEST_SIZE = 0.30
BATCH_SIZE = 128
NGUONG = 0.99
BUOC = 8
CUA_SO = 64


class GetConv(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(3, 10, 3, padding="same")
        self.conv2 = nn.Conv2d(10, 10, 3, padding="same")
        self.pool = nn.MaxPool2d(8)
        self.drop1 = nn.Dropout(0.25)
        self.dense1 = nn.Conv2d(10, 128, 8)
        self.drop2 = nn.Dropout(0.5)
        self.dense2 = nn.Conv2d(128, 1, 1)

    def forward(self, x):
        x = x / 127.5 - 1.0
        x = self.drop1(self.pool(torch.relu(self.conv2(torch.relu(self.conv1(x))))))
        return torch.tanh(self.dense2(self.drop2(torch.relu(self.dense1(x)))))


class BoPhanLoai(nn.Module):
    def __init__(self, get_conv):
        super().__init__()
        self.get_conv = get_conv

    def forward(self, x):
        return self.get_conv(x).flatten(1)


def do_chinh_xac_nhi_phan_keras(dau_ra, y):
    return (torch.round(dau_ra) == y).float().sum().item()


def mse(dau_ra, y):
    return ((dau_ra - y) ** 2).mean()


def locate(heatmodel, duong_dan_anh):
    data = np.array(Image.open(duong_dan_anh).convert("RGB"))
    heatmodel.eval()
    with torch.no_grad():
        x = torch.as_tensor(data, dtype=torch.float32).permute(2, 0, 1).unsqueeze(0).to(thiet_bi())
        heatmap = heatmodel(x)[0, 0].cpu().numpy()
    sel_heatmap = heatmap > NGUONG
    yy, xx = np.nonzero(sel_heatmap)
    for i, j in zip(xx, yy):
        data[j * BUOC : j * BUOC + CUA_SO, i * BUOC] = (0, 255, 0)
        data[j * BUOC : j * BUOC + CUA_SO, min(i * BUOC + CUA_SO, data.shape[1] - 1)] = (0, 255, 0)
        data[j * BUOC, i * BUOC : i * BUOC + CUA_SO] = (0, 255, 0)
        data[min(j * BUOC + CUA_SO, data.shape[0] - 1), i * BUOC : i * BUOC + CUA_SO] = (0, 255, 0)
    return heatmap, sel_heatmap, data


if __name__ == "__main__":
    a = tham_so_dong_lenh("n5_phat_hien_xe", 5)
    dat_seed(a.seed)
    X, Y = du_lieu.xe(a.du_lieu, gia=a.nhanh)
    X_train, X_test, Y_train, Y_test = train_test_split(X, Y, test_size=TEST_SIZE, random_state=a.seed)
    X_train = X_train.astype("float32").transpose(0, 3, 1, 2).copy()
    X_test = X_test.astype("float32").transpose(0, 3, 1, 2).copy()
    Y_train, Y_test = Y_train.astype("float32")[:, None], Y_test.astype("float32")[:, None]
    print("X_train shape:", X_train.shape)
    print(X_train.shape[0], "train samples")
    print(X_test.shape[0], "test samples")
    get_conv = khoi_tao_keras(GetConv())
    model = BoPhanLoai(get_conv).to(thiet_bi())
    bang_tom_tat, so_tham_so = tom_tat(model, torch.zeros(1, 3, 64, 64, device=thiet_bi()))
    print(bang_tom_tat)
    toi_uu = torch.optim.Adam(model.parameters(), lr=1e-3, eps=ADAM_EPS_KERAS)
    gioi_han = 2 if a.nhanh else None
    lich_su = huan_luyen(model, nap(X_train, Y_train, BATCH_SIZE, True), nap(X_test, Y_test, BATCH_SIZE, False), mse, toi_uu,
                         1 if a.nhanh else a.epochs, do_chinh_xac=do_chinh_xac_nhi_phan_keras, so_batch_toi_da=gioi_han)
    nap_test = nap(X_test, Y_test, 512, False)
    score = danh_gia(model, nap_test, mse, do_chinh_xac_nhi_phan_keras, gioi_han)
    print("Test score:", score["loss"])
    print("Test accuracy:", score["acc"])
    dung_dau, tong = 0, 0
    model.eval()
    with torch.no_grad():
        for i, (x, y) in enumerate(nap_test):
            if gioi_han and i >= gioi_han:
                break
            ra = model(x.to(thiet_bi())).cpu()
            dung_dau += (torch.sign(ra) == y).sum().item()
            tong += len(y)
    print("Sign accuracy:", dung_dau / tong)
    torch.save(get_conv.state_dict(), a.ra / "localize.pt")
    heatmodel = GetConv().to(thiet_bi())
    heatmodel.load_state_dict(torch.load(a.ra / "localize.pt", map_location=thiet_bi()))
    hm, sel_hm, annotated = locate(heatmodel, THU_MUC / "hinh" / "test.jpg")
    print("heatmap shape:", hm.shape, "so vi tri > nguong:", int(sel_hm.sum()))
    fig = plt.figure(figsize=(10, 17))
    for k, (anh, ten) in enumerate(((hm, "Heatmap"), (sel_hm, "Car Area"), (annotated, "Detected Cars")), 1):
        ax = fig.add_subplot(3, 1, k)
        ax.set_title(ten)
        ax.imshow(anh)
    luu_hinh(fig, a.ra / "phat_hien.png")
    ve_lich_su(lich_su, a.ra / "lich_su.png", "Car detector (PyTorch)")
    luu_ket_qua(a.ra, {"lich_su": lich_su, "test_loss": score["loss"], "test_acc_keras": score["acc"], "test_acc_dau": dung_dau / tong,
                       "so_tham_so": so_tham_so, "tom_tat": bang_tom_tat, "heatmap_shape": list(hm.shape), "so_vi_tri": int(sel_hm.sum()),
                       "so_mau": {"train": len(X_train), "test": len(X_test), "co_xe": int((Y == 1).sum()), "khong_xe": int((Y == -1).sum())}})
