import os
import platform
import shutil

import matplotlib.pyplot as plt
import numpy as np
import torch
from PIL import Image

from tien_ich import THU_MUC, luu_hinh, luu_ket_qua, tham_so_dong_lenh

if __name__ == "__main__":
    a = tham_so_dong_lenh("n0_colab", 0)
    he_thong = {"uname": " ".join(platform.uname()), "python": platform.python_version(), "so_cpu": os.cpu_count(),
                "o_dia_trong_GB": round(shutil.disk_usage(str(a.ra)).free / 1024 ** 3, 1), "torch": torch.__version__,
                "cuda": torch.cuda.is_available(),
                "gpu": [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]}
    if hasattr(os, "sysconf") and "SC_PHYS_PAGES" in os.sysconf_names:
        he_thong["ram_GB"] = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3, 1)
    print(he_thong)
    img = np.array(Image.open(THU_MUC / "hinh" / "test.jpg").convert("RGB"))
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.imshow(img)
    ax.axis("off")
    luu_hinh(fig, a.ra / "doc_anh.png")
    mo_hinh = torch.nn.Linear(4, 2)
    torch.save(mo_hinh.state_dict(), a.ra / "checkpoint_mau.pt")
    nap_lai = torch.nn.Linear(4, 2)
    nap_lai.load_state_dict(torch.load(a.ra / "checkpoint_mau.pt"))
    he_thong["luu_nap_checkpoint_dung"] = bool(torch.equal(mo_hinh.weight, nap_lai.weight))
    print("checkpoint ok:", he_thong["luu_nap_checkpoint_dung"])
    luu_ket_qua(a.ra, he_thong)
