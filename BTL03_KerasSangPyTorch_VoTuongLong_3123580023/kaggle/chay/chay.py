import glob
import os
import shutil
import subprocess
import sys
import time
import zipfile

REPO = "https://github.com/tuonglong1012/Mon_Hoc_Sau_DDU1231"
NHANH = "BTL03_KerasSangPyTorch"
THU_MUC = "BTL03_KerasSangPyTorch_VoTuongLong_3123580023"
NOI_CLONE = "/tmp/repo"
RA = "/kaggle/working/ket_qua"
DU_LIEU = "/kaggle/working/du_lieu"
GIOI_TINH = {
    "64_64_11938_4098_train_x_onehot.npy": ("0BxINLo5jshCRVzl5d3NqUm1Yblk", "0-3q13ez3aj4jftoN301VR8g"),
    "64_64_11938_4098_train_y_onehot.npy": ("0BxINLo5jshCRd0dobWhMNmFENkk", "0-HlDegFlSljCgRpYJpfPLYg"),
    "64_64_5968_4098_val_x_onehot.npy": ("0BxINLo5jshCRUFhQNks2aVlnS0k", "0-o3B3M4mYqi6eAPe2GN_V5g"),
    "64_64_5968_4098_val_y_onehot.npy": ("0BxINLo5jshCRdk9DbVhvQ3ZMaUU", "0-hS5FywfvtxgxOwjld6QryA"),
}
CAC_BAI = ["n0_bat_dau", "n0_colab", "n0_iris_bayes", "n1_xap_xi_ham_mlp", "n1_mnist_mlp", "n2_mnist_cnn", "n2_gioi_tinh_cnn",
           "n4_gioi_tinh_tien_ich", "n5_phat_hien_xe", "n5_segnet", "n2_cam_xuc_cnn", "n4_cam_xuc_tang_cuong", "n3_mnist_cnn_lstm"]


def chuan_bi_du_lieu():
    os.makedirs(DU_LIEU, exist_ok=True)
    for ten in ("car_data.zip", "depth_hand.zip"):
        for tep in glob.glob(f"/kaggle/input/**/{ten}", recursive=True)[:1]:
            print("unzip", tep, flush=True)
            with zipfile.ZipFile(tep) as z:
                z.extractall("/kaggle/working/giai_nen")
    for con in ("obj_detection", "segnet"):
        if os.path.exists(os.path.join(DU_LIEU, con)):
            continue
        ung_vien = sorted(glob.glob(f"/kaggle/working/giai_nen/**/{con}", recursive=True) + glob.glob(f"/kaggle/input/**/{con}", recursive=True), key=len)
        if ung_vien:
            os.symlink(ung_vien[0], os.path.join(DU_LIEU, con))
            print(con, "->", ung_vien[0], flush=True)
    fer = glob.glob("/kaggle/input/**/fer2013.csv", recursive=True)
    if fer:
        os.makedirs(os.path.join(DU_LIEU, "fer_goc"), exist_ok=True)
        shutil.copy(fer[0], os.path.join(DU_LIEU, "fer_goc", "fer2013.csv"))
    import requests
    os.makedirs(os.path.join(DU_LIEU, "wiki"), exist_ok=True)
    for ten, (ma, khoa) in GIOI_TINH.items():
        dich = os.path.join(DU_LIEU, "wiki", ten)
        if not os.path.exists(dich):
            r = requests.get("https://drive.usercontent.google.com/download", params={"id": ma, "export": "download", "confirm": "t", "resourcekey": khoa}, stream=True, timeout=600)
            with open(dich, "wb") as f:
                for khoi in r.iter_content(1 << 20):
                    f.write(khoi)
        print(ten, os.path.getsize(dich) if os.path.exists(dich) else "MISSING", flush=True)


shutil.rmtree(NOI_CLONE, ignore_errors=True)
subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", NHANH, REPO, NOI_CLONE], check=True)
os.chdir(os.path.join(NOI_CLONE, THU_MUC))
subprocess.run(["git", "log", "-1", "--format=commit %H"], check=True)
subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv"])
chuan_bi_du_lieu()
os.makedirs(os.path.join(RA, "nhat_ky"), exist_ok=True)
tom_tat = []
for bai in sys.argv[1:] or CAC_BAI:
    t0 = time.time()
    with open(os.path.join(RA, "nhat_ky", bai + ".log"), "w") as f:
        ma = subprocess.run([sys.executable, "-u", bai + ".py", "--du_lieu", DU_LIEU, "--ra", RA], stdout=f, stderr=subprocess.STDOUT).returncode
    tom_tat.append(f"{bai}\t{ma}\t{(time.time() - t0) / 60:.2f} min")
    print(tom_tat[-1], flush=True)
with open(os.path.join(RA, "nhat_ky", "tom_tat.tsv"), "w") as f:
    f.write("\n".join(tom_tat) + "\n")
for pt in glob.glob(os.path.join(RA, "**", "*.pt"), recursive=True):
    os.makedirs("/kaggle/working/checkpoints", exist_ok=True)
    shutil.move(pt, os.path.join("/kaggle/working/checkpoints", os.path.relpath(pt, RA).replace("/", "__")))
shutil.rmtree("/kaggle/working/giai_nen", ignore_errors=True)
shutil.rmtree(DU_LIEU, ignore_errors=True)
