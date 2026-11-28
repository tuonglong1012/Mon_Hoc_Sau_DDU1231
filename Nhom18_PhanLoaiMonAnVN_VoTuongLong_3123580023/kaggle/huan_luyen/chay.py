import os
import shutil
import subprocess
import sys

REPO = "https://github.com/tuonglong1012/Mon_Hoc_Sau_DDU1231"
NHANH = "DoAn_PhanLoaiMonAnVN"
THU_MUC = "Nhom18_PhanLoaiMonAnVN_VoTuongLong_3123580023"
NOI_CLONE = "/tmp/repo"
RA = "/kaggle/working/ket_qua"
DU_LIEU = "/kaggle/input"
THI_NGHIEM = ["E4", "E5", "E6", "E0", "E2", "E3", "E1"]
SEED = []
BO_QUA = ["E1_seed42"]

shutil.rmtree(NOI_CLONE, ignore_errors=True)
subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", NHANH, REPO, NOI_CLONE], check=True)
os.chdir(os.path.join(NOI_CLONE, THU_MUC))
subprocess.run(["git", "log", "-1", "--format=commit %H"], check=True)
subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv"])
lenh = [sys.executable, "chay_thi_nghiem.py", "--du_lieu", DU_LIEU, "--ra", RA, "--thi_nghiem", *THI_NGHIEM,
        "--tien_trinh", str(os.cpu_count())]
if SEED:
    lenh += ["--seed", *SEED]
if BO_QUA:
    lenh += ["--bo_qua", *BO_QUA]
subprocess.run(lenh, check=True)
