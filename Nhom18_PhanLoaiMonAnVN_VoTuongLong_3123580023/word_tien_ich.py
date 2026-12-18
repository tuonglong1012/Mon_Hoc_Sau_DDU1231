from pathlib import Path

from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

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
        h.paragraph_format.page_break_before = ten == "Heading 1"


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

