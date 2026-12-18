import json

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Cm, Pt

from cau_hinh import THU_MUC_HINH, THU_MUC_KET_QUA
from phan_tich import bang_tong_hop, doc_ket_qua, tra_loi_rq

THU_MUC_RA = __import__("pathlib").Path(__file__).resolve().parent.parent.parent
FILE_SLIDE = THU_MUC_RA / "Nhom18_PhanLoaiMonAnVN_VoTuongLong_3123580023_Slide.pptx"
FILE_POSTER = THU_MUC_RA / "Nhom18_PhanLoaiMonAnVN_VoTuongLong_3123580023_Poster.pptx"
XANH = RGBColor(0x1F, 0x3A, 0x5F)
DEN = RGBColor(0x22, 0x22, 0x22)
XAM = RGBColor(0x55, 0x55, 0x55)
TRANG = RGBColor(0xFF, 0xFF, 0xFF)
NEN_NHAT = RGBColor(0xEE, 0xF2, 0xF7)
CAM = RGBColor(0xC8, 0x5A, 0x10)
FONT = "Arial"


def s(x, n=3):
    return f"{x:.{n}f}".replace(".", ",")


def them_chu(trang, x, y, r, c, dong, co=20, mau=DEN, dam=False, can=PP_ALIGN.LEFT, neo=MSO_ANCHOR.TOP, gach=False):
    hop = trang.shapes.add_textbox(Cm(x), Cm(y), Cm(r), Cm(c))
    khung = hop.text_frame
    khung.word_wrap = True
    khung.vertical_anchor = neo
    khung.margin_left = khung.margin_right = Cm(0.1)
    khung.margin_top = khung.margin_bottom = Cm(0.05)
    if isinstance(dong, str):
        dong = [dong]
    for i, d in enumerate(dong):
        p = khung.paragraphs[0] if i == 0 else khung.add_paragraph()
        p.alignment = can
        p.space_after = Pt(co * 0.35)
        chu, kieu = (d, {}) if isinstance(d, str) else d
        r_ = p.add_run()
        r_.text = ("• " + chu) if gach and not kieu.get("khong_gach") else chu
        r_.font.name = FONT
        r_.font.size = Pt(kieu.get("co", co))
        r_.font.bold = kieu.get("dam", dam)
        r_.font.color.rgb = kieu.get("mau", mau)
    return hop


def hop_nen(trang, x, y, r, c, mau):
    h = trang.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(y), Cm(r), Cm(c))
    h.fill.solid()
    h.fill.fore_color.rgb = mau
    h.line.fill.background()
    return h


def them_anh(trang, file, x, y, r=None, c=None):
    kw = {}
    if r:
        kw["width"] = Cm(r)
    if c:
        kw["height"] = Cm(c)
    return trang.shapes.add_picture(str(file), Cm(x), Cm(y), **kw)


def them_bang(trang, x, y, r, tieu_de, dong, co=14, rong_cot=None, cao_dong=1.0, cao_tieu_de=None):
    bang = trang.shapes.add_table(len(dong) + 1, len(tieu_de), Cm(x), Cm(y), Cm(r), Cm(cao_dong * (len(dong) + 1))).table
    if rong_cot:
        for i, w in enumerate(rong_cot):
            bang.columns[i].width = Cm(w)
    if cao_tieu_de:
        bang.rows[0].height = Cm(cao_tieu_de)
        for j in range(1, len(dong) + 1):
            bang.rows[j].height = Cm(cao_dong)
    for i, t in enumerate(tieu_de):
        o = bang.cell(0, i)
        o.text = t
        o.fill.solid()
        o.fill.fore_color.rgb = XANH
        for p in o.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            for r_ in p.runs:
                r_.font.size, r_.font.bold, r_.font.name, r_.font.color.rgb = Pt(co), True, FONT, TRANG
    for j, d in enumerate(dong, 1):
        for i, gt in enumerate(d):
            o = bang.cell(j, i)
            o.text = str(gt)
            o.fill.solid()
            o.fill.fore_color.rgb = NEN_NHAT if j % 2 == 0 else TRANG
            for p in o.text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT if i == 0 else PP_ALIGN.CENTER
                for r_ in p.runs:
                    r_.font.size, r_.font.name, r_.font.color.rgb = Pt(co), FONT, DEN
    return bang


def du_lieu():
    ket_qua = doc_ket_qua()
    tt = {d.ma: d for _, d in bang_tong_hop(ket_qua).iterrows()}
    rq = tra_loi_rq(ket_qua)
    phan_tich = json.load(open(THU_MUC_KET_QUA / "phan_tich.json", encoding="utf-8"))
    return tt, rq, phan_tich


def tb_sd(d, chi_so="macro_f1", n=3):
    tb, sd = d[f"{chi_so}_tb"], d[f"{chi_so}_std"]
    return s(tb, n) if sd != sd else f"{s(tb, n)} ± {s(sd, n)}"


def trang_tieu_de(pr, tieu_de, so):
    trang = pr.slides.add_slide(pr.slide_layouts[6])
    hop_nen(trang, 0, 0, 33.87, 2.3, XANH)
    them_chu(trang, 1.2, 0.3, 30, 1.7, tieu_de, co=28, mau=TRANG, dam=True, neo=MSO_ANCHOR.MIDDLE)
    them_chu(trang, 30.5, 18.1, 3, 0.8, str(so), co=12, mau=XAM, can=PP_ALIGN.RIGHT)
    return trang


def tao_slide(tt, rq, phan_tich):
    pr = Presentation()
    pr.slide_width, pr.slide_height = Cm(33.87), Cm(19.05)
    a, b = rq["RQ1"]["pretrained_vs_scratch_100"], rq["RQ1"]["pretrained_vs_scratch_20"]
    g, h = rq["RQ2"]["dong_gop_augmentation"], rq["RQ2"]["dong_gop_fine_tune_toan_bo"]

    t = pr.slides.add_slide(pr.slide_layouts[6])
    hop_nen(t, 0, 0, 33.87, 19.05, XANH)
    them_chu(t, 2, 1.6, 30, 1.2, "TRƯỜNG ĐẠI HỌC SÀI GÒN · KHOA TOÁN ỨNG DỤNG", co=18, mau=TRANG, dam=True)
    them_chu(t, 2, 2.8, 30, 1, "Môn học: Học sâu (Deep Learning) · Nhóm 18", co=16, mau=TRANG)
    them_chu(t, 2, 6.0, 30, 5, ["Phân loại món ăn Việt Nam từ ảnh bằng CNN",
                                ("So sánh transfer learning với huấn luyện từ đầu và vai trò của tăng cường dữ liệu", {"co": 22, "dam": False})],
             co=38, mau=TRANG, dam=True)
    them_chu(t, 2, 13.2, 30, 3.5, ["Sinh viên thực hiện: Võ Tường Long · MSSV 3123580023",
                                   "Giảng viên hướng dẫn: Đỗ Như Tài",
                                   "Mã nguồn: github.com/tuonglong1012/Mon_Hoc_Sau_DDU1231 (nhánh DoAn_PhanLoaiMonAnVN)"], co=16, mau=TRANG)

    n = 2
    t = trang_tieu_de(pr, "Bài toán và mục tiêu", n)
    them_chu(t, 1.5, 3.2, 17, 13, [
        "Nhập: ảnh một món ăn Việt Nam. Xuất: 1 trong 30 món.",
        "Khó vì nhiều món giống nhau (bún riêu và bún bò Huế, hủ tiếu và bánh canh, bánh chưng và bánh tét).",
        "Ứng dụng: du lịch, gợi ý thực đơn, ghi nhật ký ăn uống.",
        "Mục tiêu: trả lời bằng số liệu khi dữ liệu và GPU hạn chế, nên dùng trọng số pretrained, tăng cường dữ liệu và fine-tune ra sao."], co=22, gach=True)
    them_anh(t, THU_MUC_HINH / "anh_mau.png", 19.5, 3.2, r=13.3)

    n += 1
    t = trang_tieu_de(pr, "Câu hỏi nghiên cứu và giả thuyết (chốt trước khi huấn luyện)", n)
    them_bang(t, 1.5, 3.4, 30.8, ["", "Câu hỏi", "Giả thuyết", "Thí nghiệm"], [
        ["RQ1", "Fine-tune ResNet-18 pretrained có tăng Macro-F1 so với huấn luyện từ đầu không? Khoảng cách đổi thế nào khi chỉ còn 20% dữ liệu?",
         "Pretrained cao hơn scratch; khoảng cách lớn hơn khi ít dữ liệu", "E1 và E2; E5 và E6; E0 làm mốc"],
        ["RQ2", "Tăng cường dữ liệu và fine-tune toàn bộ backbone (so với chỉ train head) đóng góp bao nhiêu?",
         "Cả hai đều làm tăng Macro-F1", "E1 và E3; E1 và E4"]], co=18, rong_cot=[2.2, 14, 9, 5.6], cao_dong=3.0, cao_tieu_de=1.3)
    them_chu(t, 1.5, 11.6, 30, 4.5, ["Metric chính: Macro-F1 (lớp hơi mất cân bằng, tỉ lệ 3,45 lần). Thêm Accuracy, Top-5, Balanced Accuracy, AUROC.",
                                     "Kết luận khi hiệu cùng dấu ở mọi seed và lớn hơn 2 lần độ lệch chuẩn của hiệu."], co=18, gach=True)

    n += 1
    t = trang_tieu_de(pr, "Dữ liệu 30VNFoods và chống rò rỉ", n)
    them_chu(t, 1.5, 3.2, 15.5, 13.5, [
        "25 136 ảnh, 30 món, CC BY-NC-SA 4.0; bài báo gốc: accuracy 77,54%, top-5 96,07%.",
        "Loại 332 ảnh lỗi hoặc gần trùng bằng dHash 64 bit (Hamming ≤ 3), ưu tiên giữ test, rồi val, rồi train.",
        "Chia: train 17 269, val 2 495, test 5 040 (test giữ nguyên như bộ gốc).",
        "Test chỉ dùng đánh giá cuối; chọn epoch theo val.",
        "Giữ đủ 30 lớp; Bánh đúc nhiễu, phân tích riêng."], co=20, gach=True)
    them_anh(t, THU_MUC_HINH / "phan_bo_lop.png", 17.3, 3.0, c=14.5)

    n += 1
    t = trang_tieu_de(pr, "Mô hình và cấu hình huấn luyện (PyTorch)", n)
    them_chu(t, 1.5, 3.2, 15.5, 13.5, [
        "ResNet-18 (11,2 triệu tham số), thay lớp cuối 512 → 30; trọng số ImageNet-1k (torchvision).",
        "CNN nhỏ tự thiết kế (1,18 triệu tham số) làm baseline.",
        "Tiền xử lý: 224×224, chuẩn hóa ImageNet; augmentation: RandomResizedCrop, lật ngang, ColorJitter.",
        "Huấn luyện: AdamW (lr 1e-3, wd 0,05), OneCycleLR, label smoothing 0,1, batch 64, 15 epoch, dừng sớm theo Macro-F1 val, mixed precision.",
        "Kaggle GPU Tesla T4; 3 seed cho E1, E2, E3."], co=20, gach=True)
    them_bang(t, 17.8, 3.6, 14.5, ["Mã", "Thí nghiệm", "Đổi"], [
        ["E0", "CNN nhỏ (baseline)", "–"], ["E1", "Full", "–"], ["E2", "Bỏ pretrained", "pretrained"],
        ["E3", "Bỏ augmentation", "augmentation"], ["E4", "Đóng băng backbone", "fine-tune"],
        ["E5", "E1, 20% dữ liệu", "lượng dữ liệu"], ["E6", "E2, 20% dữ liệu", "lượng dữ liệu"]],
        co=15, rong_cot=[1.8, 6.7, 6.0], cao_dong=1.3)

    n += 1
    t = trang_tieu_de(pr, "Kết quả trên tập test", n)
    them_anh(t, THU_MUC_HINH / "so_sanh_thi_nghiem.png", 1.2, 3.0, r=19.5)
    them_bang(t, 21.2, 3.4, 11.8, ["", "Macro-F1", "Acc."], [[ma, tb_sd(tt[ma]), s(tt[ma]["accuracy_tb"], 3)] for ma in tt],
              co=14, rong_cot=[1.6, 6.0, 4.2], cao_dong=1.2)
    them_chu(t, 21.2, 13.6, 11.8, 4, ["± là độ lệch chuẩn giữa 3 seed.",
                                      f"E1 đạt accuracy {s(tt['E1']['accuracy_tb'] * 100, 1)}% trên 5 040 ảnh test gốc; bài báo gốc 77,54% (mô hình và xử lý dữ liệu khác, chỉ tham khảo)."], co=14, mau=XAM)

    n += 1
    t = trang_tieu_de(pr, "RQ1: pretrained so với huấn luyện từ đầu", n)
    them_bang(t, 1.5, 3.4, 30.8, ["So sánh", "A", "B", "Chênh lệch", "Theo seed"], [
        ["E1 (A) so E2 (B), 100% dữ liệu", s(a["tb_a"]), s(a["tb_b"]), "+" + s(a["chenh_tb"]), ", ".join("+" + s(v) for v in a["chenh_theo_seed"])],
        ["E5 (A) so E6 (B), 20% dữ liệu", s(b["tb_a"]), s(b["tb_b"]), "+" + s(b["chenh_tb"]), "+" + s(b["chenh_theo_seed"][0]) + " (1 seed)"]],
        co=18, rong_cot=[10, 3.5, 3.5, 4.5, 9.3], cao_dong=1.8)
    them_chu(t, 1.5, 9.2, 30.8, 8, [
        f"Pretrained hơn scratch {s(a['chenh_tb'])} Macro-F1, hiệu dương ở cả 3 seed: ủng hộ giả thuyết.",
        f"Còn 20% dữ liệu: khoảng cách tăng lên {s(b['chenh_tb'])}, gấp khoảng {b['chenh_tb'] / a['chenh_tb']:.1f} lần (một seed, chỉ báo).",
        f"CNN nhỏ E0 ({s(tt['E0']['macro_f1_tb'])}) gần bằng ResNet-18 scratch ({s(tt['E2']['macro_f1_tb'])}): lợi thế đến từ trọng số pretrained, không riêng từ kiến trúc."],
        co=22, gach=True)

    n += 1
    t = trang_tieu_de(pr, "RQ2: tăng cường dữ liệu và fine-tune toàn bộ", n)
    them_bang(t, 1.5, 3.4, 30.8, ["So sánh", "A", "B", "Chênh lệch", "Theo seed"], [
        ["E1 (A) so E3 (B), bỏ augmentation", s(g["tb_a"]), s(g["tb_b"]), "+" + s(g["chenh_tb"]), ", ".join("+" + s(v) for v in g["chenh_theo_seed"])],
        ["E1 (A) so E4 (B), chỉ train head", s(h["tb_a"]), s(h["tb_b"]), "+" + s(h["chenh_tb"]), "+" + s(h["chenh_theo_seed"][0]) + " (1 seed)"]],
        co=18, rong_cot=[10, 3.5, 3.5, 4.5, 9.3], cao_dong=1.8)
    them_chu(t, 1.5, 9.2, 30.8, 8, [
        f"Augmentation: +{s(g['chenh_tb'])}, nhất quán ở 3 seed nhưng khiêm tốn; bỏ augmentation làm khoảng cách train – val tăng ({s(tt['E3']['khoang_cach_train_val_acc'])} so với {s(tt['E1']['khoang_cach_train_val_acc'])}).",
        f"Fine-tune toàn bộ hơn chỉ train head {s(h['chenh_tb'])} (một seed): đặc trưng ImageNet đóng băng chưa đủ phân biệt các món gần giống.",
        "Thứ tự đóng góp: pretrained lớn nhất, rồi fine-tune toàn bộ, rồi augmentation."], co=22, gach=True)

    n += 1
    t = trang_tieu_de(pr, "Đường học và overfitting", n)
    them_anh(t, THU_MUC_HINH / "duong_hoc.png", 1.2, 3.0, r=31.4)
    them_chu(t, 1.5, 13.4, 31, 4.5, [
        f"Khoảng cách accuracy train − val: E1 {s(tt['E1']['khoang_cach_train_val_acc'])}, E3 {s(tt['E3']['khoang_cach_train_val_acc'])}, E5 {s(tt['E5']['khoang_cach_train_val_acc'])}: bỏ augmentation hoặc giảm dữ liệu làm overfitting tăng.",
        "E1 và E2 tốt nhất ở epoch cuối: 15 epoch có thể chưa hội tụ hết, nhất là huấn luyện từ đầu."], co=18, gach=True)

    n += 1
    t = trang_tieu_de(pr, "Phân tích lỗi", n)
    cap = phan_tich["cap_nham_E1_seed42"][:6]
    them_bang(t, 1.5, 3.4, 15, ["Lớp thật", "Dự đoán nhầm", "Số ảnh"], [[c["that"], c["du_doan"], c["so_anh"]] for c in cap],
              co=16, rong_cot=[5.5, 6, 3.5], cao_dong=1.4, cao_tieu_de=1.4)
    them_chu(t, 1.5, 13.6, 15, 4.5, ["Nhầm theo cặp món giống nhau về hình thức, không ngẫu nhiên.",
                                     "Lớp yếu nhất: Bánh canh, Hủ tiếu, Bánh đúc, Phở, Nem chua."], co=17, gach=True)
    them_anh(t, THU_MUC_HINH / "ma_tran_nham_lan_E1.png", 17.8, 3.0, r=15.0)

    n += 1
    t = trang_tieu_de(pr, "Grad-CAM: mô hình nhìn vào đâu", n)
    them_anh(t, THU_MUC_HINH / "grad_cam.png", 1.5, 2.9, c=15.9)
    them_chu(t, 11.0, 3.4, 21.8, 13.5, [
        "Ảnh đúng: cả hai mô hình nhìn vào tô, nước dùng và topping; E1 chú ý gọn hơn, tự tin hơn.",
        "Ảnh sai: vùng chú ý nằm ở đặc trưng của lớp bị nhầm (nước dùng đỏ của bún bò Huế, sợi hủ tiếu).",
        "Quan sát định tính trên vài ảnh, không dùng để khẳng định quan hệ nhân quả."], co=22, gach=True)

    n += 1
    t = trang_tieu_de(pr, "Demo Gradio", n)
    them_anh(t, THU_MUC_HINH / "demo_gradio.png", 1.5, 3.0, r=18)
    them_chu(t, 20.5, 3.4, 12.5, 13.5, [
        "Tải ảnh, trả về 5 món có xác suất cao nhất và vùng chú ý Grad-CAM.",
        f"Chạy trên CPU, khoảng {tt['E1']['do_tre_ms_cpu']:.0f} ms mỗi ảnh.",
        "Chạy: python demo.py",
        "Giới hạn: chỉ 30 món; không có lớp “không phải món ăn”."], co=19, gach=True)

    n += 1
    t = trang_tieu_de(pr, "Kết luận, hạn chế và hướng phát triển", n)
    them_chu(t, 1.5, 3.2, 15.3, 14, [("Kết luận", {"dam": True, "khong_gach": True, "mau": XANH}),
                                     f"RQ1: pretrained hơn scratch {s(a['chenh_tb'], 2)} Macro-F1 (100% dữ liệu) và {s(b['chenh_tb'], 2)} (20%).",
                                     f"RQ2: augmentation +{s(g['chenh_tb'], 3)}; fine-tune toàn bộ hơn chỉ train head {s(h['chenh_tb'], 2)}.",
                                     f"Mô hình đầy đủ: Macro-F1 {tb_sd(tt['E1'])}, accuracy {s(tt['E1']['accuracy_tb'] * 100, 1)}%."], co=24, gach=True)
    them_chu(t, 17.5, 3.2, 15.3, 14, [("Hạn chế", {"dam": True, "khong_gach": True, "mau": XANH}),
                                      "Một lần chia dữ liệu; E0, E4, E5, E6 chỉ một seed.",
                                      "Ngân sách 15 epoch cố định, chưa dò siêu tham số riêng, chưa đo VRAM.",
                                      ("Hướng phát triển", {"dam": True, "khong_gach": True, "mau": XANH}),
                                      "Thêm lớp “không phải món ăn”; làm sạch nhãn; thử mô hình lớn hơn; nhiều seed và nhiều cách chia."], co=24, gach=True)

    n += 1
    t = trang_tieu_de(pr, "Tài liệu tham khảo và ghi nhận", n)
    them_chu(t, 1.5, 3.2, 31, 14, [
        "30VNFoods, IEEE Xplore 9530774; Kaggle quandang/vietnamese-foods (CC BY-NC-SA 4.0).",
        "He et al., Deep Residual Learning for Image Recognition, CVPR 2016. Deng et al., ImageNet, CVPR 2009.",
        "Selvaraju et al., Grad-CAM, ICCV 2017. Loshchilov và Hutter, AdamW, ICLR 2019. Smith và Topin, OneCycle, 2018.",
        "Trọng số torchvision ResNet18 IMAGENET1K_V1; PyTorch; Gradio.",
        "Mã nguồn và báo cáo được viết với hỗ trợ của công cụ AI (Claude); sinh viên chạy thí nghiệm, kiểm tra và chịu trách nhiệm về nội dung."], co=24, gach=True)
    pr.save(FILE_SLIDE)


def tao_poster(tt, rq, phan_tich):
    pr = Presentation()
    pr.slide_width, pr.slide_height = Cm(59.4), Cm(84.1)
    t = pr.slides.add_slide(pr.slide_layouts[6])
    a, b = rq["RQ1"]["pretrained_vs_scratch_100"], rq["RQ1"]["pretrained_vs_scratch_20"]
    g, h = rq["RQ2"]["dong_gop_augmentation"], rq["RQ2"]["dong_gop_fine_tune_toan_bo"]
    hop_nen(t, 0, 0, 59.4, 11.5, XANH)
    them_chu(t, 2, 1.0, 55, 1.6, "TRƯỜNG ĐẠI HỌC SÀI GÒN · KHOA TOÁN ỨNG DỤNG · MÔN HỌC SÂU · NHÓM 18", co=26, mau=TRANG, dam=True)
    them_chu(t, 2, 3.0, 55, 5, "Phân loại món ăn Việt Nam từ ảnh bằng CNN", co=68, mau=TRANG, dam=True)
    them_chu(t, 2, 7.2, 55, 2.2, "So sánh transfer learning với huấn luyện từ đầu và vai trò của tăng cường dữ liệu", co=32, mau=TRANG)
    them_chu(t, 2, 9.6, 55, 1.5, "Võ Tường Long · MSSV 3123580023 · GVHD: Đỗ Như Tài", co=26, mau=TRANG, dam=True)

    def khung(x, y, r, c, tieu_de):
        hop_nen(t, x, y, r, 1.9, XANH)
        them_chu(t, x + 0.4, y + 0.1, r - 0.8, 1.7, tieu_de, co=30, mau=TRANG, dam=True, neo=MSO_ANCHOR.MIDDLE)
        hop_nen(t, x, y + 1.9, r, c - 1.9, NEN_NHAT)

    cot_t, cot_p, rong = 2, 30.4, 27
    y = 12.8
    khung(cot_t, y, rong, 11.6, "1. Bài toán")
    them_chu(t, cot_t + 0.5, y + 2.2, rong - 1, 8, [
        "Nhập: ảnh một món ăn. Xuất: 1 trong 30 món Việt Nam.",
        "Khó vì nhiều món giống nhau: bún riêu và bún bò Huế, hủ tiếu và bánh canh, bánh chưng và bánh tét.",
        "Mục tiêu: đo vai trò của pretrained, tăng cường dữ liệu và fine-tune khi dữ liệu hạn chế."], co=30, gach=True)
    khung(cot_p, y, rong, 11.6, "2. Dữ liệu 30VNFoods")
    them_chu(t, cot_p + 0.5, y + 2.2, rong - 1, 8, [
        "25 136 ảnh, 30 món (CC BY-NC-SA 4.0).",
        "Loại 332 ảnh lỗi hoặc gần trùng (dHash) để không rò rỉ giữa các tập.",
        "Train 17 269 · Val 2 495 · Test 5 040 (test giữ nguyên bộ gốc)."], co=30, gach=True)
    y = 24.9
    khung(cot_t, y, 55.4, 7.6, "3. Câu hỏi nghiên cứu (chốt trước khi huấn luyện)")
    them_chu(t, cot_t + 0.5, y + 2.2, 54.4, 5.4, [
        "RQ1: Fine-tune ResNet-18 pretrained có hơn huấn luyện từ đầu không, và khoảng cách đổi thế nào khi chỉ còn 20% dữ liệu?",
        "RQ2: Tăng cường dữ liệu và fine-tune toàn bộ backbone (so với chỉ train head) đóng góp bao nhiêu Macro-F1?"], co=30, gach=True)
    y = 32.2
    khung(cot_t, y, rong, 15.6, "4. Phương pháp")
    them_chu(t, cot_t + 0.5, y + 2.2, rong - 1, 13.4, [
        "ResNet-18 (11,2 triệu tham số), trọng số ImageNet; baseline CNN nhỏ 1,18 triệu tham số.",
        "Ảnh 224×224; augmentation: cắt ngẫu nhiên, lật, đổi màu.",
        "AdamW, OneCycle, label smoothing, 15 epoch, dừng sớm theo Macro-F1 val, mixed precision.",
        "Kaggle T4; 3 seed cho E1, E2, E3; ma trận 7 thí nghiệm E0 đến E6, mỗi lần đổi một yếu tố."], co=28, gach=True)
    khung(cot_p, y, rong, 15.6, "5. Kết quả (Macro-F1 trên test)")
    them_bang(t, cot_p + 0.6, y + 2.5, rong - 1.2, ["Thí nghiệm", "Macro-F1"], [
        ["E0 CNN nhỏ", tb_sd(tt["E0"])], ["E1 Full", tb_sd(tt["E1"])], ["E2 bỏ pretrained", tb_sd(tt["E2"])],
        ["E3 bỏ augmentation", tb_sd(tt["E3"])], ["E4 đóng băng backbone", tb_sd(tt["E4"])],
        ["E5 Full, 20% dữ liệu", tb_sd(tt["E5"])], ["E6 bỏ pretrained, 20%", tb_sd(tt["E6"])]],
        co=22, rong_cot=[14.5, 11.3], cao_dong=1.55)
    y = 48.3
    khung(cot_t, y, 55.4, 16.6, "6. So sánh các cấu hình")
    them_anh(t, THU_MUC_HINH / "so_sanh_thi_nghiem.png", cot_t + 0.6, y + 2.3, r=31)
    them_chu(t, cot_t + 32.4, y + 2.8, 22.2, 13.5, [
        f"RQ1: pretrained hơn scratch +{s(a['chenh_tb'])} (ổn định 3 seed); còn 20% dữ liệu: +{s(b['chenh_tb'])}.",
        f"RQ2: augmentation +{s(g['chenh_tb'])}; fine-tune toàn bộ hơn chỉ train head +{s(h['chenh_tb'])}."], co=30, gach=True)
    y = 65.4
    khung(cot_t, y, 27, 16.8, "7. Grad-CAM và lỗi thường gặp")
    them_anh(t, THU_MUC_HINH / "grad_cam.png", cot_t + 0.6, y + 2.2, c=14.2)
    them_chu(t, cot_t + 9.4, y + 2.4, 17, 13, ["Mô hình nhìn vào tô, nước dùng, topping.",
                                              "Nhầm nhiều: bún riêu → bún bò Huế (27 ảnh), hủ tiếu ↔ bánh canh."], co=26, gach=True)
    khung(cot_p, y, rong, 16.8, "8. Demo và kết luận")
    them_anh(t, THU_MUC_HINH / "demo_gradio.png", cot_p + 0.6, y + 2.2, r=11.6)
    them_chu(t, cot_p + 12.6, y + 2.3, 14.2, 14, [
        f"E1: Macro-F1 {tb_sd(tt['E1'])}, accuracy {s(tt['E1']['accuracy_tb'] * 100, 1)}%.",
        "Dữ liệu càng ít, pretrained càng quan trọng.",
        "Demo Gradio chạy trên CPU."], co=24, gach=True)
    them_chu(t, 2, 82.8, 55, 1, "Mã nguồn: github.com/tuonglong1012/Mon_Hoc_Sau_DDU1231 (nhánh DoAn_PhanLoaiMonAnVN)", co=18, mau=XAM)
    pr.save(FILE_POSTER)


if __name__ == "__main__":
    tt, rq, phan_tich = du_lieu()
    tao_slide(tt, rq, phan_tich)
    tao_poster(tt, rq, phan_tich)
    print("Da tao:", FILE_SLIDE.name, FILE_POSTER.name)
