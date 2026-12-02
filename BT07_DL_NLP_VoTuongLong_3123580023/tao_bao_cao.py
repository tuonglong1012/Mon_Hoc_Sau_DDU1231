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

import p1_bai1_tf_idf as b1
import p1_bai2_auto_encoder as b2
import p2_bai3_tu_ngu_canh as b3
import p2_bai4_skip_gram as b4
import p2_bai5_cbow as b5
from dung_chung import KHO_P2, TU_VUNG_P2, one_hot

HO_TEN = "Võ Tường Long"
GIANG_VIEN = "Đỗ Như Tài"
MA_SV = "3123580023"
TEN_FILE = "BT07_DL_NLP_VoTuongLong_3123580023.docx"
NHANH = "BT07_DL_NLP"
REPO = f"https://github.com/tuonglong1012/Mon_Hoc_Sau_DDU1231/tree/{NHANH}"
THU_MUC = Path(__file__).resolve().parent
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
    dong_bia(doc, "BÁO CÁO BÀI TẬP 07", 20, sau=8)
    dong_bia(doc, "HỌC SÂU CHO XỬ LÝ", 24, mau=MAU_TIEU_DE)
    dong_bia(doc, "NGÔN NGỮ TỰ NHIÊN", 24, mau=MAU_TIEU_DE, sau=6)
    dong_bia(doc, "(Deep Learning for NLP)", 14, dam=False, nghieng=True, sau=80)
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


def so(x, n=4):
    s = f"{float(x):.{n}f}"
    if float(s) == 0:
        s = s.lstrip("-")
    return s.replace("-", "−")


def vec(v, n=4):
    return "[" + ", ".join(so(x, n) for x in np.ravel(v)) + "]ᵀ"


def ma_tran(doc, ten, M, n=4, nhan_hang=None):
    M = np.atleast_2d(M)
    if M.shape[1] == 1:
        return cong_thuc(doc, f"{ten} = {vec(M, n)}")
    co_nhan = nhan_hang is not None
    t = doc.add_table(rows=M.shape[0], cols=M.shape[1] + 1 + co_nhan)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    do_rong = [2.8] + [2.3] * co_nhan + [min(2.0, (16 - 2.8 - 2.3 * co_nhan) / M.shape[1])] * M.shape[1]
    o_ten = t.cell(0, 0).merge(t.cell(M.shape[0] - 1, 0)) if M.shape[0] > 1 else t.cell(0, 0)
    o_ten.text = ""
    r = o_ten.paragraphs[0].add_run(ten)
    r.bold = True
    r.font.size = Pt(11)
    o_ten.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i in range(M.shape[0]):
        if co_nhan:
            o = t.cell(i, 1)
            o.text = ""
            rr = o.paragraphs[0].add_run(nhan_hang[i])
            rr.italic = True
            rr.font.size = Pt(10)
            o.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for j in range(M.shape[1]):
            o = t.cell(i, j + 1 + co_nhan)
            o.text = ""
            rr = o.paragraphs[0].add_run(so(M[i, j], n))
            rr.font.size = Pt(10.5)
            o.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, dong in enumerate(t.rows):
        tr_pr = dong._tr.get_or_add_trPr()
        tr_pr.append(OxmlElement("w:cantSplit"))
        for j, w in enumerate(do_rong):
            dong.cells[j].width = Cm(w)
            for p in dong.cells[j].paragraphs:
                p.paragraph_format.keep_with_next = i < M.shape[0] - 1
                p.paragraph_format.space_after = Pt(0)
    doc.add_paragraph()
    return t


def ds(cac_tu):
    return "[" + ", ".join(cac_tu) + "]"


def oh(v):
    return "[" + ", ".join(str(int(x)) for x in v) + "]"


def viet_bai1(doc):
    doc.add_heading("PHẦN I – BÀI 1. BIỂU DIỄN VĂN BẢN BẰNG TF-IDF", level=1).paragraph_format.page_break_before = True
    tv = b1.TU_VUNG
    doan(doc, f"Tập từ vựng có |V| = {len(tv)} từ, giữ đúng thứ tự đề cho: V = {{{', '.join(tv)}}}. Tập tài liệu D = {{D1, D2, D3}}, |D| = {len(b1.KHO)}. Mỗi tài liệu sau khi tách từ (chữ thường, “bún cá” ghép thành một từ):")
    bang(doc, ["Tài liệu", "Câu gốc", "Sau khi tách từ"], [[ten, f"“{b1.CAU_GOC[ten]}”", ds(cau)] for ten, cau in b1.KHO.items()])

    doc.add_heading("a) Bước 1 – Tần suất f(t, d) và tần suất lớn nhất", level=2)
    f = b1.tan_so()
    bang(doc, ["d"] + tv + ["max f(w, d)"], [[ten] + [int(v) for v in f[i]] + [int(f[i].max())] for i, ten in enumerate(b1.KHO)], chu_nho=True)
    doan(doc, "Mỗi từ xuất hiện tối đa một lần trong mỗi tài liệu nên max f(w, d) = 1 với cả ba tài liệu.")

    doc.add_heading("b) Bước 2 – Tính TF", level=2)
    cong_thuc(doc, "TF(t, d) = f(t, d) / max_{w∈d} f(w, d)")
    doan(doc, "Ví dụ: TF(hay, D1) = 1/1 = 1; TF(hay, D2) = 0/1 = 0. Ma trận TF:")
    tf = b1.tinh_tf()
    bang(doc, ["TF"] + tv, [[ten] + [so(v, 0) for v in tf[i]] for i, ten in enumerate(b1.KHO)], chu_nho=True)

    doc.add_heading("c) Bước 3 – Tính IDF", level=2)
    cong_thuc(doc, "IDF(t, D) = log( |D| / |{d ∈ D : t ∈ d}| ),   |D| = 3")
    doan(doc, "Đề không ghi cơ số logarit; bài làm dùng log cơ số 10. Nếu dùng ln, mọi giá trị IDF và TF-IDF nhân thêm hằng số ln 10 ≈ 2.3026, thứ tự và độ tương đồng cosine giữa các tài liệu không đổi.")
    df = b1.so_tai_lieu_chua()
    idf = b1.tinh_idf()
    idf_ln = b1.tinh_idf(np.log)
    bang(doc, ["Từ t", "Tài liệu chứa t", "df(t)", "|D| / df(t)", "IDF = log₁₀(|D|/df)", "(ln)"], [[t, ", ".join(ten for i, ten in enumerate(b1.KHO) if f[i, j] > 0), int(df[j]), f"3/{int(df[j])} = {so(3 / df[j])}", so(idf[j]), so(idf_ln[j])] for j, t in enumerate(tv)], chu_nho=True)
    doan(doc, "“mình” và “ăn” có mặt trong cả ba tài liệu nên IDF = log 1 = 0: chúng không giúp phân biệt tài liệu. Các từ chỉ xuất hiện trong một tài liệu (hay, bún_cá, phở, sáng) có IDF lớn nhất log 3 = 0.4771.")

    doc.add_heading("d) Bước 4 – Ma trận TF-IDF", level=2)
    cong_thuc(doc, "TF-IDF(t, d, D) = TF(t, d) × IDF(t, D)")
    doan(doc, "Ví dụ: TF-IDF(đi, D1) = 1 × 0.1761 = 0.1761; TF-IDF(mình, D1) = 1 × 0 = 0; TF-IDF(phở, D1) = 0 × 0.4771 = 0.")
    M = b1.tinh_tf_idf()
    bang(doc, ["TF-IDF"] + tv, [[ten] + [so(v) for v in M[i]] for i, ten in enumerate(b1.KHO)], chu_nho=True)
    doan(doc, "Vector hóa ba tài liệu (theo thứ tự từ trong V):")
    for i, ten in enumerate(b1.KHO):
        cong_thuc(doc, f"v({ten}) = [{', '.join(so(v) for v in M[i])}]")
    hinh(doc, b1.ve_tf_idf(), "Ma trận TF-IDF của ba tài liệu")
    cs = b1.cosine(M)
    doan(doc, f"Nhận xét: độ tương đồng cosine giữa các vector là cos(D1, D2) = {so(cs[0, 1])}, cos(D2, D3) = {so(cs[1, 2])}, cos(D1, D3) = {so(cs[0, 2])}. D1 và D3 không có từ chung nào có IDF > 0 (từ chung chỉ là “mình”, “ăn”) nên cosine bằng 0; D2 gần D3 nhất vì chung từ “nha”.")


def viet_bai2(doc):
    doc.add_heading("PHẦN I – BÀI 2. TÍNH TOÁN ĐẦU RA CỦA AUTO-ENCODER", level=1)
    tv = b1.TU_VUNG
    kq = b2.tinh_toan()
    doan(doc, "Mô hình: tầng dữ kiện 8 nơ-ron (x₁…x₈) → tầng ẩn 4 nơ-ron (h₁…h₄) → tầng kết quả 8 nơ-ron (ŷ₁…ŷ₈). Đề chỉ cho hai ma trận, không cho bias và hàm kích hoạt, nên tính theo mô hình tuyến tính, x là vector hàng:")
    cong_thuc(doc, "h = x·W_E   (1 × 8)·(8 × 4) = (1 × 4),        ŷ = h·W_D   (1 × 4)·(4 × 8) = (1 × 8)")

    doc.add_heading("a) Vector one-hot của từ “phở”", level=2)
    i = tv.index(b2.TU_VAO)
    doan(doc, f"Theo thứ tự từ điển V, “phở” là từ thứ {i + 1}. Vector one-hot có 8 phần tử, bằng 1 tại vị trí {i + 1}, còn lại bằng 0:")
    bang(doc, ["Vị trí"] + [str(k + 1) for k in range(len(tv))], [["Từ"] + tv, ["x"] + [int(v) for v in kq["x"]]], chu_nho=True)
    cong_thuc(doc, f"x = {oh(kq['x'])}")

    doc.add_heading("b) Vector biểu diễn ở tầng ẩn (Encoded Vector)", level=2)
    ma_tran(doc, "W_E (8 × 4)", b2.W_E, 1, tv)
    doan(doc, f"Mỗi phần tử hⱼ = Σᵢ xᵢ·W_E[i, j]. Vì chỉ x₆ = 1 nên hⱼ = W_E[6, j]: phép nhân one-hot với W_E chọn đúng hàng 6 (hàng của “phở”).")
    for j in range(4):
        cong_thuc(doc, f"h{chr(0x2081 + j)} = " + " + ".join(f"{int(kq['x'][k])}·{so(b2.W_E[k, j], 1)}" for k in range(len(tv))) + f" = {so(kq['h'][j], 1)}")
    cong_thuc(doc, f"h = x·W_E = [{', '.join(so(v, 1) for v in kq['h'])}]")

    doc.add_heading("c) Vector tái tạo ở tầng đầu ra (Reconstructed Vector)", level=2)
    ma_tran(doc, "W_D (4 × 8)", b2.W_D, 1, [f"h{chr(0x2081 + j)}" for j in range(4)])
    doan(doc, "ŷⱼ = Σₖ hₖ·W_D[k, j] = 0.5·W_D[1, j] + 0.1·W_D[2, j] + 0.1·W_D[3, j] + 0.3·W_D[4, j]:")
    h = kq["h"]
    bang(doc, ["j", "Từ", "ŷⱼ = h₁W_D[1,j] + h₂W_D[2,j] + h₃W_D[3,j] + h₄W_D[4,j]", "ŷⱼ"], [[j + 1, tv[j], " + ".join(f"{so(h[k], 1)}·{so(b2.W_D[k, j], 1)}" for k in range(4)) + " = " + " + ".join(so(h[k] * b2.W_D[k, j], 2) for k in range(4)), so(kq["y"][j], 2)] for j in range(len(tv))], do_rong=[0.8, 1.8, 10.4, 1.6], chu_nho=True)
    cong_thuc(doc, f"ŷ = h·W_D = [{', '.join(so(v, 2) for v in kq['y'])}]")

    doc.add_heading("d) Tổng hợp các phép nhân ma trận và kết quả trung gian", level=2)
    bang(doc, ["Bước", "Phép tính", "Kích thước", "Kết quả"], [
        ["Đầu vào", "x = one-hot(“phở”)", "(1 × 8)", oh(kq["x"])],
        ["Mã hóa", "h = x·W_E", "(1 × 8)·(8 × 4) → (1 × 4)", "[" + ", ".join(so(v, 1) for v in kq["h"]) + "]"],
        ["Giải mã", "ŷ = h·W_D", "(1 × 4)·(4 × 8) → (1 × 8)", "[" + ", ".join(so(v, 2) for v in kq["y"]) + "]"],
    ], chu_nho=True)
    doan(doc, f"Gộp lại ŷ = x·(W_E·W_D), trong đó W_E·W_D có kích thước 8 × 8. Vector tái tạo khác xa vector vào: giá trị lớn nhất là {so(kq['y'].max(), 2)} tại “{kq['tu_lon_nhat']}” thay vì “phở” ({so(kq['y'][i], 2)}). Lý do là trọng số chưa được huấn luyện; khi huấn luyện để ŷ ≈ x, h trở thành biểu diễn nén 4 chiều của từ.")
    doan(doc, "Nếu thêm softmax ở tầng ra để ŷ là phân phối xác suất trên 8 từ (cách thường dùng khi tái tạo one-hot):")
    bang(doc, ["Từ"] + tv, [["softmax(ŷ)"] + [so(v) for v in kq["p"]]], chu_nho=True)


def viet_phan2(doc):
    doc.add_heading("PHẦN II – KHO NGỮ LIỆU VÀ TỪ ĐIỂN WORD2VEC", level=1).paragraph_format.page_break_before = True
    bang(doc, ["Tài liệu", "Sau khi tách từ"], [[ten, ds(cau)] for ten, cau in KHO_P2.items()])
    doan(doc, f"Từ điển |V| = {len(TU_VUNG_P2)}, thứ tự theo đề. Vector one-hot của từ thứ i có 8 phần tử, bằng 1 tại vị trí i:")
    bang(doc, ["i", "Từ", "One-hot (1 × 8)"], [[i + 1, t, oh(one_hot(t, TU_VUNG_P2))] for i, t in enumerate(TU_VUNG_P2)])


def viet_bai3(doc):
    doc.add_heading("PHẦN II – BÀI 3. XÁC ĐỊNH TỪ MỤC TIÊU VÀ TỪ NGỮ CẢNH", level=1)
    doan(doc, f"Tài liệu D3 = {ds(KHO_P2['D3'])} có 5 từ. Lần lượt cho mỗi từ làm từ mục tiêu; từ ngữ cảnh là các từ cách nó không quá k vị trí ở mỗi phía (không vượt ra ngoài câu).")
    for k, ten in zip(b3.CAC_K, "ab"):
        doc.add_heading(f"{ten}) Kích thước cửa sổ k = {k}", level=2)
        bang(doc, ["Từ mục tiêu", "Các từ ngữ cảnh"], [[tu, ", ".join(nc)] for tu, nc in b3.bang_ngu_canh(k)], do_rong=[5, 9])
        doan(doc, f"Tổng cộng {b3.so_cap(k)} cặp (từ mục tiêu, từ ngữ cảnh). Các từ ở đầu / cuối câu (“ngày_mai”, “lập_trình”) có ít ngữ cảnh hơn vì một phía không còn từ." + (" Với k = 2, “không” ở giữa câu có đủ 4 ngữ cảnh." if k == 2 else ""))


def viet_bai4(doc):
    doc.add_heading("PHẦN II – BÀI 4. THIẾT KẾ MÔ HÌNH SKIP-GRAM", level=1)
    doan(doc, "Skip-gram dùng từ mục tiêu để dự đoán từng từ ngữ cảnh: mỗi cặp (target, context) là một mẫu huấn luyện.")
    doc.add_heading("a) Các cặp dữ liệu huấn luyện", level=2)
    doan(doc, f"Trong D3 = {ds(KHO_P2['D3'])}, “tôi” ở vị trí 2. Với k = 1 ngữ cảnh là từ liền trước “ngày_mai” và từ liền sau “không”:")
    bang(doc, ["STT", "Target (đầu vào)", "Context (nhãn đầu ra)"], [[i + 1, t, c] for i, (t, c) in enumerate(b4.cac_cap())])

    doc.add_heading("b) Sơ đồ kiến trúc mạng Skip-gram", level=2)
    hinh(doc, b4.ve_so_do(), "Kiến trúc Skip-gram cho từ mục tiêu “tôi”, hai cặp huấn luyện (tôi, ngày_mai) và (tôi, không)")
    doan(doc, "Mạng gồm 3 tầng: tầng vào nhận one-hot của từ mục tiêu; tầng ẩn tuyến tính N = 3 nơ-ron (không có hàm kích hoạt); tầng ra V = 8 nơ-ron với softmax. Hai đầu ra trên hình là cùng một tầng ra (cùng W′) được so với hai nhãn khác nhau.")

    doc.add_heading("c) Kích thước các vector và ma trận (N = 3)", level=2)
    bang(doc, ["Thành phần", "Kích thước"], b4.bang_kich_thuoc())
    doan(doc, f"Số tham số cần học: V·N + N·V = 8·3 + 3·8 = {2 * len(TU_VUNG_P2) * 3}. Sau huấn luyện, hàng i của W là vector biểu diễn (word embedding) 3 chiều của từ thứ i.")

    doc.add_heading("d) Chuyển đổi từ đầu vào và đầu ra thành vector one-hot", level=2)
    doan(doc, "Tra vị trí của từ trong từ điển V, tạo vector 8 phần tử bằng 0 rồi đặt 1 tại vị trí đó:")
    bang(doc, ["Vai trò", "Từ", "Vị trí trong V", "One-hot"], [["Đầu vào (target)", "tôi", TU_VUNG_P2.index("tôi") + 1, oh(one_hot("tôi", TU_VUNG_P2))]] + [[f"Nhãn cặp {i + 1} (context)", c, TU_VUNG_P2.index(c) + 1, oh(one_hot(c, TU_VUNG_P2))] for i, (_, c) in enumerate(b4.cac_cap())])
    gach_dau_dong(doc, "Đầu vào: x = one-hot(“tôi”). Phép nhân x·W chỉ lấy hàng 8 của W, nên tầng ẩn chính là vector nhúng của “tôi”.")
    gach_dau_dong(doc, "Đầu ra: mạng tính ŷ = softmax(h·W′), là phân phối xác suất trên 8 từ. One-hot của từ ngữ cảnh là nhãn thật; hàm mất mát cross-entropy chỉ lấy xác suất tại vị trí bằng 1: L = −ln ŷ(ngày_mai) − ln ŷ(không).")
    mh = b4.minh_hoa()
    doan(doc, "Minh họa số với W, W′ khởi tạo ngẫu nhiên trong [−0.5, 0.5] (seed 7, làm tròn 2 chữ số):")
    ma_tran(doc, "W (8 × 3)", mh["W"], 2, TU_VUNG_P2)
    ma_tran(doc, "W′ (3 × 8)", mh["W2"], 2)
    cong_thuc(doc, f"h = x·W = hàng “tôi” của W = [{', '.join(so(v, 2) for v in mh['h'])}]")
    bang(doc, ["Từ"] + TU_VUNG_P2, [["u = h·W′"] + [so(v) for v in mh["u"]], ["ŷ = softmax(u)"] + [so(v) for v in mh["y_hat"]]], chu_nho=True)
    cong_thuc(doc, "L = " + " + ".join(f"(−ln {so(mh['y_hat'][TU_VUNG_P2.index(c)])})" for c, _ in mh["mat_mat"]) + " = " + " + ".join(so(m) for _, m in mh["mat_mat"]) + f" = {so(mh['L'])}")


def viet_bai5(doc):
    doc.add_heading("PHẦN II – BÀI 5. THIẾT KẾ MÔ HÌNH CBOW", level=1)
    doan(doc, "CBOW (Continuous Bag of Words) làm ngược Skip-gram: dùng các từ ngữ cảnh để dự đoán từ mục tiêu.")
    nc = b5.tu_ngu_canh()
    doc.add_heading("a) Các từ ngữ cảnh của “học”", level=2)
    doan(doc, f"D1 = {ds(KHO_P2['D1'])}, “học” ở vị trí 3. Với k = 1 ngữ cảnh là từ liền trước “{nc[0]}” và từ liền sau “{nc[1]}”. Mẫu huấn luyện: ({{{', '.join(nc)}}} → học).")

    doc.add_heading("b) Sơ đồ kiến trúc mạng CBOW", level=2)
    hinh(doc, b5.ve_so_do(), "Kiến trúc CBOW dự đoán “học” từ hai từ ngữ cảnh “tôi” và “lập_trình”", 14)

    doc.add_heading("c) Kích thước các vector và ma trận (N = 3)", level=2)
    bang(doc, ["Thành phần", "Kích thước"], b5.bang_kich_thuoc())
    doan(doc, "Hai từ ngữ cảnh dùng chung một ma trận W; số tham số vẫn là 8·3 + 3·8 = 48, không tăng theo số từ ngữ cảnh.")

    doc.add_heading("d) Chuyển đổi đầu vào và đầu ra thành vector one-hot", level=2)
    bang(doc, ["Vai trò", "Từ", "Vị trí trong V", "One-hot"], [[f"Đầu vào x{chr(0x2081 + i)} (context)", c, TU_VUNG_P2.index(c) + 1, oh(one_hot(c, TU_VUNG_P2))] for i, c in enumerate(nc)] + [["Nhãn đầu ra (target)", "học", TU_VUNG_P2.index("học") + 1, oh(one_hot("học", TU_VUNG_P2))]])
    doan(doc, "Mỗi từ ngữ cảnh được mã hóa one-hot riêng (C = 2 vector đầu vào); từ mục tiêu “học” mã hóa one-hot làm nhãn so với ŷ.")

    doc.add_heading("e) CBOW tổng hợp thông tin từ ngữ cảnh như thế nào", level=2)
    danh_so(doc, "Tra vector nhúng: v_c = x_c·W lấy hàng của từng từ ngữ cảnh trong W (cùng một W cho mọi vị trí).")
    danh_so(doc, "Lấy trung bình: h = (1/C)·Σ v_c = (v_tôi + v_lập_trình) / 2. Phép trung bình không phụ thuộc thứ tự nên ngữ cảnh được xem như “túi từ” (bag of words).")
    danh_so(doc, "Tính điểm cho từng từ trong từ điển: u = h·W′, rồi ŷ = softmax(u).")
    danh_so(doc, "Hàm mất mát L = −ln ŷ(học). Khi lan truyền ngược, gradient tại h được chia đều 1/C cho các hàng v_tôi và v_lập_trình của W, kéo vector của các từ ngữ cảnh về phía vector đầu ra của “học”.")
    mh = b5.minh_hoa()
    doan(doc, "Minh họa số với cùng W, W′ ngẫu nhiên ở Bài 4:")
    for c in nc:
        cong_thuc(doc, f"v_{c} = one-hot(“{c}”)·W = [{', '.join(so(v, 2) for v in mh['cac_v'][c])}]")
    cong_thuc(doc, f"h = (v_tôi + v_lập_trình) / 2 = [{', '.join(so(v, 3) for v in mh['h'])}]")
    bang(doc, ["Từ"] + TU_VUNG_P2, [["u = h·W′"] + [so(v) for v in mh["u"]], ["ŷ = softmax(u)"] + [so(v) for v in mh["y_hat"]]], chu_nho=True)
    cong_thuc(doc, f"L = −ln ŷ(học) = −ln {so(mh['y_hat'][TU_VUNG_P2.index('học')])} = {so(mh['L'])}")
    doan(doc, f"Với trọng số ngẫu nhiên mạng đoán “{mh['du_doan']}”; huấn luyện trên nhiều cặp (ngữ cảnh → mục tiêu) sẽ tăng ŷ(học). So với Skip-gram: CBOW gộp C ngữ cảnh thành một mẫu nên huấn luyện nhanh hơn và mượt hơn với từ phổ biến; Skip-gram tách thành C mẫu riêng nên biểu diễn từ hiếm tốt hơn.")


def phu_luc(doc):
    doc.add_page_break()
    doc.add_heading("PHỤ LỤC. MÃ NGUỒN", level=1)
    doan(doc, f"Toàn bộ mã nguồn nằm trong thư mục {THU_MUC.name} trên nhánh {NHANH} của kho: {REPO}")
    bang(doc, ["File", "Nội dung"], [
        ["dung_chung.py", "Kho ngữ liệu Phần II, one-hot, cửa sổ ngữ cảnh, softmax, hàm vẽ sơ đồ"],
        ["p1_bai1_tf_idf.py", "Phần I – Bài 1: tần suất, TF, IDF, ma trận TF-IDF, cosine"],
        ["p1_bai2_auto_encoder.py", "Phần I – Bài 2: lan truyền xuôi Auto-Encoder với one-hot “phở”"],
        ["p2_bai3_tu_ngu_canh.py", "Phần II – Bài 3: từ mục tiêu và từ ngữ cảnh của D3 với k = 1, 2"],
        ["p2_bai4_skip_gram.py", "Phần II – Bài 4: cặp huấn luyện, sơ đồ, kích thước, minh họa Skip-gram"],
        ["p2_bai5_cbow.py", "Phần II – Bài 5: ngữ cảnh, sơ đồ, kích thước, minh họa CBOW"],
        ["tao_bao_cao.py", "Sinh file báo cáo Word này"],
    ])
    doan(doc, "Cách chạy:")
    khoi_code(doc, "pip install -r requirements.txt\npython p1_bai1_tf_idf.py\npython p1_bai2_auto_encoder.py\npython p2_bai3_tu_ngu_canh.py\npython p2_bai4_skip_gram.py\npython p2_bai5_cbow.py\npython tao_bao_cao.py")


def main():
    doc = Document()
    cai_dat_tai_lieu(doc)
    them_so_trang(doc)
    trang_bia(doc)
    muc_luc(doc)
    viet_bai1(doc)
    viet_bai2(doc)
    viet_phan2(doc)
    viet_bai3(doc)
    viet_bai4(doc)
    viet_bai5(doc)
    phu_luc(doc)
    duong_dan = THU_MUC.parent.parent / TEN_FILE
    doc.save(duong_dan)
    print("Da tao:", duong_dan.name)


if __name__ == "__main__":
    main()
