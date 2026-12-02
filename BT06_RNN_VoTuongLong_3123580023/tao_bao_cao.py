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

import bai3_do_thi_tinh_toan as b3
import bai4_lan_truyen_nguoc as b4
import bai5_mlp_mo_phong_rnn as b5
import bai7_goodbye as b7

HO_TEN = "Võ Tường Long"
GIANG_VIEN = "Đỗ Như Tài"
MA_SV = "3123580023"
TEN_FILE = "BT06_RNN_VoTuongLong_3123580023.docx"
NHANH = "BT06_RNN"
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
    dong_bia(doc, "BÁO CÁO BÀI TẬP 06", 20, sau=8)
    dong_bia(doc, "MẠNG NƠ-RON TRUY HỒI", 24, mau=MAU_TIEU_DE)
    dong_bia(doc, "(RNN)", 24, mau=MAU_TIEU_DE, sau=6)
    dong_bia(doc, "(Recurrent Neural Networks)", 14, dam=False, nghieng=True, sau=80)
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
    do_rong = [3.0] + [1.4] * co_nhan + [2.0] * M.shape[1]
    for i, dong in enumerate(t.rows):
        for j, w in enumerate(do_rong):
            dong.cells[j].width = Cm(w)
            for p in dong.cells[j].paragraphs:
                p.paragraph_format.keep_with_next = i < M.shape[0] - 1
                p.paragraph_format.space_after = Pt(0)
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
    doc.add_paragraph()
    return t


def viet_bai1(doc):
    doc.add_heading("BÀI 1. NHẬN DIỆN DỮ LIỆU DẠNG CHUỖI", level=1).paragraph_format.page_break_before = True
    doan(doc, "Dữ liệu dạng chuỗi (sequence) là tập các phần tử x⟨1⟩, x⟨2⟩, …, x⟨T⟩ được sắp theo một thứ tự có ý nghĩa (thường là thời gian hoặc vị trí). Ba dấu hiệu nhận biết: (1) đổi thứ tự các phần tử thì ý nghĩa thay đổi; (2) phần tử sau phụ thuộc vào các phần tử trước; (3) độ dài T có thể khác nhau giữa các mẫu.")

    doc.add_heading("a) Dữ liệu chứng khoán", level=2)
    doan(doc, "Là dữ liệu chuỗi (chuỗi thời gian đa biến). Mỗi phiên giao dịch cho một vector (mã, giá mở cửa, giá đóng cửa, …) và các vector được thu thập liên tục, xếp theo trục thời gian. Giá hôm nay phụ thuộc mạnh vào giá các phiên trước (xu hướng, quán tính), đảo thứ tự các phiên sẽ làm mất xu hướng tăng / giảm. Độ dài chuỗi tăng dần theo số phiên giao dịch.")

    doc.add_heading("b) Dữ liệu thời tiết", level=2)
    doan(doc, "Là dữ liệu chuỗi khi các thông số (nhiệt độ, độ ẩm, lượng mưa, …) được quan trắc lặp lại theo thời gian tại mỗi vùng: mỗi vùng cho một chuỗi thời gian đa biến, nhiệt độ giờ sau phụ thuộc giờ trước và có chu kỳ ngày / mùa. Lưu ý: nếu chỉ là bảng số liệu của nhiều vùng tại cùng một thời điểm thì các vùng không có thứ tự tự nhiên (đổi thứ tự hàng không đổi ý nghĩa), khi đó đó là dữ liệu bảng / không gian chứ không phải chuỗi.")

    doc.add_heading("c) Dữ liệu chuỗi văn bản", level=2)
    doan(doc, "Là dữ liệu chuỗi. Văn bản là dãy ký tự / từ / câu có thứ tự: “chó cắn người” và “người cắn chó” cùng tập từ nhưng khác nghĩa. Từ sau phụ thuộc các từ trước (ngữ pháp, ngữ cảnh), độ dài câu thay đổi, nên đây là dạng dữ liệu điển hình của RNN (mô hình ngôn ngữ, dịch máy, phân loại văn bản).")

    bang(doc, ["Dữ liệu", "Phần tử x⟨t⟩", "Trục thứ tự", "Dạng chuỗi?"], [
        ["Chứng khoán", "Vector giá của một phiên", "Thời gian (phiên)", "Có"],
        ["Thời tiết", "Vector thông số khí tượng", "Thời gian (giờ / ngày)", "Có, khi đo theo thời gian"],
        ["Văn bản", "Ký tự hoặc từ", "Vị trí trong câu", "Có"],
    ])


def viet_bai2(doc):
    doc.add_heading("BÀI 2. NHẬN DẠNG VÀ PHÂN TÍCH DẠNG BÀI TOÁN", level=1)
    doan(doc, "Ký hiệu T_x là độ dài chuỗi vào, T_y là độ dài chuỗi ra. Các dạng: one-to-many (1 đầu vào, chuỗi đầu ra), many-to-one (chuỗi vào, 1 đầu ra), many-to-many đồng bộ (T_x = T_y, mỗi bước vào có một đầu ra) và sequence-to-sequence (encoder – decoder, T_x ≠ T_y, đọc hết chuỗi vào rồi mới sinh chuỗi ra). Cả bốn bài toán đều mô hình hóa được bằng RNN.")

    doc.add_heading("a) Mô hình ngôn ngữ", level=2)
    doan(doc, "Có. Dạng many-to-many đồng bộ: tại mỗi bước t, RNN nhận ký tự / từ x⟨t⟩ và dự đoán ký tự / từ tiếp theo ŷ⟨t⟩ ≈ x⟨t+1⟩ (T_x = T_y). Khi dùng để gợi ý trong lúc đang nhập chỉ cần đầu ra ở bước cuối (many-to-one, như Bài 7: “Goo” → “d”). Khi dùng để sinh văn bản từ một ký tự mồi, đầu ra mỗi bước được đưa lại làm đầu vào bước sau (one-to-many).")

    doc.add_heading("b) Dự báo thời tiết", level=2)
    doan(doc, "Có. Dạng many-to-one: chuỗi vào là thông số khí tượng của các ngày trước và hiện tại (x⟨1⟩, …, x⟨T⟩), đầu ra là một dự báo duy nhất cho chiều hôm nay (lượng mưa, nhiệt độ hoặc nhãn “mưa / không mưa”). Trạng thái ẩn a⟨T⟩ tóm tắt diễn biến thời tiết, rồi lớp ra tính dự báo.")

    doc.add_heading("c) Dự đoán doanh số bán hàng", level=2)
    gach_dau_dong(doc, "Dự báo doanh số một thời điểm (từ doanh số hiện tại, liền trước, cùng kỳ tháng / quý / năm trước): many-to-one. Chuỗi vào là các mốc doanh số (có thể kèm đặc trưng lịch), đầu ra là một con số.")
    gach_dau_dong(doc, "Dự báo doanh số cho từng ngày trong tháng tới: sequence-to-sequence (many-to-many không đồng bộ). Encoder đọc chuỗi lịch sử T_x ngày, decoder sinh T_y = 28–31 giá trị, T_y không nhất thiết bằng T_x và các ngày cần dự báo nằm sau toàn bộ chuỗi vào.")

    doc.add_heading("d) Dịch máy Việt – Anh", level=2)
    doan(doc, "Có. Dạng sequence-to-sequence: encoder RNN đọc hết câu tiếng Việt và nén thành trạng thái ẩn, decoder RNN sinh lần lượt các từ tiếng Anh. Phải đọc hết câu nguồn mới dịch vì T_x ≠ T_y và trật tự từ hai ngôn ngữ khác nhau.")
    doan(doc, "Nếu dịch theo cặp từ (word-by-word) thì dạng bài toán không còn giữ nguyên: nó trở thành many-to-many đồng bộ (mỗi từ vào sinh đúng một từ ra, T_x = T_y), thực chất là tra từ điển theo ngữ cảnh. Cách này cho bản dịch sai trong nhiều trường hợp:")
    gach_dau_dong(doc, "Trật tự từ khác nhau: “con mèo đen” → “black cat” (tính từ đứng trước danh từ trong tiếng Anh).")
    gach_dau_dong(doc, "Số từ khác nhau: “tôi đã ăn cơm” (4 từ) → “I ate” hoặc “I have eaten” (2–3 từ); “đã” không có từ tương ứng mà biến thành thì của động từ.")
    gach_dau_dong(doc, "Nghĩa phụ thuộc cả câu: “bàn” là “table” hay “discuss” chỉ xác định được khi đã đọc các từ phía sau.")


def viet_bai3(doc):
    doc.add_heading("BÀI 3. LAN TRUYỀN XUÔI TRONG RNN", level=1)
    doan(doc, "RNN cơ bản tính tại mỗi bước t = 1, …, T (a⟨0⟩ = 0):")
    cong_thuc(doc, "a⟨t⟩ = tanh(W_aa·a⟨t−1⟩ + W_ax·x⟨t⟩ + b_a)")
    cong_thuc(doc, "ŷ⟨t⟩ = softmax(W_ya·a⟨t⟩ + b_y)")
    hinh(doc, b3.ve_do_thi(), "Đồ thị tính toán của RNN trải theo thời gian (mỗi nút R là cùng một ô RNN)")

    doc.add_heading("a) Ý nghĩa các nút dữ liệu và các ma trận trọng số", level=2)
    bang(doc, ["Thành phần", "Kích thước", "Ý nghĩa"], [
        ["x⟨t⟩", "(n_x, 1)", "Đầu vào tại bước t: phần tử thứ t của chuỗi, ví dụ vector one-hot của ký tự hoặc vector đặc trưng của một ngày"],
        ["a⟨t⟩", "(n_a, 1)", "Trạng thái ẩn (bộ nhớ) tại bước t, tóm tắt thông tin của x⟨1⟩, …, x⟨t⟩; a⟨0⟩ thường khởi tạo bằng 0"],
        ["ŷ⟨t⟩ (y)", "(n_y, 1)", "Đầu ra dự đoán tại bước t, ví dụ phân phối xác suất trên n_y lớp; y⟨t⟩ là nhãn thật dùng để tính hàm mất mát"],
        ["W_ax", "(n_a, n_x)", "Trọng số đầu vào → trạng thái ẩn: trích thông tin của đầu vào hiện tại đưa vào bộ nhớ"],
        ["W_aa", "(n_a, n_a)", "Trọng số hồi quy trạng thái ẩn trước → trạng thái ẩn hiện tại: quyết định giữ / kết hợp ký ức cũ thế nào"],
        ["W_ya", "(n_y, n_a)", "Trọng số trạng thái ẩn → đầu ra: đọc bộ nhớ để đưa ra dự đoán"],
        ["b_a, b_y", "(n_a, 1), (n_y, 1)", "Độ lệch của tầng ẩn và tầng ra, dịch ngưỡng kích hoạt"],
    ], do_rong=[2.4, 3.0, 10.6], chu_nho=True)
    doan(doc, "Trong ký hiệu W_ax, chỉ số đầu (a) là đại lượng được tính, chỉ số sau (x) là đại lượng được nhân: W_ax nhân với x để tạo ra phần đóng góp cho a. Tương tự W_ya nhân với a để tạo ra y.")

    doc.add_heading("b) Vì sao nhiều nút R nhưng chỉ một bộ trọng số", level=2)
    doan(doc, "Đồ thị có nhiều nút R vì mạng được trải (unroll) theo thời gian để dễ tính toán, nhưng thực chất chỉ có một ô RNN được áp dụng lặp lại ở mọi bước, giống một vòng lặp for gọi cùng một hàm với tham số (W_ax, W_aa, W_ya, b_a, b_y). Việc dùng chung trọng số có các tác dụng:")
    gach_dau_dong(doc, f"Số tham số không phụ thuộc độ dài chuỗi: mạng ở Bài 7 có {b5.dem_tham_so(3)['rnn']} tham số dù chuỗi dài 3 hay 1 000 ký tự.")
    gach_dau_dong(doc, "Xử lý được chuỗi có độ dài bất kỳ và khác nhau giữa các mẫu, kể cả độ dài chưa gặp khi huấn luyện.")
    gach_dau_dong(doc, "Tổng quát hóa theo vị trí: quy luật học được ở một vị trí (ví dụ “sau ‘o’ hay là ‘o’ hoặc ‘d’”) dùng lại được ở mọi vị trí khác trong chuỗi.")
    gach_dau_dong(doc, "Ít tham số hơn nên cần ít dữ liệu hơn và giảm overfitting; mỗi bộ trọng số nhận gradient cộng dồn từ mọi bước thời gian.")


def viet_bai4(doc):
    doc.add_heading("BÀI 4. LAN TRUYỀN NGƯỢC TRONG RNN", level=1)
    doan(doc, "Xét RNN many-to-one như Bài 7 (chỉ có đầu ra và hàm mất mát ở bước cuối T). Với bài toán many-to-many, các công thức giữ nguyên và chỉ cộng thêm thành phần của hàm mất mát tại từng bước.")
    cong_thuc(doc, "z_a⟨t⟩ = W_aa·a⟨t−1⟩ + W_ax·x⟨t⟩ + b_a,      a⟨t⟩ = tanh(z_a⟨t⟩)")
    cong_thuc(doc, "z_y = W_ya·a⟨T⟩ + b_y,      ŷ = softmax(z_y),      L = −Σₖ yₖ·ln(ŷₖ)")

    doc.add_heading("a) Kích thước các thành phần và phép nhân trong chain rule", level=2)
    doan(doc, "Với n_x = 6 (số ký tự), n_a = 2 (số nơ-ron ẩn), n_y = 6 như Bài 7:")
    bang(doc, ["Thành phần", "Kích thước (shape)"], b4.bang_kich_thuoc())
    doan(doc, "Đạo hàm của L (vô hướng) theo một tham số luôn có cùng kích thước với tham số đó. Các phép nhân trong chain rule gồm:")
    gach_dau_dong(doc, "Nhân ma trận (Jacobian × vector): ∂L/∂a⟨t−1⟩ = (∂a⟨t⟩/∂a⟨t−1⟩)ᵀ·∂L/∂a⟨t⟩, Jacobian có kích thước (n_a, n_a). Chuỗi các Jacobian nối với nhau là tích ma trận thông thường.")
    gach_dau_dong(doc, "Nhân từng phần tử (Hadamard ⊙): đạo hàm của hàm kích hoạt áp dụng theo phần tử, Jacobian của tanh là ma trận đường chéo diag(1 − a⟨t⟩²) nên nhân với nó chính là ⊙ (1 − a⟨t⟩²).")
    gach_dau_dong(doc, "Tích ngoài (outer product): ∂L/∂W_aa = δ⟨t⟩·a⟨t−1⟩ᵀ có kích thước (n_a, 1)·(1, n_a) = (n_a, n_a).")
    doan(doc, "Khi có tensor nhiều hơn hai chiều, ví dụ ∂z_a⟨t⟩/∂W_aa có kích thước (n_a, n_a, n_a), phép nhân trong chain rule là phép co tensor (tensor contraction): nhân rồi lấy tổng theo các chỉ số chung, tổng quát hóa của nhân ma trận:")
    cong_thuc(doc, "∂L/∂(W_aa)ᵢⱼ = Σₖ (∂L/∂z_a,ₖ)·(∂z_a,ₖ/∂(W_aa)ᵢⱼ) = Σₖ δₖ·𝟙[k = i]·aⱼ⟨t−1⟩ = δᵢ·aⱼ⟨t−1⟩")
    doan(doc, "Vì tensor ∂z_a/∂W_aa rất thưa (chỉ khác 0 khi k = i), phép co tensor rút gọn thành tích ngoài δ·a⟨t−1⟩ᵀ. Thực tế không cần dựng tensor 3 chiều; các thư viện (NumPy einsum, PyTorch autograd) thực hiện phép co theo chỉ số như vậy.")

    doc.add_heading("b) Chứng minh công thức đạo hàm cho từng bộ tham số", level=2)
    doan_nhieu_phan(doc, [("Bước 1 – tầng ra (softmax + cross-entropy). ", True), ("Với ŷⱼ = e^{z_j} / Σₗ e^{z_l} ta có ∂ŷₖ/∂z_j = ŷₖ(𝟙[k = j] − ŷ_j). Do đó:", False)])
    cong_thuc(doc, "∂L/∂z_j = −Σₖ (yₖ/ŷₖ)·ŷₖ(𝟙[k = j] − ŷ_j) = −y_j + ŷ_j·Σₖ yₖ = ŷ_j − y_j   (vì Σₖ yₖ = 1)")
    cong_thuc(doc, "∂L/∂z_y = ŷ − y")
    doan_nhieu_phan(doc, [("Bước 2 – tham số tầng ra. ", True), ("z_y = W_ya·a⟨T⟩ + b_y nên ∂z_y,ᵢ/∂(W_ya)ᵢⱼ = aⱼ⟨T⟩, ∂z_y/∂b_y = I:", False)])
    cong_thuc(doc, "∂L/∂W_ya = (ŷ − y)·a⟨T⟩ᵀ,        ∂L/∂b_y = ŷ − y")
    doan_nhieu_phan(doc, [("Bước 3 – gradient vào trạng thái ẩn cuối. ", True), ("∂z_y/∂a⟨T⟩ = W_ya nên:", False)])
    cong_thuc(doc, "∂L/∂a⟨T⟩ = W_yaᵀ·(ŷ − y)")
    doan_nhieu_phan(doc, [("Bước 4 – qua hàm tanh. ", True), ("tanh′(z) = 1 − tanh²(z). Đặt δ⟨t⟩ = ∂L/∂z_a⟨t⟩:", False)])
    cong_thuc(doc, "δ⟨t⟩ = ∂L/∂a⟨t⟩ ⊙ (1 − a⟨t⟩²)")
    doan_nhieu_phan(doc, [("Bước 5 – truyền ngược qua thời gian. ", True), ("Trên đồ thị, a⟨t−1⟩ chỉ đi vào z_a⟨t⟩ = W_aa·a⟨t−1⟩ + … nên:", False)])
    cong_thuc(doc, "∂L/∂a⟨t−1⟩ = W_aaᵀ·δ⟨t⟩   (many-to-many: cộng thêm W_yaᵀ(ŷ⟨t−1⟩ − y⟨t−1⟩))")
    doan_nhieu_phan(doc, [("Bước 6 – tham số dùng chung. ", True), ("W_ax, W_aa, b_a xuất hiện ở mọi nút R. Theo chain rule nhiều biến, đạo hàm toàn phần bằng tổng đóng góp của từng lần sử dụng; tại bước t, z_a⟨t⟩ phụ thuộc tuyến tính vào chúng với a⟨t−1⟩, x⟨t⟩ xem như hằng:", False)])
    cong_thuc(doc, "∂L/∂W_ax = Σₜ δ⟨t⟩·x⟨t⟩ᵀ,      ∂L/∂W_aa = Σₜ δ⟨t⟩·a⟨t−1⟩ᵀ,      ∂L/∂b_a = Σₜ δ⟨t⟩")
    doan(doc, "Ghép các bước, đóng góp của bước t vào ∂L/∂W_aa viết đầy đủ là:")
    cong_thuc(doc, "∂L/∂W_aa = Σₜ [ (∏ₖ₌ₜ₊₁ᵀ ∂a⟨k⟩/∂a⟨k−1⟩)ᵀ·W_yaᵀ(ŷ − y) ⊙ (1 − a⟨t⟩²) ]·a⟨t−1⟩ᵀ,     ∂a⟨k⟩/∂a⟨k−1⟩ = diag(1 − a⟨k⟩²)·W_aa")
    doan(doc, "Kiểm tra bằng chương trình: so sánh gradient theo công thức trên với gradient tính bằng sai phân trung tâm (L(θ + ε) − L(θ − ε)) / 2ε, ε = 10⁻⁶, trên một RNN ngẫu nhiên cùng kích thước Bài 7, chuỗi dài 3:")
    bang(doc, ["Tham số", "Kích thước", "Sai số tương đối"], [[d["ten"], f"{d['shape']}", f"{d['sai_so']:.1e}"] for d in b4.kiem_tra_gradient()])
    doan(doc, "Sai số cỡ 10⁻¹⁰, tức công thức đúng.")

    doc.add_heading("c) Vanishing / exploding gradient", level=2)
    doan(doc, "Từ công thức ở câu b, gradient từ bước cuối T truyền về bước t phải đi qua tích của T − t Jacobian:")
    cong_thuc(doc, "∂a⟨T⟩/∂a⟨t⟩ = ∏ₖ₌ₜ₊₁ᵀ diag(1 − a⟨k⟩²)·W_aa,      ‖∂a⟨T⟩/∂a⟨t⟩‖ ≤ (γ·σ_max(W_aa))^(T−t)")
    doan(doc, "với γ = max |tanh′| ≤ 1 và σ_max là giá trị suy biến lớn nhất của W_aa. Đây là lũy thừa bậc T − t của cùng một ma trận:")
    gach_dau_dong(doc, "Vanishing: nếu γ·σ_max(W_aa) < 1 thì tích giảm theo cấp số nhân, đóng góp của các bước xa về 0. tanh bão hòa (|a| gần 1) làm γ càng nhỏ.")
    gach_dau_dong(doc, "Exploding: nếu bán kính phổ của W_aa lớn hơn 1 (và tanh chưa bão hòa) thì tích có thể tăng theo cấp số nhân, bước cập nhật quá lớn, loss dao động hoặc thành NaN.")
    c = {r: b4.chuan_gradient_theo_khoang_cach(r) for r in b4.CAC_BAN_KINH_PHO}
    doan(doc, f"Thực nghiệm với RNN {b4.N_A_KHAO_SAT} nơ-ron ẩn, W_aa = ρ·Q (Q trực giao), chuỗi dài {b4.DO_DAI_KHAO_SAT}: chuẩn ‖∂a⟨T⟩/∂a⟨T−k⟩‖ tại k = 30 lần lượt là " + ", ".join(f"{c[r][29]:.1e} (ρ = {r})" for r in b4.CAC_BAN_KINH_PHO) + ".")
    hinh(doc, b4.ve_vanishing_exploding(), "Chuẩn của gradient truyền ngược theo khoảng cách thời gian với các bán kính phổ ρ của W_aa")
    kq = b7.tinh_toan()
    cb = {d["t"]: d for d in kq["cac_buoc"]}
    doan(doc, "Ngay ở Bài 7 (chuỗi chỉ dài 3) đã thấy hiện tượng này: ‖δ⟨3⟩‖ = " + f"{np.linalg.norm(cb[3]['dz_a']):.2e}, ‖δ⟨2⟩‖ = {np.linalg.norm(cb[2]['dz_a']):.2e}, ‖δ⟨1⟩‖ = {np.linalg.norm(cb[1]['dz_a']):.2e}" + ", vì tanh bão hòa (a⟨t⟩ ≈ 0.96–0.99 nên 1 − a² rất nhỏ).")
    doan_nhieu_phan(doc, [("Vì sao RNN cơ bản khó nhớ chuỗi dài: ", True), ("tổng gradient là tổng các đóng góp từ mọi bước, nhưng đóng góp từ bước xa nhỏ hơn đóng góp từ bước gần theo cấp số nhân, nên tham số gần như chỉ được cập nhật theo các phụ thuộc ngắn hạn. Ví dụ “Tôi lớn lên ở Pháp, … (nhiều câu) …, nên tôi nói thành thạo tiếng ___”: thông tin “Pháp” ở quá xa nên gradient nối nó với từ cần đoán gần như bằng 0.", False)])
    doan_nhieu_phan(doc, [("Bộ trọng số bị ảnh hưởng: ", True), ("W_aa là nguồn gây ra hiện tượng (là thừa số lặp lại trong tích Jacobian) và gradient của nó bị ảnh hưởng trực tiếp; W_ax và b_a cũng bị ảnh hưởng vì gradient của chúng là Σₜ δ⟨t⟩(·), với δ⟨t⟩ ở các bước đầu bị triệt tiêu / bùng nổ. W_ya và b_y không bị ảnh hưởng vì gradient của chúng tính tại chỗ ở tầng ra, không đi qua chuỗi hồi quy (với bài toán many-to-many, mỗi số hạng của chúng cũng chỉ dùng a⟨t⟩ tại chỗ).", False)])
    doan(doc, "Cách khắc phục: cắt gradient (gradient clipping) cho exploding; LSTM / GRU (cổng và đường truyền cộng giữ gradient), khởi tạo W_aa trực giao hoặc đơn vị, truncated BPTT, hoặc cơ chế attention / Transformer cho vanishing.")


def viet_bai5(doc):
    doc.add_heading("BÀI 5. SO SÁNH RNN VÀ MẠNG FEED-FORWARD", level=1)
    doc.add_heading("a) So sánh RNN và MLP", level=2)
    bang(doc, ["Tiêu chí", "MLP (feed-forward)", "RNN"], [
        ["Đầu vào", "Vector kích thước cố định", "Chuỗi x⟨1⟩, …, x⟨T⟩, T thay đổi được"],
        ["Luồng thông tin", "Một chiều vào → ra, không có vòng lặp", "Có cung hồi quy a⟨t−1⟩ → a⟨t⟩"],
        ["Bộ nhớ", "Không; mỗi mẫu xử lý độc lập", "Trạng thái ẩn a⟨t⟩ lưu thông tin quá khứ"],
        ["Chia sẻ tham số", "Mỗi tầng một bộ trọng số riêng", "Một bộ trọng số dùng lại ở mọi bước thời gian"],
        ["Số tham số theo độ dài", "Tăng theo kích thước đầu vào", "Không đổi"],
        ["Thứ tự phần tử", "Không có khái niệm thứ tự (đổi vị trí đặc trưng là học lại)", "Có, nhạy với thứ tự"],
        ["Huấn luyện", "Backpropagation", "Backpropagation Through Time (BPTT)"],
        ["Tính toán", "Song song toàn bộ, nhanh", "Tuần tự theo t, chậm với chuỗi dài"],
        ["Vấn đề gradient", "Vanishing theo độ sâu số tầng", "Vanishing / exploding theo độ dài chuỗi"],
        ["Ứng dụng", "Dữ liệu bảng, đặc trưng cố định", "Văn bản, âm thanh, chuỗi thời gian"],
    ], do_rong=[3.4, 6.2, 6.4], chu_nho=True)

    doc.add_heading("b) Dùng MLP để biểu diễn chính xác một RNN", level=2)
    doan(doc, "Có, nhưng chỉ với một độ dài chuỗi T cố định. Trải RNN theo thời gian ta được một mạng truyền thẳng sâu T tầng: tầng thứ t nhận a⟨t−1⟩ và x⟨t⟩, tính a⟨t⟩. Xây MLP như sau:")
    gach_dau_dong(doc, "Đầu vào: ghép cả chuỗi X = [x⟨1⟩; …; x⟨T⟩] (T·n_x phần tử).")
    gach_dau_dong(doc, "Tầng ẩn t (t = 1..T) có n_a + T·n_x nơ-ron: n_a nơ-ron tanh tính a⟨t⟩ với ma trận trọng số [W_aa | 0 … W_ax (khối thứ t) … 0], cộng T·n_x nơ-ron tuyến tính (trọng số đơn vị) chuyển tiếp X lên tầng sau.")
    gach_dau_dong(doc, "Tầng ra: softmax(W_ya·a⟨T⟩ + b_y), các trọng số nối với nơ-ron chuyển tiếp bằng 0.")
    y_rnn, y_mlp, sai = b5.so_sanh_goodbye()
    doan(doc, f"Kiểm tra bằng chương trình với tham số và chuỗi “Goo” của Bài 7: ŷ của RNN là {vec(y_rnn)}, ŷ của MLP là {vec(y_mlp)}, sai lệch lớn nhất {sai:.1e}. Hai mạng cho cùng đầu ra.")
    bang(doc, ["Độ dài T", "Tham số RNN", "Trọng số khác 0 MLP cần học", "Tổng trọng số MLP (kể cả số 0)"], [[d["T"], d["rnn"], f"{d['mlp_khac_0']:,}".replace(",", " "), f"{d['mlp_day_du']:,}".replace(",", " ")] for d in (b5.dem_tham_so(T) for T in b5.CAC_DO_DAI)])
    doan(doc, "Không nên dùng MLP thay RNN vì:")
    gach_dau_dong(doc, "Chỉ đúng với một T cố định: chuỗi dài hơn phải dựng mạng khác, chuỗi ngắn hơn phải đệm; không xử lý được dữ liệu đến liên tục (streaming).")
    gach_dau_dong(doc, "Số tham số tăng theo T (bảng trên). Nếu để MLP tự học, mỗi tầng có bộ trọng số riêng: cần nhiều dữ liệu hơn, dễ overfit, quy luật học ở vị trí này không dùng được ở vị trí khác.")
    gach_dau_dong(doc, "Huấn luyện MLP tổng quát từ dữ liệu không có gì ép nó tìm ra cấu trúc khối và chia sẻ trọng số như trên; nếu ép các tầng dùng chung (W_aa, W_ax, b_a) thì chính là RNN.")
    gach_dau_dong(doc, "Lãng phí tính toán và bộ nhớ: phần lớn ma trận là số 0 và khối đơn vị.")


def viet_bai6(doc):
    doc.add_heading("BÀI 6. LỰA CHỌN MÔ HÌNH", level=1)
    doan(doc, "Không. RNN không luôn tốt hơn MLP; mỗi mô hình có giả định (inductive bias) riêng và tốt hơn khi giả định đó khớp với dữ liệu.")
    doan_nhieu_phan(doc, [("RNN tốt hơn khi: ", True), ("dữ liệu có thứ tự và phụ thuộc giữa các bước (văn bản, giọng nói, chuỗi thời gian), độ dài thay đổi, cần xử lý trực tuyến từng phần tử.", False)])
    doan_nhieu_phan(doc, [("MLP tốt hơn hoặc ngang bằng khi:", True)])
    gach_dau_dong(doc, "Dữ liệu bảng không có thứ tự (hồ sơ khách hàng, chỉ số sức khỏe): ép thứ tự cho RNN là vô nghĩa, kết quả phụ thuộc cách sắp cột.")
    gach_dau_dong(doc, "Chuỗi ngắn, độ dài cố định: dự báo từ cửa sổ 7 ngày gần nhất có thể ghép thành vector 7 phần tử cho MLP; MLP huấn luyện nhanh, ổn định và thường cho kết quả tương đương.")
    gach_dau_dong(doc, "Cần tốc độ: MLP tính song song toàn bộ, RNN phải tính tuần tự theo t, chậm khi huấn luyện và suy luận.")
    gach_dau_dong(doc, "Phụ thuộc dài hạn: RNN cơ bản bị vanishing gradient (Bài 4c), nên với chuỗi dài nó không khai thác được lợi thế bộ nhớ; khi đó cần LSTM / GRU / Transformer chứ không phải RNN cơ bản.")
    gach_dau_dong(doc, "Dữ liệu ít, bài toán đơn giản: mô hình đơn giản hơn ít overfit hơn.")
    doan(doc, "Kết luận: chọn mô hình theo cấu trúc dữ liệu (có thứ tự hay không, độ dài cố định hay thay đổi, phụ thuộc ngắn hay dài) và kiểm chứng bằng thực nghiệm: luôn có một baseline đơn giản (MLP) rồi so sánh với RNN trên tập validation.")


def viet_bai7(doc):
    kq = b7.tinh_toan()
    tv = kq["tu_vung"]
    ts, bn = kq["tham_so"], kq["bo_nho"]
    i_d = tv.index(b7.KY_TU_DICH)
    doc.add_heading("BÀI 7. LAN TRUYỀN XUÔI VÀ CẬP NHẬT TRỌNG SỐ", level=1).paragraph_format.page_break_before = True

    doc.add_heading("Thiết lập bài toán", level=2)
    doan(doc, f"Kho ngữ liệu “{b7.KHO_NGU_LIEU}” có {len(tv)} ký tự khác nhau. Xếp theo thứ tự xuất hiện lần đầu (phân biệt hoa thường): " + ", ".join(f"{i + 1}: “{c}”" for i, c in enumerate(tv)) + ". Số ký tự khớp với kích thước đề cho: W_ax (2 × 6) → n_x = 6, n_a = 2; W_ya (6 × 2) → n_y = 6. Mỗi ký tự được mã hóa one-hot:")
    bang(doc, ["Ký tự"] + [f"“{c}”" for c in tv], [[f"x(“{c}”)"] + [int(v) for v in b7.one_hot(c, tv).ravel()] for c in tv])
    doan(doc, "Giả thiết (đề không ghi, dùng cấu hình RNN chuẩn như Bài 3):")
    gach_dau_dong(doc, "Hàm kích hoạt tầng ẩn tanh, tầng ra softmax; trạng thái ban đầu a⟨0⟩ = [0, 0]ᵀ.")
    gach_dau_dong(doc, f"Chuỗi vào “{b7.CHUOI_VAO}”: x⟨1⟩ = “G”, x⟨2⟩ = “o”, x⟨3⟩ = “o”; chỉ có đầu ra sau ký tự cuối (many-to-one), nhãn thật y = one-hot(“d”).")
    gach_dau_dong(doc, f"b_a = {so(b7.B_A, 2)} cho mọi nơ-ron ẩn: b_a = [0.65, 0.65]ᵀ; b_y = {so(b7.B_Y, 2)} cho mọi đầu ra: b_y = [0.65, …, 0.65]ᵀ (6 phần tử). Cả hai được cập nhật như các trọng số khác.")
    gach_dau_dong(doc, "Số liệu được tính với độ chính xác đầy đủ, chỉ làm tròn khi trình bày (4 chữ số thập phân ở lan truyền xuôi, 6 chữ số ở gradient và trọng số mới).")

    doc.add_heading("a) Lan truyền xuôi và dự đoán", level=2)
    doan(doc, "Công thức tại mỗi bước:")
    cong_thuc(doc, "z_a⟨t⟩ = W_aa·a⟨t−1⟩ + W_ax·x⟨t⟩ + b_a,      a⟨t⟩ = tanh(z_a⟨t⟩)")
    doan(doc, "Vì x⟨t⟩ là one-hot nên W_ax·x⟨t⟩ chính là cột của W_ax ứng với ký tự đó (cột 1 cho “G”, cột 2 cho “o”).")
    w_aa = ts["W_aa"]
    for t in range(1, len(bn["x"]) + 1):
        a_truoc = bn["a"][t - 1].ravel()
        x_t = bn["x"][t - 1]
        c = tv[int(np.argmax(x_t))]
        wx = (ts["W_ax"] @ x_t).ravel()
        waa = w_aa @ a_truoc
        za = bn["z_a"][t - 1].ravel()
        a = bn["a"][t].ravel()
        doan_nhieu_phan(doc, [(f"Bước t = {t}, x⟨{t}⟩ = “{c}”:", True)])
        if t == 1:
            cong_thuc(doc, "W_aa·a⟨0⟩ = [0, 0]ᵀ")
        else:
            cong_thuc(doc, f"W_aa·a⟨{t - 1}⟩ = [{so(w_aa[0, 0], 2)}·{so(a_truoc[0])} + {so(w_aa[0, 1], 2)}·{so(a_truoc[1])};  {so(w_aa[1, 0], 2)}·{so(a_truoc[0])} + {so(w_aa[1, 1], 2)}·{so(a_truoc[1])}] = {vec(waa)}")
        cong_thuc(doc, f"z_a⟨{t}⟩ = {vec(waa)} + {vec(wx, 2)} + [0.65, 0.65]ᵀ = {vec(za)}")
        cong_thuc(doc, f"a⟨{t}⟩ = tanh({vec(za)}) = {vec(a)}")
    bang(doc, ["t", "x⟨t⟩", "W_aa·a⟨t−1⟩", "W_ax·x⟨t⟩", "z_a⟨t⟩", "a⟨t⟩"], [[t, f"“{tv[int(np.argmax(bn['x'][t - 1]))]}”", vec(w_aa @ bn["a"][t - 1]), vec(ts["W_ax"] @ bn["x"][t - 1], 2), vec(bn["z_a"][t - 1]), vec(bn["a"][t])] for t in range(1, 4)], do_rong=[0.8, 1.2, 3.6, 2.6, 3.6, 3.6], chu_nho=True)

    a3 = bn["a"][3].ravel()
    doan(doc, "Tầng ra tại bước cuối:")
    cong_thuc(doc, f"z_y = W_ya·a⟨3⟩ + b_y,   a⟨3⟩ = {vec(a3)},      ŷ = softmax(z_y),  ŷₖ = e^{{z_k}} / Σₗ e^{{z_l}}")
    ez = np.exp(bn["z_y"].ravel())
    cac_dong = []
    for k, c in enumerate(tv):
        w = ts["W_ya"][k]
        cac_dong.append([f"“{c}”", f"{so(w[0], 2)}·{so(a3[0])} + {so(w[1], 2)}·{so(a3[1])} + 0.65", so(bn["z_y"][k, 0]), so(ez[k]), so(bn["y_hat"][k, 0])])
    cac_dong.append(["Tổng", "", "", so(ez.sum()), so(bn["y_hat"].sum())])
    bang(doc, ["Ký tự", "Tính z_y,k", "z_y,k", "e^{z_y,k}", "ŷₖ"], cac_dong, chu_nho=True)
    cong_thuc(doc, f"ŷ = {vec(bn['y_hat'])}")
    cong_thuc(doc, f"L = −ln(ŷ_“d”) = −ln({so(bn['y_hat'][i_d, 0])}) = {so(kq['L'])}")
    hang = int((bn["y_hat"].ravel() > bn["y_hat"][i_d, 0]).sum()) + 1
    doan_nhieu_phan(doc, [("So sánh với ký tự mong đợi: ", True), (f"mạng dự đoán ký tự “{kq['du_doan']}” (xác suất lớn nhất {so(bn['y_hat'].max())}), trong khi ký tự mong đợi “d” chỉ có xác suất {so(bn['y_hat'][i_d, 0])}, đứng thứ {hang}/6 (thấp nhất). Dự đoán sai.", False)])
    doan(doc, "Giải thích:")
    gach_dau_dong(doc, "Trọng số là giá trị ban đầu, chưa được huấn luyện nên chưa chứa quy luật “Goo → d”; kết quả tương đương đoán ngẫu nhiên.")
    gach_dau_dong(doc, f"b_y như nhau ở mọi đầu ra nên không ảnh hưởng softmax; z_y chỉ do W_ya·a⟨3⟩ quyết định. Trạng thái ẩn bão hòa a⟨3⟩ ≈ {vec(a3, 2)} gần [1, 1]ᵀ, nên z_y,k ≈ tổng hai phần tử hàng k của W_ya + 0.65. Hàng của “y” có tổng lớn nhất (0.85 + 0.83 = 1.68), hàng của “d” nhỏ nhất (0.22 + 0.38 = 0.60).")
    gach_dau_dong(doc, f"L = {so(kq['L'])} lớn hơn cả mức đoán đều ln 6 = {so(np.log(6))}. Cần lan truyền ngược và cập nhật trọng số để tăng xác suất của “d”.")
    hinh(doc, b7.ve_xac_suat(kq), "Phân phối ŷ trên 6 ký tự trước và sau một bước cập nhật Gradient Descent")

    doc.add_heading("b) Lan truyền ngược qua thời gian (BPTT) và cập nhật trọng số", level=2)
    doan(doc, f"Áp dụng các công thức đã chứng minh ở Bài 4b với η = {b7.ETA}.")
    doan_nhieu_phan(doc, [("Bước 1 – gradient tại tầng ra: ", True), ("∂L/∂z_y = ŷ − y.", False)])
    dz = kq["dz_y"].ravel()
    bang(doc, ["Ký tự"] + [f"“{c}”" for c in tv], [["ŷ"] + [so(v) for v in bn["y_hat"].ravel()], ["y"] + [int(v) for v in kq["y"].ravel()], ["∂L/∂z_y = ŷ − y"] + [so(v, 6) for v in dz]], chu_nho=True)
    doan_nhieu_phan(doc, [("Bước 2 – gradient của W_ya và b_y: ", True), (f"∂L/∂W_ya = (ŷ − y)·a⟨3⟩ᵀ, với a⟨3⟩ᵀ = [{so(a3[0])}, {so(a3[1])}]; ∂L/∂b_y = ŷ − y.", False)])
    ma_tran(doc, "∂L/∂W_ya", kq["grad"]["W_ya"], 6, [f"“{c}”" for c in tv])
    ma_tran(doc, "∂L/∂b_y", kq["grad"]["b_y"], 6, [f"“{c}”" for c in tv])
    cb = {d["t"]: d for d in kq["cac_buoc"]}
    doan_nhieu_phan(doc, [("Bước 3 – gradient vào trạng thái ẩn cuối: ", True), ("∂L/∂a⟨3⟩ = W_yaᵀ·(ŷ − y):", False)])
    cot = ts["W_ya"].T
    for i in range(2):
        cong_thuc(doc, f"(∂L/∂a⟨3⟩)_{i + 1} = " + " + ".join(f"{so(cot[i, k], 2)}·({so(dz[k], 4)})" for k in range(6)) + f" = {so(cb[3]['da'][i, 0], 6)}")
    doan_nhieu_phan(doc, [("Bước 4 – truyền ngược qua t = 3, 2, 1: ", True), ("δ⟨t⟩ = ∂L/∂a⟨t⟩ ⊙ (1 − a⟨t⟩²), rồi ∂L/∂a⟨t−1⟩ = W_aaᵀ·δ⟨t⟩.", False)])
    bang(doc, ["t", "∂L/∂a⟨t⟩", "1 − a⟨t⟩²", "δ⟨t⟩", "∂L/∂a⟨t−1⟩ = W_aaᵀδ⟨t⟩"], [[t, vec(cb[t]["da"], 6), vec(1 - bn["a"][t] ** 2), vec(cb[t]["dz_a"], 6), vec(w_aa.T @ cb[t]["dz_a"], 6)] for t in (3, 2, 1)], do_rong=[0.8, 3.8, 3.0, 3.8, 4.2], chu_nho=True)
    doan(doc, "Gradient giảm nhanh khi đi ngược về các bước đầu vì 1 − a⟨t⟩² nhỏ (tanh bão hòa) – minh họa trực tiếp của vanishing gradient ở Bài 4c.")
    doan_nhieu_phan(doc, [("Bước 5 – đóng góp của từng bước vào W_ax, W_aa, b_a: ", True), ("δ⟨t⟩·x⟨t⟩ᵀ chỉ khác 0 ở cột của ký tự x⟨t⟩; δ⟨t⟩·a⟨t−1⟩ᵀ là tích ngoài 2 × 2.", False)])
    cac_dong = []
    for t in (3, 2, 1):
        c = tv[int(np.argmax(bn["x"][t - 1]))]
        j = tv.index(c)
        cac_dong.append([t, f"“{c}” (cột {j + 1})", vec(cb[t]["dW_ax"][:, j], 6), "[" + "; ".join(", ".join(so(v, 6) for v in hang_) for hang_ in cb[t]["dW_aa"]) + "]", vec(cb[t]["dz_a"], 6)])
    bang(doc, ["t", "Ký tự x⟨t⟩", "Cột khác 0 của δ⟨t⟩x⟨t⟩ᵀ", "δ⟨t⟩·a⟨t−1⟩ᵀ", "δ⟨t⟩ (đóng góp b_a)"], cac_dong, do_rong=[0.8, 2.2, 3.6, 5.4, 3.6], chu_nho=True)
    doan_nhieu_phan(doc, [("Bước 6 – cộng đóng góp qua các bước (trọng số dùng chung): ", True), ("∂L/∂W_ax = Σₜ δ⟨t⟩x⟨t⟩ᵀ, ∂L/∂W_aa = Σₜ δ⟨t⟩a⟨t−1⟩ᵀ, ∂L/∂b_a = Σₜ δ⟨t⟩. Cột 2 của ∂L/∂W_ax là tổng đóng góp của t = 2 và t = 3 (cùng ký tự “o”); cột 3–6 bằng 0 vì “d”, “b”, “y”, “e” không có trong chuỗi vào.", False)])
    ma_tran(doc, "∂L/∂W_ax", kq["grad"]["W_ax"], 6)
    ma_tran(doc, "∂L/∂W_aa", kq["grad"]["W_aa"], 6)
    ma_tran(doc, "∂L/∂b_a", kq["grad"]["b_a"], 6)

    doan_nhieu_phan(doc, [("Bước 7 – cập nhật: ", True), (f"W_new = W_old − η·∂L/∂W với η = {b7.ETA}. Ví dụ phần tử W_ya hàng “d”, cột 1: {so(ts['W_ya'][i_d, 0], 2)} − 0.1·({so(kq['grad']['W_ya'][i_d, 0], 6)}) = {so(kq['tham_so_moi']['W_ya'][i_d, 0], 6)}.", False)])
    moi = kq["tham_so_moi"]
    ma_tran(doc, "W_ax mới", moi["W_ax"], 6)
    ma_tran(doc, "W_aa mới", moi["W_aa"], 6)
    ma_tran(doc, "W_ya mới", moi["W_ya"], 6, [f"“{c}”" for c in tv])
    ma_tran(doc, "b_a mới", moi["b_a"], 6)
    ma_tran(doc, "b_y mới", moi["b_y"], 6, [f"“{c}”" for c in tv])

    doan_nhieu_phan(doc, [("Kiểm tra sau cập nhật: ", True), ("lan truyền xuôi lại “Goo” với trọng số mới.", False)])
    bn2 = kq["bo_nho_moi"]
    bang(doc, ["", "a⟨3⟩", "ŷ_“d”", "Ký tự dự đoán", "L"], [
        ["Trước cập nhật", vec(bn["a"][3]), so(bn["y_hat"][i_d, 0]), f"“{kq['du_doan']}”", so(kq["L"])],
        ["Sau 1 bước GD", vec(bn2["a"][3]), so(bn2["y_hat"][i_d, 0]), f"“{kq['du_doan_moi']}”", so(kq["L_moi"])],
    ], chu_nho=True)
    L_torch, sai_lech = b7.kiem_tra_pytorch()
    doan(doc, f"Sau một bước, xác suất của “d” tăng từ {so(bn['y_hat'][i_d, 0])} lên {so(bn2['y_hat'][i_d, 0])} và L giảm từ {so(kq['L'])} xuống {so(kq['L_moi'])}: trọng số đã thay đổi đúng hướng. Dự đoán vẫn là “{kq['du_doan_moi']}” vì một bước với η = 0.1 là chưa đủ, cần lặp lại nhiều bước huấn luyện. Thay đổi chủ yếu nằm ở W_ya và b_y (hàng “d” tăng, các hàng khác giảm); W_ax, W_aa, b_a thay đổi rất ít do vanishing gradient.")
    doan(doc, f"Đối chiếu bằng PyTorch autograd (float64): L = {so(L_torch, 6)}, sai lệch lớn nhất giữa gradient PyTorch và gradient tính tay là {sai_lech:.1e}.")


def phu_luc(doc):
    doc.add_page_break()
    doc.add_heading("PHỤ LỤC. MÃ NGUỒN", level=1)
    doan(doc, f"Toàn bộ mã nguồn nằm trong thư mục {THU_MUC.name} trên nhánh {NHANH} của kho: {REPO}")
    bang(doc, ["File", "Nội dung"], [
        ["rnn_co_ban.py", "Hàm dùng chung: one-hot, softmax, lan truyền xuôi, BPTT, cập nhật trọng số, lưu hình"],
        ["bai3_do_thi_tinh_toan.py", "Bài 3: vẽ đồ thị tính toán RNN trải theo thời gian"],
        ["bai4_lan_truyen_nguoc.py", "Bài 4: bảng kích thước, kiểm tra gradient bằng sai phân, khảo sát vanishing / exploding"],
        ["bai5_mlp_mo_phong_rnn.py", "Bài 5: dựng MLP cho cùng đầu ra với RNN, đếm tham số theo độ dài chuỗi"],
        ["bai7_goodbye.py", "Bài 7: lan truyền xuôi, BPTT, cập nhật trọng số cho “Goo” → “d”, đối chiếu PyTorch"],
        ["tao_bao_cao.py", "Sinh file báo cáo Word này"],
    ])
    doan(doc, "Cách chạy:")
    khoi_code(doc, "pip install -r requirements.txt\npython bai3_do_thi_tinh_toan.py\npython bai4_lan_truyen_nguoc.py\npython bai5_mlp_mo_phong_rnn.py\npython bai7_goodbye.py\npython tao_bao_cao.py")


def main():
    doc = Document()
    cai_dat_tai_lieu(doc)
    them_so_trang(doc)
    trang_bia(doc)
    muc_luc(doc)
    viet_bai1(doc)
    viet_bai2(doc)
    viet_bai3(doc)
    viet_bai4(doc)
    viet_bai5(doc)
    viet_bai6(doc)
    viet_bai7(doc)
    phu_luc(doc)
    duong_dan = THU_MUC.parent.parent / TEN_FILE
    doc.save(duong_dan)
    print("Da tao:", duong_dan.name)


if __name__ == "__main__":
    main()
