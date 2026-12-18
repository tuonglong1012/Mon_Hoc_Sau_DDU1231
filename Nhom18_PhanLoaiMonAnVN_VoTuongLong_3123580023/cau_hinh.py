from pathlib import Path

THU_MUC_GOC = Path(__file__).resolve().parent
FILE_CHIA = THU_MUC_GOC / "du_lieu_chia" / "chia_du_lieu.csv"
THU_MUC_KET_QUA = THU_MUC_GOC / "ket_qua"
THU_MUC_HINH = THU_MUC_GOC / "hinh"

DATASET_KAGGLE = "quandang/vietnamese-foods"
SO_LOP = 30

KICH_THUOC_LUU = 256
KICH_THUOC_ANH = 224
TRUNG_BINH = (0.485, 0.456, 0.406)
DO_LECH = (0.229, 0.224, 0.225)

TY_LE_VAL = 0.15
TY_LE_TAP_CON = 0.20
NGUONG_TRUNG = 3
SEED_CHIA = 42

BATCH = 64
SO_EPOCH = 15
KIEN_NHAN = 4
TOC_DO_HOC = 1e-3
WEIGHT_DECAY = 0.05
LABEL_SMOOTHING = 0.1
SO_LUONG_WORKER = 4

SEED_CHINH = [42, 43, 44]
SEED_PHU = [42]

THI_NGHIEM = {
    "E0": dict(mo_hinh="cnn_nho", pretrained=False, augmentation=True, dong_bang=False, tap_con=False,
               ten="Baseline: CNN nho tu thiet ke", rq="RQ1"),
    "E1": dict(mo_hinh="resnet18", pretrained=True, augmentation=True, dong_bang=False, tap_con=False,
               ten="Full: ResNet-18 pretrained + fine-tune toan bo + augmentation", rq="RQ1, RQ2"),
    "E2": dict(mo_hinh="resnet18", pretrained=False, augmentation=True, dong_bang=False, tap_con=False,
               ten="-pretrained (scratch)", rq="RQ1"),
    "E3": dict(mo_hinh="resnet18", pretrained=True, augmentation=False, dong_bang=False, tap_con=False,
               ten="-augmentation", rq="RQ2"),
    "E4": dict(mo_hinh="resnet18", pretrained=True, augmentation=True, dong_bang=True, tap_con=False,
               ten="Dong bang backbone, chi train head", rq="RQ2"),
    "E5": dict(mo_hinh="resnet18", pretrained=True, augmentation=True, dong_bang=False, tap_con=True,
               ten="E1 voi 20% du lieu train", rq="RQ1"),
    "E6": dict(mo_hinh="resnet18", pretrained=False, augmentation=True, dong_bang=False, tap_con=True,
               ten="E2 voi 20% du lieu train", rq="RQ1"),
}

KE_HOACH_SEED = {"E0": SEED_PHU, "E1": SEED_CHINH, "E2": SEED_CHINH, "E3": SEED_CHINH,
                 "E4": SEED_PHU, "E5": SEED_PHU, "E6": SEED_PHU}

TEN_HIEN_THI = {
    "Banh beo": "Bánh bèo", "Banh bot loc": "Bánh bột lọc", "Banh can": "Bánh căn", "Banh canh": "Bánh canh",
    "Banh chung": "Bánh chưng", "Banh cuon": "Bánh cuốn", "Banh duc": "Bánh đúc", "Banh gio": "Bánh giò",
    "Banh khot": "Bánh khọt", "Banh mi": "Bánh mì", "Banh pia": "Bánh pía", "Banh tet": "Bánh tét",
    "Banh trang nuong": "Bánh tráng nướng", "Banh xeo": "Bánh xèo", "Bun bo Hue": "Bún bò Huế",
    "Bun dau mam tom": "Bún đậu mắm tôm", "Bun mam": "Bún mắm", "Bun rieu": "Bún riêu",
    "Bun thit nuong": "Bún thịt nướng", "Ca kho to": "Cá kho tộ", "Canh chua": "Canh chua", "Cao lau": "Cao lầu",
    "Chao long": "Cháo lòng", "Com tam": "Cơm tấm", "Goi cuon": "Gỏi cuốn", "Hu tieu": "Hủ tiếu",
    "Mi quang": "Mì Quảng", "Nem chua": "Nem chua", "Pho": "Phở", "Xoi xeo": "Xôi xéo",
}
