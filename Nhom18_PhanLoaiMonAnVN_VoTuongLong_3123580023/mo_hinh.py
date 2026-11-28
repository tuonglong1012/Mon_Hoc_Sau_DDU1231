import torch.nn as nn
from torchvision.models import ResNet18_Weights, resnet18


def khoi_conv(vao, ra):
    return nn.Sequential(
        nn.Conv2d(vao, ra, 3, padding=1, bias=False), nn.BatchNorm2d(ra), nn.ReLU(inplace=True),
        nn.Conv2d(ra, ra, 3, padding=1, bias=False), nn.BatchNorm2d(ra), nn.ReLU(inplace=True),
        nn.MaxPool2d(2),
    )


class CnnNho(nn.Module):
    def __init__(self, so_lop):
        super().__init__()
        self.dac_trung = nn.Sequential(
            khoi_conv(3, 32), khoi_conv(32, 64), khoi_conv(64, 128), khoi_conv(128, 256),
            nn.AdaptiveAvgPool2d(1), nn.Flatten(),
        )
        self.phan_loai = nn.Sequential(nn.Dropout(0.3), nn.Linear(256, so_lop))

    def forward(self, x):
        return self.phan_loai(self.dac_trung(x))


def tao_mo_hinh(ten, so_lop, pretrained=False, dong_bang=False):
    if ten == "cnn_nho":
        return CnnNho(so_lop)
    mo_hinh = resnet18(weights=ResNet18_Weights.IMAGENET1K_V1 if pretrained else None)
    mo_hinh.fc = nn.Linear(mo_hinh.fc.in_features, so_lop)
    if dong_bang:
        for ten_tham_so, tham_so in mo_hinh.named_parameters():
            tham_so.requires_grad = ten_tham_so.startswith("fc.")
    return mo_hinh


def che_do_huan_luyen(mo_hinh, dong_bang):
    mo_hinh.train()
    if dong_bang:
        for ten, khoi in mo_hinh.named_children():
            if ten != "fc":
                khoi.eval()


def dem_tham_so(mo_hinh):
    tong = sum(p.numel() for p in mo_hinh.parameters())
    huan_luyen = sum(p.numel() for p in mo_hinh.parameters() if p.requires_grad)
    return tong, huan_luyen
