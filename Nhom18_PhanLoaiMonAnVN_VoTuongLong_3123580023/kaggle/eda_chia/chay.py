import os
import shutil
import subprocess
import sys

REPO = "https://github.com/tuonglong1012/Mon_Hoc_Sau_DDU1231"
NHANH = "DoAn_PhanLoaiMonAnVN"
THU_MUC = "Nhom18_PhanLoaiMonAnVN_VoTuongLong_3123580023"
NOI_CLONE = "/tmp/repo"
RA = "/kaggle/working/ra"
DU_LIEU = "/kaggle/input"

shutil.rmtree(NOI_CLONE, ignore_errors=True)
subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", NHANH, REPO, NOI_CLONE], check=True)
os.chdir(os.path.join(NOI_CLONE, THU_MUC))
subprocess.run([sys.executable, "tach_du_lieu.py", "--du_lieu", DU_LIEU, "--ra", f"{RA}/chia_du_lieu.csv",
                "--tien_trinh", str(os.cpu_count())], check=True)
subprocess.run([sys.executable, "eda.py", "--du_lieu", DU_LIEU, "--chia", f"{RA}/chia_du_lieu.csv",
                "--hinh", f"{RA}/hinh"], check=True)
