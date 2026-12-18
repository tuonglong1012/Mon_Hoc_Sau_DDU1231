import argparse
import tempfile
from pathlib import Path

import gradio as gr
import matplotlib

matplotlib.use("Agg")
import matplotlib.cm as bang_mau
import numpy as np
import torch

from cau_hinh import TEN_HIEN_THI
from grad_cam import grad_cam
from suy_luan import THU_MUC_CHECKPOINT, anh_dau_vao, doc_ten_lop, nap_mo_hinh

MO_HINH = {}


def lay_mo_hinh(ma, seed):
    if (ma, seed) not in MO_HINH:
        MO_HINH[(ma, seed)] = nap_mo_hinh(ma, seed)
    return MO_HINH[(ma, seed)]


def cac_checkpoint():
    return sorted(f.stem for f in THU_MUC_CHECKPOINT.glob("E*_seed*.pt"))


def nhan_dang(anh_pil, hien_grad_cam, ten_checkpoint):
    if anh_pil is None:
        return {}, None
    duong_dan = Path(tempfile.gettempdir()) / "anh_tai_len.png"
    anh_pil.convert("RGB").save(duong_dan)
    lop = doc_ten_lop()
    anh, x = anh_dau_vao(duong_dan)
    ma, seed = ten_checkpoint.split("_seed")
    mo_hinh = lay_mo_hinh(ma, int(seed))
    ban_do, lop_du_doan, _ = grad_cam(mo_hinh, x.clone().requires_grad_(True))
    with torch.no_grad():
        xac_suat = torch.softmax(mo_hinh(x), 1)[0]
    gia_tri, chi_so = xac_suat.topk(5)
    ket_qua = {TEN_HIEN_THI[lop[i]]: float(g) for g, i in zip(gia_tri, chi_so)}
    ban_do_mau = bang_mau.jet(ban_do)[..., :3] * 255
    anh_cam = (0.55 * anh + 0.45 * ban_do_mau).astype(np.uint8) if hien_grad_cam else anh
    return ket_qua, anh_cam


def tao_giao_dien():
    with gr.Blocks(title="Nhận diện món ăn Việt Nam") as giao_dien:
        gr.Markdown("## Nhận diện món ăn Việt Nam từ ảnh\nTải ảnh một món ăn, mô hình trả về 5 món có xác suất cao nhất "
                    "(30 món, ResNet-18 fine-tune từ ImageNet). Chỉ nhận diện được 30 món trong tập 30VNFoods.")
        with gr.Row():
            with gr.Column():
                anh_vao = gr.Image(type="pil", label="Ảnh món ăn")
                hien_cam = gr.Checkbox(value=True, label="Hiện vùng mô hình chú ý (Grad-CAM)")
                with gr.Accordion("Tùy chọn mô hình", open=False):
                    danh_sach = cac_checkpoint()
                    ten_cp = gr.Dropdown(danh_sach, value="E1_seed42" if "E1_seed42" in danh_sach else danh_sach[0],
                                         label="Checkpoint (E1 = mô hình đầy đủ)")
                nut = gr.Button("Nhận diện", variant="primary")
            with gr.Column():
                nhan = gr.Label(num_top_classes=5, label="Kết quả")
                anh_ra = gr.Image(label="Vùng chú ý")
        nut.click(nhan_dang, [anh_vao, hien_cam, ten_cp], [nhan, anh_ra])
    return giao_dien


if __name__ == "__main__":
    ts = argparse.ArgumentParser()
    ts.add_argument("--chia_se", action="store_true")
    tham_so = ts.parse_args()
    tao_giao_dien().launch(server_name="127.0.0.1", share=tham_so.chia_se)
