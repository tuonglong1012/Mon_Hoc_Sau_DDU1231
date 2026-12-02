import torch

from tien_ich import luu_ket_qua, tham_so_dong_lenh

if __name__ == "__main__":
    a = tham_so_dong_lenh("n0_bat_dau", 0)
    thiet_bi = [{"ten": torch.cuda.get_device_name(i), "bo_nho_GB": round(torch.cuda.get_device_properties(i).total_memory / 1024 ** 3, 1)} for i in range(torch.cuda.device_count())]
    kq = {"torch": torch.__version__, "cuda": torch.cuda.is_available(), "cuda_version": torch.version.cuda, "cudnn": torch.backends.cudnn.version(), "thiet_bi": thiet_bi}
    print(kq)
    luu_ket_qua(a.ra, kq)
