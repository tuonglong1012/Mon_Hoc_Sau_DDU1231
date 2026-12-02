import inspect
import json
from datetime import date
from pathlib import Path

import numpy as np
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

import n0_iris_bayes
import n1_mnist_mlp
import n1_xap_xi_ham_mlp
import n2_cam_xuc_cnn
import n2_gioi_tinh_cnn
import n2_mnist_cnn
import n3_mnist_cnn_lstm
import n5_phat_hien_xe
import n5_segnet
import tien_ich

HO_TEN = "Võ Tường Long"
GIANG_VIEN = "Đỗ Như Tài"
MA_SV = "3123580023"
TEN_FILE = "BTL03_KerasSangPyTorch_VoTuongLong_3123580023.docx"
NHANH = "BTL03_KerasSangPyTorch"
REPO = f"https://github.com/tuonglong1012/Mon_Hoc_Sau_DDU1231/tree/{NHANH}"
THU_MUC = Path(__file__).resolve().parent
KET_QUA = THU_MUC / "ket_qua"
MAU_TIEU_DE = RGBColor(0x00, 0x00, 0x00)
LOGO = THU_MUC / "hinh" / "logoSGU.jpg"
DEM_HINH = [0]


def muc_luc(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run("MỤC LỤC")
    r.bold = True
    r.font.size = Pt(16)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(1)
    run = p.add_run()
    for loai, noi_dung in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None), ("text", "Nhấn chuột phải vào đây và chọn Update Field để cập nhật mục lục."), ("end", None)):
        if loai == "text":
            el = OxmlElement("w:t")
            el.text = noi_dung
        elif loai:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), loai)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = noi_dung
        run._r.append(el)


def cai_dat_tai_lieu(doc):
    for section in doc.sections:
        section.orientation = WD_ORIENT.PORTRAIT
        section.page_width = Cm(21)
        section.page_height = Cm(29.7)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2)
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
    kieu = doc.styles["Normal"]
    kieu.font.name = "Times New Roman"
    kieu.font.size = Pt(13)
    kieu.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    kieu.paragraph_format.space_after = Pt(4)
    kieu.paragraph_format.line_spacing = 1.2
    for ten, co in (("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 13)):
        h = doc.styles[ten]
        h.font.name = "Times New Roman"
        h.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        h.font.size = Pt(co)
        h.font.bold = True
        h.font.color.rgb = MAU_TIEU_DE
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(4)


def them_so_trang(doc):
    p = doc.sections[0].footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for loai, noi_dung in (("begin", None), (None, "PAGE"), ("end", None)):
        if loai:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), loai)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = noi_dung
        run._r.append(el)


def doan(doc, van_ban, dam=False, nghieng=False, can=None, co=None):
    p = doc.add_paragraph()
    run = p.add_run(van_ban)
    run.bold = dam
    run.italic = nghieng
    if co:
        run.font.size = Pt(co)
    if can:
        p.alignment = can
    return p


def doan_nhieu_phan(doc, cac_phan):
    p = doc.add_paragraph()
    for noi_dung, dam in cac_phan:
        r = p.add_run(noi_dung)
        r.bold = dam
    return p


def cong_thuc(doc, van_ban):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(van_ban)
    run.font.name = "Cambria Math"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Cambria Math")
    run.font.size = Pt(13)
    return p


def gach_dau_dong(doc, van_ban):
    return doc.add_paragraph(van_ban, style="List Bullet")


def danh_so(doc, van_ban):
    return doc.add_paragraph(van_ban, style="List Number")


def bang(doc, tieu_de_cot, cac_dong, do_rong=None, chu_nho=False):
    t = doc.add_table(rows=1, cols=len(tieu_de_cot))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = do_rong is None
    for i, ten in enumerate(tieu_de_cot):
        o = t.rows[0].cells[i]
        o.text = ""
        r = o.paragraphs[0].add_run(ten)
        r.bold = True
        r.font.size = Pt(10 if chu_nho else 11)
        o.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        o.paragraphs[0].paragraph_format.keep_with_next = True
    for dong in cac_dong:
        cells = t.add_row().cells
        for i, gt in enumerate(dong):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(gt))
            r.font.size = Pt(10 if chu_nho else 11)
            cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if do_rong:
        for dong in t.rows:
            for i, w in enumerate(do_rong):
                dong.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


def hinh(doc, duong_dan, ten, rong=16):
    DEM_HINH[0] += 1
    doc.add_picture(str(duong_dan), width=Cm(rong))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doan(doc, f"Hình {DEM_HINH[0]}. {ten}", nghieng=True, can=WD_ALIGN_PARAGRAPH.CENTER, co=11)


def khoi_code(doc, ma):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    o = t.rows[0].cells[0]
    o.text = ""
    p = o.paragraphs[0]
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(0)
    dong = ma.rstrip("\n").split("\n")
    for k, d in enumerate(dong):
        r = p.add_run(d)
        r.font.name = "Consolas"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        r.font.size = Pt(9)
        if k < len(dong) - 1:
            r.add_break(WD_BREAK.LINE)
    doc.add_paragraph()


def cat_logo():
    with Image.open(LOGO) as anh:
        anh = anh.convert("RGB")
        mat_na = Image.eval(anh.convert("L"), lambda p: 255 if p < 235 else 0)
        khung = mat_na.getbbox()
        anh = anh.crop(khung)
        canh = max(anh.size)
        vuong = Image.new("RGB", (canh, canh), "white")
        vuong.paste(anh, ((canh - anh.width) // 2, (canh - anh.height) // 2))
        duong_dan = THU_MUC / "hinh" / "logoSGU_cat.png"
        vuong.save(duong_dan)
    return duong_dan


def khung_trang(section):
    vien = OxmlElement("w:pgBorders")
    vien.set(qn("w:offsetFrom"), "page")
    for canh in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{canh}")
        el.set(qn("w:val"), "thinThickSmallGap")
        el.set(qn("w:sz"), "24")
        el.set(qn("w:space"), "24")
        el.set(qn("w:color"), "000000")
        vien.append(el)
    section._sectPr.find(qn("w:pgMar")).addnext(vien)


def danh_so_tu_dau(section):
    so_trang = OxmlElement("w:pgNumType")
    so_trang.set(qn("w:start"), "1")
    cols = section._sectPr.find(qn("w:cols"))
    if cols is not None:
        cols.addprevious(so_trang)
    else:
        section._sectPr.append(so_trang)


def dong_bia(doc, van_ban, co, dam=True, nghieng=False, mau=None, truoc=0, sau=0):
    p = doan(doc, van_ban, dam=dam, nghieng=nghieng, can=WD_ALIGN_PARAGRAPH.CENTER, co=co)
    p.paragraph_format.space_before = Pt(truoc)
    p.paragraph_format.space_after = Pt(sau)
    p.paragraph_format.line_spacing = 1.0
    if mau:
        p.runs[0].font.color.rgb = mau
    return p


def trang_bia(doc):
    dong_bia(doc, "TRƯỜNG ĐẠI HỌC SÀI GÒN", 15, sau=2)
    dong_bia(doc, "KHOA TOÁN ỨNG DỤNG", 14)
    dong_bia(doc, "──────── o0o ────────", 12, dam=False, sau=18)
    doc.add_picture(str(cat_logo()), width=Cm(5))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    dong_bia(doc, "MÔN HỌC: HỌC SÂU (DEEP LEARNING)", 15, truoc=24, sau=24)
    dong_bia(doc, "BÁO CÁO BÀI TẬP LỚN 03", 20, sau=8)
    dong_bia(doc, "CHUYỂN MÃ NGUỒN TỪ KERAS", 24, mau=MAU_TIEU_DE)
    dong_bia(doc, "SANG PYTORCH", 24, mau=MAU_TIEU_DE, sau=6)
    dong_bia(doc, "(Porting Keras Examples to PyTorch)", 14, dam=False, nghieng=True, sau=80)
    t = doc.add_table(rows=4, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (nhan, gt) in enumerate((("Giảng viên hướng dẫn:", GIANG_VIEN), ("Sinh viên thực hiện:", HO_TEN), ("Mã số sinh viên:", MA_SV), ("Mã nguồn:", f"github.com/tuonglong1012/Mon_Hoc_Sau_DDU1231\n(nhánh {NHANH})"))):
        t.rows[i].cells[0].text = ""
        r = t.rows[i].cells[0].paragraphs[0].add_run(nhan)
        r.bold = True
        r.font.size = Pt(14)
        t.rows[i].cells[1].text = ""
        r = t.rows[i].cells[1].paragraphs[0].add_run(gt)
        r.font.size = Pt(14 if i < 3 else 12)
        r.bold = i < 2
        t.rows[i].cells[0].width = Cm(6)
        t.rows[i].cells[1].width = Cm(10)
    dong_bia(doc, f"TP. Hồ Chí Minh, tháng {date.today().month} năm {date.today().year}", 13, dam=False, nghieng=True, truoc=110)
    doc.add_section(WD_SECTION.NEW_PAGE)
    bia = doc.sections[0]
    khung_trang(bia)
    bia.different_first_page_header_footer = True
    danh_so_tu_dau(doc.sections[1])


def doc_kq(ten):
    duong_dan = KET_QUA / ten / "ket_qua.json"
    return json.loads(duong_dan.read_text(encoding="utf-8")) if duong_dan.exists() else {}


def hinh_kq(doc, ten, tep, chu_thich, rong=16):
    duong_dan = KET_QUA / ten / tep
    if duong_dan.exists():
        hinh(doc, duong_dan, chu_thich, rong)


def ma_nguon(doc, mo_dun, *cac_ten):
    khoi_code(doc, "\n\n".join(inspect.getsource(getattr(mo_dun, t)).rstrip() for t in cac_ten))


def tp(x, n=4):
    return "chưa có" if x is None else f"{float(x):.{n}f}"


def pt(x):
    return "chưa có" if x is None else f"{100 * float(x):.2f}%"


def nguyen(x):
    return "chưa có" if x is None else f"{int(x):,}".replace(",", ".")


def lay(d, *khoa):
    for k in khoa:
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


def bang_so_sanh(doc, cac_dong):
    bang(doc, ["Chỉ số", "Keras (notebook gốc)", "PyTorch (bản chuyển)"], cac_dong, do_rong=[6.2, 4.9, 4.9])


def gach(doc, cac_y):
    for y in cac_y:
        gach_dau_dong(doc, y)


def mo_dau(doc, so_bai, tieu_de, notebook, tep_py):
    doc.add_page_break()
    doc.add_heading(f"BÀI {so_bai}. {tieu_de}", level=1)
    doan_nhieu_phan(doc, [("Notebook gốc: ", True), (notebook, False), (". File PyTorch: ", True), (tep_py, False), (".", False)])


def viet_tong_quan(doc):
    doc.add_page_break()
    doc.add_heading("BÀI 1. TỔNG QUAN VÀ QUY TẮC CHUYỂN ĐỔI", level=1)
    doc.add_heading("a) Yêu cầu", level=2)
    doan(doc, "Chuyển toàn bộ mã nguồn ví dụ Keras của môn học (thư mục examples, 13 notebook) sang PyTorch; nộp báo cáo, mã đã chuyển và các file liên quan. Mỗi notebook được viết lại thành một file Python chạy độc lập, giữ nguyên dữ liệu, kiến trúc mạng, hàm mất mát, bộ tối ưu, siêu tham số và cách đánh giá của bản gốc, sau đó huấn luyện đủ số epoch để so sánh kết quả với số liệu Keras ghi trong notebook.")
    doc.add_heading("b) Môi trường chạy", level=2)
    mt = doc_kq("n0_bat_dau")
    gpu = ", ".join(f"{g['ten']} ({g['bo_nho_GB']} GB)" for g in mt.get("thiet_bi", [])) or "chưa có"
    bang(doc, ["Thành phần", "Keras (notebook gốc)", "PyTorch (bản chuyển)"], [
        ["Thư viện", "TensorFlow / Keras 2.x", f"PyTorch {mt.get('torch', 'chưa có')}, CUDA {mt.get('cuda_version', 'chưa có')}"],
        ["Phần cứng", "GPU GTX 1080 (theo ghi chú trong notebook)", f"Kaggle, GPU {gpu}"],
        ["Hạt giống ngẫu nhiên", "Không cố định (trừ bài CNN + LSTM)", "2018 cho mọi bài (tham số --seed)"],
    ], do_rong=[4.0, 6.0, 6.0])
    doc.add_heading("c) Bảng đối chiếu Keras và PyTorch", level=2)
    bang(doc, ["Keras", "PyTorch tương ứng"], [
        ["Model(inputs, outputs), Sequential", "Lớp con của nn.Module: khai báo lớp trong __init__, nối trong forward"],
        ["Input(shape=(H, W, C))", "Tensor (N, C, H, W): đổi trục NHWC sang NCHW khi nạp dữ liệu"],
        ["Dense(units, activation)", "nn.Linear(vào, ra) + hàm kích hoạt trong forward"],
        ["Conv2D(f, k, padding='same'/'valid')", "nn.Conv2d(vào, f, k, padding='same') hoặc padding=0"],
        ["MaxPooling2D, Dropout, Flatten", "nn.MaxPool2d, nn.Dropout, nn.Flatten"],
        ["BatchNormalization()", "nn.BatchNorm2d(c, momentum=0.01, eps=1e-3) (momentum PyTorch = 1 − momentum Keras)"],
        ["UpSampling2D()", "nn.Upsample(scale_factor=2, mode='nearest')"],
        ["TimeDistributed(lớp)", "Gộp (N, T) thành N·T, áp dụng lớp, tách lại (N, T, ...)"],
        ["LSTM(n, return_sequences)", "nn.LSTM(vào, n, batch_first=True); lấy bước cuối x[:, -1]"],
        ["Lambda(f)", "Biểu thức f viết thẳng trong forward"],
        ["softmax + categorical_crossentropy", "Đầu ra logits + nn.CrossEntropyLoss (đã gồm log-softmax); nhãn one-hot đổi sang chỉ số lớp"],
        ["loss='mse', 'mae'", "Bình phương sai số trung bình, nn.L1Loss"],
        ["SGD(lr), Adam(lr)", "torch.optim.SGD(lr), torch.optim.Adam(lr, eps=1e-7)"],
        ["compile + fit(validation_data)", "Hàm huan_luyen: vòng epoch, zero_grad, backward, step, đánh giá tập kiểm tra"],
        ["evaluate, predict", "danh_gia, du_doan với model.eval() và torch.no_grad()"],
        ["EarlyStopping, ReduceLROnPlateau", "Lớp DungSom, GiamLRKhiChung (cùng ngữ nghĩa patience, factor, min_lr)"],
        ["ModelCheckpoint, TensorBoard", "Lớp LuuTotNhat (torch.save state_dict), SummaryWriter"],
        ["ImageDataGenerator", "tang_cuong_keras: phép biến đổi affine ngẫu nhiên trên GPU (affine_grid, grid_sample)"],
        ["model.summary()", "tom_tat: duyệt các lớp bằng forward hook, in kích thước đầu ra và số tham số"],
        ["save_weights, load_weights", "torch.save(model.state_dict()), model.load_state_dict"],
    ], do_rong=[6.0, 10.0])
    doc.add_heading("d) Các điểm giữ cho kết quả tương đương", level=2)
    gach(doc, [
        "Khởi tạo trọng số như Keras (hàm khoi_tao_keras): Dense và Conv2D dùng Glorot uniform, bias bằng 0; LSTM dùng Glorot uniform cho trọng số đầu vào, trực giao cho trọng số hồi quy, bias cổng quên bằng 1. PyTorch mặc định dùng Kaiming uniform nên nếu không chỉnh, tốc độ hội tụ khác bản gốc.",
        "Adam của Keras dùng epsilon 1e-7, PyTorch mặc định 1e-8; BatchNormalization của Keras dùng momentum 0.99 và epsilon 1e-3. Cả hai được đặt lại cho đúng Keras.",
        "Keras tính độ chính xác trung bình theo batch trong lúc huấn luyện; bản PyTorch cộng dồn số mẫu đúng nên số liệu train là trung bình thật trên cả epoch.",
        "Số tham số: Keras đếm cả 2 thống kê trượt (mean, variance) của BatchNormalization là tham số không huấn luyện; PyTorch xếp chúng vào buffer. LSTM của PyTorch có 2 vector bias (bias_ih, bias_hh) thay vì 1. Vì vậy hai bài SegNet và CNN + LSTM lệch số tham số dù kiến trúc giống hệt.",
        "Các file dùng chung: tien_ich.py (khởi tạo, vòng huấn luyện, callback, tăng cường dữ liệu, vẽ đồ thị) và du_lieu.py (nạp dữ liệu, tự tạo dữ liệu giả khi chạy thử với --nhanh).",
    ])


def viet_bat_dau(doc):
    mo_dau(doc, 2, "GETTING STARTED VÀ GOOGLE COLAB", "0. Getting Started/getting_started.ipynb, colab_getting_started.ipynb", "n0_bat_dau.py, n0_colab.py")
    doc.add_heading("a) Kiểm tra thư viện và GPU", level=2)
    doan(doc, "Notebook Keras in phiên bản TensorFlow và danh sách thiết bị qua device_lib.list_local_devices(). Bản PyTorch dùng torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name và get_device_properties.")
    khoi_code(doc, (THU_MUC / "n0_bat_dau.py").read_text(encoding="utf-8"))
    mt = doc_kq("n0_bat_dau")
    if mt:
        bang(doc, ["Thông tin", "Giá trị trên Kaggle"], [["PyTorch", mt["torch"]], ["CUDA khả dụng", "Có" if mt["cuda"] else "Không"], ["Phiên bản CUDA", str(mt["cuda_version"])], ["cuDNN", str(mt["cudnn"])], ["GPU", ", ".join(f"{g['ten']}, {g['bo_nho_GB']} GB" for g in mt["thiet_bi"])]], do_rong=[5.0, 9.0])
    doc.add_heading("b) Notebook Colab", level=2)
    doan(doc, "Notebook Colab chỉ minh họa môi trường: lệnh uname, cài gói, gắn Google Drive, đọc một ảnh và lưu checkpoint. Bản PyTorch chạy trên Kaggle (môi trường thay thế Colab) làm các việc tương ứng: in thông tin máy, đọc và hiển thị ảnh test.jpg, lưu rồi nạp lại một checkpoint state_dict và kiểm tra trọng số trùng khớp.")
    cl = doc_kq("n0_colab")
    if cl:
        bang(doc, ["Thông tin", "Giá trị trên Kaggle"], [["Hệ điều hành", cl["uname"][:60]], ["Python", cl["python"]], ["Số CPU", str(cl["so_cpu"])], ["RAM", f"{cl.get('ram_GB', 'chưa có')} GB"], ["Dung lượng đĩa trống", f"{cl['o_dia_trong_GB']} GB"], ["Lưu và nạp checkpoint", "Đúng" if cl["luu_nap_checkpoint_dung"] else "Sai"]], do_rong=[5.0, 9.0])


def viet_iris(doc):
    mo_dau(doc, 3, "QUYẾT ĐỊNH BAYES TRÊN TẬP IRIS", "0. Getting Started/Iris_Bayesian_decision_making.ipynb", "n0_iris_bayes.py")
    doc.add_heading("a) Nội dung bản gốc", level=2)
    doan(doc, "Chọn ngẫu nhiên 60% trong 150 mẫu Iris làm tập huấn luyện, còn lại làm tập kiểm tra; ước lượng vector trung bình μₖ và ma trận hiệp phương sai Σₖ của từng lớp bằng NumPy, rồi phân loại bằng GaussianNB của scikit-learn.")
    doc.add_heading("b) Bản PyTorch", level=2)
    doan(doc, "Ước lượng μₖ, Σₖ bằng tensor (torch.cov), cài đặt lại hai bộ phân loại Bayes: Gauss ngây thơ (đường chéo, giống GaussianNB) và Gauss đầy đủ dùng torch.distributions.MultivariateNormal; giữ GaussianNB của scikit-learn để đối chứng.")
    ma_nguon(doc, n0_iris_bayes, "uoc_luong", "du_doan_gauss_day_du", "du_doan_gauss_ngay_tho")
    kq = doc_kq("n0_iris_bayes")
    doc.add_heading("c) Kết quả", level=2)
    bang_so_sanh(doc, [
        ["Số mẫu train / test", "90 / 60", f"{kq.get('so_train', 'chưa có')} / {kq.get('so_test', 'chưa có')}"],
        ["Độ chính xác GaussianNB (scikit-learn)", "0.9667", tp(kq.get("acc_sklearn_gnb"))],
        ["Độ chính xác Gauss ngây thơ (PyTorch)", "", tp(kq.get("acc_torch_gnb"))],
        ["Độ chính xác Gauss đầy đủ (PyTorch)", "", tp(kq.get("acc_torch_gauss_day_du"))],
    ])
    if kq:
        doan(doc, f"Bản PyTorch cho kết quả trùng scikit-learn trên {kq['trung_sklearn']}/{kq['so_test']} mẫu kiểm tra. Bản gốc chia tập ngẫu nhiên không cố định seed nên độ chính xác 0.9667 chỉ là một lần chia; bản chuyển cố định seed 2018.")


def viet_xap_xi(doc):
    mo_dau(doc, 4, "XẤP XỈ HÀM GAUSS BẰNG MLP", "1. MLP/Func_apxm_MLP.ipynb", "n1_xap_xi_ham_mlp.py")
    doc.add_heading("a) Nội dung bản gốc", level=2)
    doan(doc, "Dữ liệu là hàm mật độ Gauss 2 chiều N(0, I) trên lưới [−3, 3]²: 32 × 32 = 1024 điểm huấn luyện và 10 × 10 = 100 điểm kiểm tra. Mạng 2 → B (sigmoid) → 1 (sigmoid), hàm mất mát MSE, SGD lr = 0.01, batch 128. Khảo sát ảnh hưởng của số mẫu huấn luyện A (B = 16, C = 100), số nút ẩn B (A = 800, C = 100) và số epoch C (A = 800, B = 128).")
    doc.add_heading("b) Bản PyTorch", level=2)
    ma_nguon(doc, n1_xap_xi_ham_mlp, "GaussMLP", "mot_lan")
    doc.add_heading("c) Kết quả", level=2)
    hinh_kq(doc, "n1_xap_xi_ham_mlp", "du_lieu.png", "Dữ liệu huấn luyện và kiểm tra (hàm Gauss 2 chiều)", 14)
    hinh_kq(doc, "n1_xap_xi_ham_mlp", "khao_sat_ABC.png", "Sai số MSE train và test theo A, B, C (PyTorch)")
    kq = doc_kq("n1_xap_xi_ham_mlp")
    if kq:
        cac_dong = []
        for ten, mo_ta in (("A", "Số mẫu A"), ("B", "Số nút ẩn B"), ("C", "Số epoch C")):
            k = int(np.argmin(kq[ten]["test"]))
            cac_dong.append([mo_ta, f"{kq[ten]['gia_tri'][0]} → {kq[ten]['gia_tri'][-1]}", f"{kq[ten]['gia_tri'][k]} ({kq[ten]['test'][k]:.2e})", f"{kq[ten]['test'][0]:.2e} → {kq[ten]['test'][-1]:.2e}"])
        bang(doc, ["Biến khảo sát", "Miền giá trị", "Tốt nhất (MSE test)", "MSE test đầu → cuối"], cac_dong, do_rong=[3.5, 3.5, 4.5, 4.5])
        doan(doc, "Xu hướng giống bản Keras: nhiều mẫu hơn, nhiều nút ẩn hơn và nhiều epoch hơn đều làm giảm sai số, vì với SGD lr = 0.01 mạng sigmoid hội tụ chậm và chưa đến mức quá khớp.")


def viet_mnist_mlp(doc):
    mo_dau(doc, 5, "MLP PHÂN LOẠI CHỮ SỐ MNIST", "1. MLP/MNIST_MLP.ipynb", "n1_mnist_mlp.py")
    doc.add_heading("a) Nội dung bản gốc", level=2)
    doan(doc, "Ảnh 28 × 28 chia 255, Flatten → Dense 512 (ReLU) → Dropout 0.2 → Dense 512 (ReLU) → Dropout 0.2 → Dense 10 (softmax). Hàm mất mát categorical cross-entropy, SGD lr = 0.01, batch 128, 30 epoch.")
    doc.add_heading("b) Bản PyTorch", level=2)
    ma_nguon(doc, n1_mnist_mlp, "MnistMLP")
    kq = doc_kq("n1_mnist_mlp")
    doc.add_heading("c) Kết quả", level=2)
    bang_so_sanh(doc, [
        ["Số tham số", "669.706", nguyen(kq.get("so_tham_so"))],
        ["Số epoch", "30", nguyen(lay(kq, "lich_su", "so_epoch"))],
        ["Thời gian huấn luyện (phút)", "1.1312", tp(lay(kq, "lich_su", "thoi_gian_phut"))],
        ["Test loss", "0.1143", tp(lay(kq, "test", "loss"))],
        ["Test accuracy", "0.9648", tp(lay(kq, "test", "acc"))],
    ])
    hinh_kq(doc, "n1_mnist_mlp", "lich_su.png", "Loss và accuracy theo epoch, MLP trên MNIST")
    hinh_kq(doc, "n1_mnist_mlp", "du_doan.png", "Một số ảnh kiểm tra và nhãn dự đoán")


def viet_mnist_cnn(doc):
    mo_dau(doc, 6, "CNN PHÂN LOẠI CHỮ SỐ MNIST", "2. CNN + MLP/1_MNIST_CNN.ipynb", "n2_mnist_cnn.py")
    doc.add_heading("a) Nội dung bản gốc", level=2)
    doan(doc, "Ba khối Conv 3 × 3 (64, 128, 256 bộ lọc, padding same, ReLU) + MaxPool 2 × 2 + Dropout 0.2, sau đó Flatten → Dense 512 → Dense 512 → Dense 10 (softmax), Dropout 0.2 sau mỗi lớp Dense ẩn. SGD lr = 0.01, batch 128, 30 epoch. Notebook còn lấy đặc trưng tầng ẩn để vẽ PCA.")
    doc.add_heading("b) Bản PyTorch", level=2)
    ma_nguon(doc, n2_mnist_cnn, "khoi_conv", "MnistCNN")
    kq = doc_kq("n2_mnist_cnn")
    doc.add_heading("c) Kết quả", level=2)
    bang_so_sanh(doc, [
        ["Số tham số", "1.817.610", nguyen(kq.get("so_tham_so"))],
        ["Số epoch", "30", nguyen(lay(kq, "lich_su", "so_epoch"))],
        ["Thời gian huấn luyện (phút)", "3.3867", tp(lay(kq, "lich_su", "thoi_gian_phut"))],
        ["Test loss", "0.0339", tp(lay(kq, "test", "loss"))],
        ["Test accuracy", "0.9884", tp(lay(kq, "test", "acc"))],
    ])
    hinh_kq(doc, "n2_mnist_cnn", "lich_su.png", "Loss và accuracy theo epoch, CNN trên MNIST")
    hinh_kq(doc, "n2_mnist_cnn", "pca.png", "Chiếu PCA 2 chiều của ảnh gốc và đặc trưng tầng ẩn")
    hinh_kq(doc, "n2_mnist_cnn", "du_doan.png", "Một số ảnh kiểm tra và nhãn dự đoán")


def viet_gioi_tinh(doc):
    mo_dau(doc, 7, "CNN NHẬN DẠNG GIỚI TÍNH", "2. CNN + MLP/2_Human_Gender_CNN.ipynb", "n2_gioi_tinh_cnn.py")
    doc.add_heading("a) Nội dung bản gốc", level=2)
    doan(doc, "Ảnh khuôn mặt xám 64 × 64 từ tập WIKI (11 938 ảnh train, 5 968 ảnh kiểm tra, file .npy có sẵn, xoay 270°). Năm khối Conv 3 × 3 kiểu VGG (16-16, 32×3, 64×3, 128×3, 256×3 bộ lọc) + MaxPool + Dropout 0.2, rồi Dense 1024 → Dense 1024 → Dense 2 (softmax). Adam lr = 1e-4, batch 128, 30 epoch.")
    doc.add_heading("b) Bản PyTorch", level=2)
    ma_nguon(doc, n2_gioi_tinh_cnn, "GioiTinhCNN")
    kq = doc_kq("n2_gioi_tinh_cnn")
    doc.add_heading("c) Kết quả", level=2)
    bang_so_sanh(doc, [
        ["Số tham số", "4.063.570", nguyen(kq.get("so_tham_so"))],
        ["Số epoch", "30", nguyen(lay(kq, "lich_su", "so_epoch"))],
        ["Thời gian huấn luyện (phút)", "2.9352", tp(lay(kq, "lich_su", "thoi_gian_phut"))],
        ["Test loss", "0.4602", tp(lay(kq, "test", "loss"))],
        ["Test accuracy", "0.8264", tp(lay(kq, "test", "acc"))],
    ])
    hinh_kq(doc, "n2_gioi_tinh_cnn", "lich_su.png", "Loss và accuracy theo epoch, CNN nhận dạng giới tính")
    hinh_kq(doc, "n2_gioi_tinh_cnn", "du_doan.png", "Một số ảnh kiểm tra và giới tính dự đoán")


def viet_cam_xuc(doc):
    mo_dau(doc, 8, "CNN NHẬN DẠNG CẢM XÚC KHUÔN MẶT", "2. CNN + MLP/3_Emotion_Reg_CNN.ipynb", "n2_cam_xuc_cnn.py")
    doc.add_heading("a) Nội dung bản gốc", level=2)
    doan(doc, "Tập FER2013, ảnh xám 48 × 48, 7 cảm xúc (angry, disgust, fear, happy, sad, surprise, neutral), dùng phần Training làm tập huấn luyện và PublicTest làm tập kiểm tra; điểm ảnh giữ nguyên 0 đến 255. Kiến trúc: Conv 64 (same) → Conv 64 (valid) → MaxPool → Dropout 0.25, Conv 128 (same) → Conv 128 (valid) → Conv 218 (same) → Conv 218 (valid) → MaxPool → Dropout 0.25, Flatten → Dense 1024 → Dropout 0.5 → Dense 7 (softmax). Adam lr = 1e-4, batch 128, 15 epoch.")
    doc.add_heading("b) Bản PyTorch", level=2)
    doan(doc, "File fer2013_training_onehot.csv và fer2013_publictest_onehot.csv của notebook không còn tải được từ Google Drive; bản chuyển dựng lại đúng hai tập này từ file fer2013.csv công khai (Kaggle deadskull7/fer2013) theo cột Usage, cùng thứ tự nhãn.")
    ma_nguon(doc, n2_cam_xuc_cnn, "conv", "CamXucCNN")
    kq = doc_kq("n2_cam_xuc_cnn")
    doc.add_heading("c) Kết quả", level=2)
    bang_so_sanh(doc, [
        ["Số tham số", "19.028.287", nguyen(kq.get("so_tham_so"))],
        ["Số ảnh train / test", "28 709 / 3 589", f"{nguyen(kq.get('so_train'))} / {nguyen(kq.get('so_test'))}"],
        ["Số epoch", "15", nguyen(lay(kq, "lich_su", "so_epoch"))],
        ["Thời gian huấn luyện (phút)", "6.1120", tp(lay(kq, "lich_su", "thoi_gian_phut"))],
        ["Test loss", "1.4070", tp(lay(kq, "test", "loss"))],
        ["Test accuracy", "0.5954", tp(lay(kq, "test", "acc"))],
    ])
    hinh_kq(doc, "n2_cam_xuc_cnn", "lich_su.png", "Loss và accuracy theo epoch, CNN nhận dạng cảm xúc")
    hinh_kq(doc, "n2_cam_xuc_cnn", "du_doan.png", "Một số ảnh kiểm tra và cảm xúc dự đoán")
    ma_tran_nham_lan_bang(doc, kq.get("ma_tran_nham_lan"))


def ma_tran_nham_lan_bang(doc, M):
    if not M:
        return
    nhan = ["angry", "disgust", "fear", "happy", "sad", "surprise", "neutral"]
    doan(doc, "Ma trận nhầm lẫn trên tập kiểm tra (hàng: nhãn thật, cột: nhãn dự đoán):")
    bang(doc, ["Thật \\ Dự đoán"] + nhan, [[nhan[i]] + [str(v) for v in hang] for i, hang in enumerate(M)], chu_nho=True)


def viet_cnn_lstm(doc):
    mo_dau(doc, 9, "CNN + LSTM TÍNH TỔNG CHUỖI CHỮ SỐ", "3. CNN + LSTM/MNIST_CNN_LSTM.ipynb", "n3_mnist_cnn_lstm.py")
    doc.add_heading("a) Nội dung bản gốc", level=2)
    doan(doc, "Mỗi mẫu là chuỗi 8 khung ảnh MNIST: chọn ngẫu nhiên k ∈ {1, ..., 8} ảnh đặt ở đầu chuỗi, các khung còn lại bằng 0; nhãn là tổng các chữ số (seed NumPy 2018). Mạng: TimeDistributed (Conv 64, 128, 256 + MaxPool + Dropout 0.2) → Flatten 2304 → LSTM 128 (trả về chuỗi) → LSTM 128 → Dropout 0.22 → Dense 1. Hàm mất mát MAE, SGD lr = 0.01, batch 128, 30 epoch.")
    doc.add_heading("b) Bản PyTorch", level=2)
    doan(doc, "TimeDistributed được thay bằng việc gộp trục batch và trục thời gian (N·T ảnh) trước khi qua CNN rồi tách lại. Bản gốc tạo sẵn mảng 60 000 × 8 × 28 × 28 (khoảng 3 GB float64); bản chuyển chỉ lưu chỉ số ảnh của mỗi chuỗi (cùng seed, cùng thứ tự gọi np.random nên trùng dữ liệu) và ghép chuỗi trực tiếp trên GPU theo từng batch.")
    ma_nguon(doc, n3_mnist_cnn_lstm, "tao_chuoi", "TimeDistributedCNN", "MnistCNNLSTM")
    kq = doc_kq("n3_mnist_cnn_lstm")
    doc.add_heading("c) Kết quả", level=2)
    bang_so_sanh(doc, [
        ["Số tham số", "1.747.073", nguyen(kq.get("so_tham_so"))],
        ["Số epoch", "30", nguyen(lay(kq, "lich_su", "so_epoch")) if lay(kq, "lich_su", "so_epoch") else nguyen(len(lay(kq, "lich_su", "loss") or []) or None)],
        ["Thời gian huấn luyện (phút)", "26.6267", tp(lay(kq, "lich_su", "thoi_gian_phut"))],
        ["MAE trên tập kiểm tra", "0.6502", tp(kq.get("test_mae"))],
        ["MAE nếu luôn đoán tổng trung bình", "", tp(kq.get("mae_doan_trung_binh"))],
    ])
    doan(doc, "Số tham số lệch 1 024 = 2 lớp LSTM × 4 cổng × 128 vì PyTorch có thêm vector bias_hh; mạng vẫn tương đương (hai bias cộng lại thành một).")
    hinh_kq(doc, "n3_mnist_cnn_lstm", "lich_su.png", "MAE train và test theo epoch, CNN + LSTM", 12)
    hinh_kq(doc, "n3_mnist_cnn_lstm", "vi_du.png", "Ví dụ chuỗi kiểm tra: tổng thật và tổng ước lượng")


def viet_gioi_tinh_tien_ich(doc):
    mo_dau(doc, 10, "TIỆN ÍCH HUẤN LUYỆN (CALLBACK)", "4. Training Utilities/2_Human_Gender_CNN.ipynb", "n4_gioi_tinh_tien_ich.py")
    doc.add_heading("a) Nội dung bản gốc", level=2)
    doan(doc, "Cùng mạng nhận dạng giới tính ở Bài 7 với Adam lr = 1e-3, epochs = 100 000 và bốn callback: ModelCheckpoint lưu mô hình khi val_loss giảm (tên file chứa epoch, loss, acc, val_loss, val_acc), EarlyStopping theo val_loss với patience 5, ReduceLROnPlateau factor 0.1, patience 5, min_lr 1e-4, và TensorBoard ghi nhật ký.")
    doc.add_heading("b) Bản PyTorch", level=2)
    doan(doc, "PyTorch không có callback dựng sẵn trong vòng fit, nên mỗi callback được viết thành một lớp nhỏ và gọi ở cuối mỗi epoch trong huan_luyen; TensorBoard dùng torch.utils.tensorboard.SummaryWriter.")
    ma_nguon(doc, tien_ich, "DungSom", "GiamLRKhiChung", "LuuTotNhat")
    kq = doc_kq("n4_gioi_tinh_tien_ich")
    doc.add_heading("c) Kết quả", level=2)
    bang_so_sanh(doc, [
        ["Số epoch đến khi dừng sớm", "32", nguyen(lay(kq, "lich_su", "so_epoch"))],
        ["Thời gian huấn luyện (phút)", "3.1879", tp(lay(kq, "lich_su", "thoi_gian_phut"))],
        ["Test loss (epoch cuối)", "0.3237", tp(lay(kq, "test_epoch_cuoi", "loss"))],
        ["Test accuracy (epoch cuối)", "0.8773", tp(lay(kq, "test_epoch_cuoi", "acc"))],
        ["Test accuracy (checkpoint tốt nhất)", "", tp(lay(kq, "test_tot_nhat", "acc"))],
    ])
    if kq:
        lr = kq["lich_su"]["lr"]
        moc = [f"epoch {i + 1}: {lr[i]:g}" for i in range(len(lr)) if i == 0 or lr[i] != lr[i - 1]]
        doan(doc, f"Learning rate theo ReduceLROnPlateau: {'; '.join(moc)}. Checkpoint tốt nhất: {kq['checkpoint']} (định dạng epoch-loss-acc-val_loss-val_acc như Keras); tổng cộng {len(kq['cac_checkpoint'])} lần lưu.")
    hinh_kq(doc, "n4_gioi_tinh_tien_ich", "lich_su.png", "Loss và accuracy theo epoch khi dùng callback")


def viet_tang_cuong(doc):
    mo_dau(doc, 11, "TĂNG CƯỜNG DỮ LIỆU VÀ DỪNG SỚM", "4. Training Utilities/3_Emotion_Reg_CNN.ipynb", "n4_cam_xuc_tang_cuong.py")
    doc.add_heading("a) Nội dung bản gốc", level=2)
    doan(doc, "Cùng mạng nhận dạng cảm xúc ở Bài 8, huấn luyện bằng ImageDataGenerator(rotation_range = 45, width_shift_range = 0.2, height_shift_range = 0.2, horizontal_flip = True) với fit_generator, tối đa 100 epoch, EarlyStopping theo val_loss patience 5.")
    doc.add_heading("b) Bản PyTorch", level=2)
    doan(doc, "Phép biến đổi được dựng thành ma trận affine ngẫu nhiên cho từng ảnh (góc xoay đều trong ±45°, tịnh tiến đều trong ±20% kích thước, lật ngang xác suất 0.5) rồi áp bằng F.affine_grid và F.grid_sample ngay trên GPU; padding_mode = 'border' tương ứng fill_mode = 'nearest' của Keras.")
    ma_nguon(doc, tien_ich, "tang_cuong_keras")
    hinh_kq(doc, "n4_cam_xuc_tang_cuong", "tang_cuong.png", "Ảnh gốc (hàng đầu) và các biến thể sau tăng cường", 14)
    kq = doc_kq("n4_cam_xuc_tang_cuong")
    doc.add_heading("c) Kết quả", level=2)
    goc = doc_kq("n2_cam_xuc_cnn")
    bang_so_sanh(doc, [
        ["Số epoch đến khi dừng sớm", "57", nguyen(lay(kq, "lich_su", "so_epoch"))],
        ["Thời gian huấn luyện (phút)", "22.7489", tp(lay(kq, "lich_su", "thoi_gian_phut"))],
        ["Test loss", "1.0158", tp(lay(kq, "test", "loss"))],
        ["Test accuracy", "0.6163", tp(lay(kq, "test", "acc"))],
        ["Chênh lệch accuracy so với không tăng cường", "+0.0209", tp(lay(kq, "test", "acc") - lay(goc, "test", "acc")) if lay(kq, "test", "acc") is not None and lay(goc, "test", "acc") is not None else "chưa có"],
    ])
    hinh_kq(doc, "n4_cam_xuc_tang_cuong", "lich_su.png", "Loss và accuracy theo epoch khi có tăng cường dữ liệu")
    ma_tran_nham_lan_bang(doc, kq.get("ma_tran_nham_lan"))


def viet_segnet(doc):
    mo_dau(doc, 12, "SEGNET PHÂN ĐOẠN BÀN TAY", "5. Others/1_segnet.ipynb", "n5_segnet.py")
    doc.add_heading("a) Nội dung bản gốc", level=2)
    doan(doc, "Ảnh độ sâu bàn tay (Kinect) đổi kích thước 96 × 96 bằng nội suy gần nhất; nhãn xám được mã hóa thành 7 lớp: lòng bàn tay (255), 5 ngón (43, 85, 128, 170, 212) và nền (0). Bộ mã hóa kiểu VGG16 (13 lớp Conv 3 × 3 + BatchNormalization + ReLU, 5 lần MaxPool) và bộ giải mã đối xứng dùng UpSampling2D, cuối cùng Conv 1 × 1 ra 7 kênh + BatchNormalization, Reshape, softmax theo từng điểm ảnh. Adam lr = 1e-4, batch 8, 15 epoch.")
    doc.add_heading("b) Bản PyTorch", level=2)
    doan(doc, "Kiến trúc khai báo bằng danh sách số bộ lọc từng khối. Reshape + Permute + softmax + categorical cross-entropy trên (N, 9216, 7) được thay bằng nn.CrossEntropyLoss trực tiếp trên tensor (N, 7, 96, 96) với nhãn chỉ số lớp (N, 96, 96); accuracy là tỉ lệ điểm ảnh đúng. Resize của scikit-image (order = 0) thay bằng Image.NEAREST của Pillow.")
    ma_nguon(doc, n5_segnet, "conv_bn_relu", "SegNet")
    kq = doc_kq("n5_segnet")
    doc.add_heading("c) Kết quả", level=2)
    bang_so_sanh(doc, [
        ["Số tham số", "29.458.211 (gồm 15 886 thống kê BN)", nguyen(kq.get("so_tham_so"))],
        ["Số ảnh train / test", "", f"{nguyen(lay(kq, 'so_mau', 'train'))} / {nguyen(lay(kq, 'so_mau', 'test'))}"],
        ["Thời gian huấn luyện (phút)", "12.5004", tp(lay(kq, "lich_su", "thoi_gian_phut"))],
        ["Test loss", "0.6860", tp(kq.get("test_loss"))],
        ["Test accuracy (theo điểm ảnh)", "0.7732", tp(kq.get("test_acc"))],
    ])
    doan(doc, "Số tham số huấn luyện được bằng nhau (29 442 325); Keras đếm thêm 2 × 7 943 = 15 886 giá trị mean, variance của 13 + 13 + 1 lớp BatchNormalization.")
    if kq.get("iou"):
        bang(doc, ["Lớp"] + kq["ten_lop"], [["IoU"] + [tp(v, 3) for v in kq["iou"]], ["Tỉ lệ điểm ảnh (train)"] + [pt(v) for v in kq["tan_suat_lop_train"]]], chu_nho=True)
        doan(doc, "Nền chiếm phần lớn điểm ảnh nên accuracy theo điểm ảnh cao hơn chất lượng phân đoạn từng ngón; IoU từng lớp phản ánh rõ hơn.")
    hinh_kq(doc, "n5_segnet", "lich_su.png", "Loss và accuracy theo epoch, SegNet")
    hinh_kq(doc, "n5_segnet", "du_doan.png", "Ảnh độ sâu, nhãn thật và kết quả phân đoạn (màu theo class_to_rgb)", 12)


def viet_phat_hien_xe(doc):
    mo_dau(doc, 13, "PHÁT HIỆN XE BẰNG MẠNG TÍCH CHẬP HOÀN TOÀN", "5. Others/2_obj_detection.ipynb", "n5_phat_hien_xe.py")
    doc.add_heading("a) Nội dung bản gốc", level=2)
    doan(doc, "Ảnh 64 × 64 có xe (nhãn 1) và không có xe (nhãn −1), chia 70/30. Mạng tích chập hoàn toàn: Lambda x/127.5 − 1 → Conv 10 → Conv 10 → MaxPool 8 × 8 → Dropout 0.25 → Conv 128 (8 × 8, đóng vai lớp Dense) → Dropout 0.5 → Conv 1 (1 × 1, tanh); Flatten khi huấn luyện. Hàm mất mát MSE, Adam mặc định, batch 128, 5 epoch. Sau đó nạp trọng số vào cùng mạng nhưng đầu vào kích thước tùy ý để tạo bản đồ nhiệt trên ảnh 1280 × 720, ngưỡng 0.99, mỗi điểm nhiệt ứng với cửa sổ 64 × 64 bước 8.")
    doc.add_heading("b) Bản PyTorch", level=2)
    doan(doc, "Vì mạng không có lớp Linear, cùng state_dict dùng được cho cả ảnh 64 × 64 (đầu ra 1 × 1) và ảnh lớn (đầu ra bản đồ nhiệt). Với loss MSE và đầu ra 1 chiều, metric 'accuracy' của Keras là binary accuracy: round(dự đoán) = nhãn; bản chuyển tính đúng công thức này và thêm độ chính xác theo dấu (sign) phù hợp nhãn ±1.")
    ma_nguon(doc, n5_phat_hien_xe, "GetConv", "locate")
    kq = doc_kq("n5_phat_hien_xe")
    doc.add_heading("c) Kết quả", level=2)
    bang_so_sanh(doc, [
        ["Số tham số", "83.367", nguyen(kq.get("so_tham_so"))],
        ["Số ảnh train / test", "12 432 / 5 328", f"{nguyen(lay(kq, 'so_mau', 'train'))} / {nguyen(lay(kq, 'so_mau', 'test'))}"],
        ["Test loss (MSE)", "0.0642", tp(kq.get("test_loss"))],
        ["Test accuracy (cách tính của Keras)", "0.9523", tp(kq.get("test_acc_keras"))],
        ["Test accuracy theo dấu", "", tp(kq.get("test_acc_dau"))],
        ["Thời gian huấn luyện (phút)", "", tp(lay(kq, "lich_su", "thoi_gian_phut"))],
    ])
    if kq:
        doan(doc, f"Bản đồ nhiệt trên test.jpg có kích thước {kq['heatmap_shape'][0]} × {kq['heatmap_shape'][1]}, {kq['so_vi_tri']} vị trí vượt ngưỡng 0.99 được vẽ khung.")
    hinh_kq(doc, "n5_phat_hien_xe", "phat_hien.png", "Bản đồ nhiệt, vùng có xe và khung phát hiện trên test.jpg", 13)


def viet_tong_hop(doc):
    doc.add_page_break()
    doc.add_heading("BÀI 14. TỔNG HỢP VÀ NHẬN XÉT", level=1)
    doc.add_heading("a) Bảng tổng hợp kết quả", level=2)
    cac_dong = []
    for ten, nb, chi_so, keras, ham in (
        ("n1_mnist_mlp", "MNIST MLP", "accuracy", "0.9648", lambda k: lay(k, "test", "acc")),
        ("n2_mnist_cnn", "MNIST CNN", "accuracy", "0.9884", lambda k: lay(k, "test", "acc")),
        ("n2_gioi_tinh_cnn", "Giới tính CNN", "accuracy", "0.8264", lambda k: lay(k, "test", "acc")),
        ("n2_cam_xuc_cnn", "Cảm xúc CNN", "accuracy", "0.5954", lambda k: lay(k, "test", "acc")),
        ("n3_mnist_cnn_lstm", "CNN + LSTM", "MAE", "0.6502", lambda k: k.get("test_mae")),
        ("n4_gioi_tinh_tien_ich", "Giới tính + callback", "accuracy", "0.8773", lambda k: lay(k, "test_epoch_cuoi", "acc")),
        ("n4_cam_xuc_tang_cuong", "Cảm xúc + tăng cường", "accuracy", "0.6163", lambda k: lay(k, "test", "acc")),
        ("n5_segnet", "SegNet", "pixel accuracy", "0.7732", lambda k: k.get("test_acc")),
        ("n5_phat_hien_xe", "Phát hiện xe", "accuracy", "0.9523", lambda k: k.get("test_acc_keras")),
    ):
        k = doc_kq(ten)
        cac_dong.append([nb, chi_so, keras, tp(ham(k)) if k else "chưa có", tp(lay(k, "lich_su", "thoi_gian_phut"), 2) if k else "chưa có"])
    bang(doc, ["Bài", "Chỉ số test", "Keras", "PyTorch", "Phút (T4)"], cac_dong, do_rong=[4.2, 3.3, 2.5, 2.5, 2.5])
    doc.add_heading("b) Nhận xét", level=2)
    gach(doc, [
        "Mọi kiến trúc được chuyển đúng: số tham số huấn luyện được trùng Keras ở tất cả các bài; hai chỗ lệch tổng số tham số (SegNet, CNN + LSTM) đã giải thích ở trên.",
        "Kết quả PyTorch xấp xỉ bản Keras; chênh lệch nhỏ đến từ khởi tạo ngẫu nhiên khác nhau, cách chia dữ liệu ngẫu nhiên (Iris, phát hiện xe) và thứ tự xáo trộn batch. Kết luận định tính của từng notebook giữ nguyên (tăng cường dữ liệu cải thiện nhận dạng cảm xúc, callback giúp dừng sớm và giảm learning rate đúng lúc).",
        "Khác biệt lập trình chính: PyTorch yêu cầu tự viết vòng huấn luyện, tự chuyển chế độ train/eval, đặt dữ liệu theo NCHW và dùng logits với CrossEntropyLoss thay cho softmax + categorical cross-entropy. Đổi lại, mã rõ ràng hơn ở các chỗ Keras làm ngầm (TimeDistributed, Reshape/Permute của SegNet, mạng tích chập hoàn toàn dùng lại trọng số).",
        "Các tiện ích Keras dựng sẵn (callback, ImageDataGenerator, summary) được viết lại thành hàm và lớp ngắn trong tien_ich.py, dùng chung cho mọi bài.",
    ])


def phu_luc(doc):
    doc.add_page_break()
    doc.add_heading("PHỤ LỤC. MÃ NGUỒN", level=1)
    doan(doc, f"Toàn bộ mã nguồn nằm trong thư mục {THU_MUC.name} trên nhánh {NHANH} của kho: {REPO}")
    bang(doc, ["File", "Nội dung"], [
        ["tien_ich.py", "Tham số dòng lệnh, khởi tạo kiểu Keras, tóm tắt mô hình, vòng huấn luyện, callback, tăng cường dữ liệu, vẽ hình"],
        ["du_lieu.py", "Nạp MNIST, WIKI, FER2013, ảnh bàn tay, ảnh xe; dữ liệu giả khi chạy thử"],
        ["n0_bat_dau.py, n0_colab.py", "Bài 2: kiểm tra thư viện, GPU, môi trường"],
        ["n0_iris_bayes.py", "Bài 3: quyết định Bayes trên Iris"],
        ["n1_xap_xi_ham_mlp.py", "Bài 4: xấp xỉ hàm Gauss bằng MLP"],
        ["n1_mnist_mlp.py", "Bài 5: MLP trên MNIST"],
        ["n2_mnist_cnn.py", "Bài 6: CNN trên MNIST"],
        ["n2_gioi_tinh_cnn.py", "Bài 7: CNN nhận dạng giới tính"],
        ["n2_cam_xuc_cnn.py", "Bài 8: CNN nhận dạng cảm xúc"],
        ["n3_mnist_cnn_lstm.py", "Bài 9: CNN + LSTM tính tổng chuỗi chữ số"],
        ["n4_gioi_tinh_tien_ich.py", "Bài 10: callback huấn luyện"],
        ["n4_cam_xuc_tang_cuong.py", "Bài 11: tăng cường dữ liệu và dừng sớm"],
        ["n5_segnet.py", "Bài 12: SegNet phân đoạn bàn tay"],
        ["n5_phat_hien_xe.py", "Bài 13: phát hiện xe"],
        ["kaggle/chay/", "Kernel Kaggle: tải dữ liệu, chạy lần lượt mọi file trên GPU"],
        ["ket_qua/", "Kết quả đã chạy: ket_qua.json, hình, nhật ký từng bài"],
        ["tao_bao_cao.py", "Sinh file báo cáo Word này"],
    ], do_rong=[5.0, 11.0])
    doan(doc, "Cách chạy (mỗi file chạy độc lập; --nhanh chạy thử bằng dữ liệu giả trên CPU):")
    khoi_code(doc, "pip install -r requirements.txt\npython n2_mnist_cnn.py --du_lieu data --ra ket_qua\npython n5_segnet.py --nhanh\npython tao_bao_cao.py")


def main():
    doc = Document()
    cai_dat_tai_lieu(doc)
    them_so_trang(doc)
    trang_bia(doc)
    muc_luc(doc)
    for viet in (viet_tong_quan, viet_bat_dau, viet_iris, viet_xap_xi, viet_mnist_mlp, viet_mnist_cnn, viet_gioi_tinh, viet_cam_xuc,
                 viet_cnn_lstm, viet_gioi_tinh_tien_ich, viet_tang_cuong, viet_segnet, viet_phat_hien_xe, viet_tong_hop):
        viet(doc)
    phu_luc(doc)
    duong_dan = THU_MUC.parent.parent / TEN_FILE
    doc.save(duong_dan)
    print("Da tao:", duong_dan.name)


if __name__ == "__main__":
    main()
