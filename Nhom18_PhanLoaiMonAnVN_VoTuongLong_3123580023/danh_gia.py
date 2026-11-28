import numpy as np
import torch


def ma_tran_nham_lan(y, du_doan, so_lop):
    return np.bincount(np.asarray(y) * so_lop + np.asarray(du_doan), minlength=so_lop * so_lop).reshape(so_lop, so_lop)


def tinh_chi_so(y, logits):
    y = np.asarray(y)
    so_lop = logits.shape[1]
    du_doan = logits.argmax(1)
    top5 = np.argsort(logits, 1)[:, -5:]
    cm = ma_tran_nham_lan(y, du_doan, so_lop)
    dung = np.diag(cm).astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        precision = np.nan_to_num(dung / cm.sum(0))
        recall = np.nan_to_num(dung / cm.sum(1))
        f1 = np.nan_to_num(2 * precision * recall / (precision + recall))
    return dict(
        accuracy=float((du_doan == y).mean()),
        macro_f1=float(f1.mean()),
        balanced_accuracy=float(recall.mean()),
        top5_accuracy=float((top5 == y[:, None]).any(1).mean()),
        f1_theo_lop=f1.round(4).tolist(),
        recall_theo_lop=recall.round(4).tolist(),
    )


@torch.no_grad()
def du_doan(mo_hinh, loader, thiet_bi):
    mo_hinh.eval()
    tat_ca_y, tat_ca_logits = [], []
    for x, y in loader:
        x = x.to(thiet_bi, non_blocking=True).contiguous(memory_format=torch.channels_last)
        with torch.autocast(thiet_bi.type, enabled=thiet_bi.type == "cuda"):
            logits = mo_hinh(x)
        tat_ca_y.append(y.numpy())
        tat_ca_logits.append(logits.float().cpu().numpy())
    return np.concatenate(tat_ca_y), np.concatenate(tat_ca_logits)
