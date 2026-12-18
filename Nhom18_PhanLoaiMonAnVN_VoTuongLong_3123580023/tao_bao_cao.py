import json
from datetime import date

import numpy as np
from docx import Document
from docx.shared import Pt
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from sklearn.metrics import roc_auc_score

from cau_hinh import (BATCH, KIEN_NHAN, LABEL_SMOOTHING, NGUONG_TRUNG, SEED_CHIA, SO_EPOCH, THI_NGHIEM, THU_MUC_HINH,
                      THU_MUC_KET_QUA, TOC_DO_HOC, WEIGHT_DECAY)
from phan_tich import bang_tong_hop, doc_ket_qua, tra_loi_rq
from word_tien_ich import (THU_MUC, Cm, WD_ALIGN_PARAGRAPH, bang, cai_dat_tai_lieu, cat_logo, doan, dong_bia,
                           danh_so_tu_dau, gach_dau_dong, hinh, khoi_code, khung_trang, muc_luc, them_so_trang)

HO_TEN = "Võ Tường Long"
GIANG_VIEN = "Đỗ Như Tài"
MA_SV = "3123580023"
NHOM = "18"
TEN_DE_TAI = "Phân loại món ăn Việt Nam từ ảnh bằng CNN: so sánh transfer learning với huấn luyện từ đầu và vai trò của tăng cường dữ liệu"
TEN_FILE = "Nhom18_PhanLoaiMonAnVN_VoTuongLong_3123580023_BaoCao.docx"
NHANH = "DoAn_PhanLoaiMonAnVN"
REPO = "https://github.com/tuonglong1012/Mon_Hoc_Sau_DDU1231"
THU_MUC_RA = THU_MUC.parent.parent
TEN_CAU_HINH = {"E0": "E0 – CNN nhỏ (baseline)", "E1": "E1 – Full", "E2": "E2 – bỏ pretrained", "E3": "E3 – bỏ augmentation",
                "E4": "E4 – đóng băng backbone", "E5": "E5 – Full, 20% train", "E6": "E6 – bỏ pretrained, 20% train"}


def s(x, n=4):
    return f"{x:.{n}f}".replace("-", "−").replace(".", ",")


def ng(x):
    return f"{int(x):,}".replace(",", " ")


def tb_sd(tb, sd, n=4):
    return s(tb, n) if sd is None or np.isnan(sd) else f"{s(tb, n)} ± {s(sd, n)}"


def phan_tram(x, n=1):
    return f"{x * 100:.{n}f}%".replace(".", ",")


def tinh_auroc(ket_qua):
    auroc = {}
    for (ma, seed), k in ket_qua.items():
        logits = k["logits"].astype(np.float64)
        xac_suat = np.exp(logits - logits.max(1, keepdims=True))
        xac_suat /= xac_suat.sum(1, keepdims=True)
        auroc[(ma, seed)] = roc_auc_score(k["y"], xac_suat, multi_class="ovr", average="macro")
    return auroc


def auroc_tb(auroc, ma):
    gia_tri = np.array([v for (m, _), v in auroc.items() if m == ma])
    return gia_tri.mean(), (gia_tri.std(ddof=1) if len(gia_tri) > 1 else np.nan)


def trang_bia(doc):
    dong_bia(doc, "TRƯỜNG ĐẠI HỌC SÀI GÒN", 15, sau=2)
    dong_bia(doc, "KHOA TOÁN ỨNG DỤNG", 14)
    dong_bia(doc, "──────── o0o ────────", 12, dam=False, sau=14)
    doc.add_picture(str(cat_logo()), width=Cm(5))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    dong_bia(doc, "MÔN HỌC: HỌC SÂU (DEEP LEARNING)", 15, truoc=16, sau=16)
    dong_bia(doc, "BÁO CÁO ĐỀ TÀI MÔN HỌC", 20, sau=6)
    dong_bia(doc, f"NHÓM {NHOM}", 14, sau=10)
    dong_bia(doc, "PHÂN LOẠI MÓN ĂN VIỆT NAM TỪ ẢNH BẰNG CNN", 20)
    dong_bia(doc, "So sánh transfer learning với huấn luyện từ đầu", 15, sau=0)
    dong_bia(doc, "và vai trò của tăng cường dữ liệu", 15, sau=6)
    dong_bia(doc, "(Vietnamese Food Image Classification with CNN)", 13, dam=False, nghieng=True, sau=44)
    t = doc.add_table(rows=4, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (nhan, gt) in enumerate((("Giảng viên hướng dẫn:", GIANG_VIEN), ("Sinh viên thực hiện:", HO_TEN),
                                    ("Mã số sinh viên:", MA_SV),
                                    ("Mã nguồn:", f"github.com/tuonglong1012/Mon_Hoc_Sau_DDU1231\n(nhánh {NHANH})"))):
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
    dong_bia(doc, f"TP. Hồ Chí Minh, tháng {date.today().month} năm {date.today().year}", 13, dam=False,
             nghieng=True, truoc=70)
    doc.add_section(WD_SECTION.NEW_PAGE)
    bia = doc.sections[0]
    khung_trang(bia)
    bia.different_first_page_header_footer = True
    danh_so_tu_dau(doc.sections[1])


def chuong1(doc, tt):
    doc.add_heading("CHƯƠNG 1. GIỚI THIỆU", level=1)
    doc.add_heading("1.1. Bối cảnh và vấn đề", level=2)
    doan(doc, "Ẩm thực là một phần quan trọng của văn hóa và du lịch Việt Nam. Nhiều món có hình thức gần giống nhau "
              "(ví dụ các món nước dùng với bún, phở, hủ tiếu hoặc các loại bánh gói lá), nên người nước ngoài và cả "
              "người trong nước đôi khi khó gọi đúng tên món khi chỉ nhìn ảnh. Một hệ thống nhận dạng món ăn từ ảnh có thể "
              "hỗ trợ ứng dụng du lịch, gợi ý thực đơn, ghi nhật ký ăn uống và tra cứu thông tin dinh dưỡng.")
    doan(doc, "Bài toán đặt ra là phân loại ảnh chụp một món ăn Việt Nam vào một trong 30 lớp. Đây là bài toán phân loại "
              "nhiều lớp có độ khó đáng kể vì các lớp khác nhau chủ yếu ở chi tiết nhỏ (loại sợi, loại nhân, màu nước dùng), "
              "trong khi ảnh trong cùng một lớp thay đổi nhiều về góc chụp, ánh sáng và cách bày biện.")
    doc.add_heading("1.2. Mục tiêu và đối tượng sử dụng", level=2)
    doan(doc, "Đề tài không nhằm tìm mô hình tốt nhất tuyệt đối mà nhằm trả lời bằng số liệu hai câu hỏi thực tế khi xây dựng "
              "một bộ phân loại ảnh với dữ liệu vừa phải: có nên dùng trọng số pretrained hay không, và các thành phần "
              "như tăng cường dữ liệu hoặc fine-tune toàn bộ backbone đóng góp bao nhiêu. Kết quả hữu ích cho sinh viên và "
              "nhóm phát triển ứng dụng nhỏ, không có nhiều dữ liệu hay tài nguyên GPU.")
    doc.add_heading("1.3. Đầu vào, đầu ra và phạm vi", level=2)
    gach_dau_dong(doc, "Đầu vào: một ảnh màu của một món ăn (resize và cắt giữa về 224×224 điểm ảnh).")
    gach_dau_dong(doc, "Đầu ra: xác suất của 30 lớp món ăn; nhãn dự đoán là lớp có xác suất lớn nhất (kèm 5 lớp cao nhất).")
    gach_dau_dong(doc, "Phạm vi: 30 món trong tập 30VNFoods, mỗi ảnh một nhãn; không nhận dạng nhiều món trong cùng một ảnh, "
                       "không ước lượng khẩu phần, không phát hiện ảnh không phải món ăn.")
    doc.add_heading("1.4. Câu hỏi nghiên cứu và giả thuyết", level=2)
    doan(doc, "Hai câu hỏi nghiên cứu (RQ) và ma trận thí nghiệm được xác lập trước khi huấn luyện:")
    bang(doc, ["RQ", "Câu hỏi", "Giả thuyết", "Thí nghiệm"], [
        ["RQ1", "Fine-tune ResNet-18 pretrained (ImageNet) có tăng Macro-F1 so với cùng ResNet-18 huấn luyện từ đầu không? "
                "Khoảng cách thay đổi thế nào khi chỉ còn 20% dữ liệu train?",
         "H1: pretrained cao hơn scratch. H1b: khoảng cách lớn hơn khi còn 20% dữ liệu.",
         "E1 so E2 (100% dữ liệu); E5 so E6 (20%); E0 làm mốc"],
        ["RQ2", "Tăng cường dữ liệu và fine-tune toàn bộ backbone (so với chỉ train lớp cuối) đóng góp bao nhiêu vào Macro-F1?",
         "H2a: augmentation làm tăng Macro-F1. H2b: fine-tune toàn bộ tốt hơn chỉ train head.",
         "E1 so E3 (augmentation); E1 so E4 (fine-tune)"],
    ], do_rong=[1.3, 6.3, 5.0, 3.4], chu_nho=True)
    doc.add_heading("1.5. Đóng góp", level=2)
    gach_dau_dong(doc, "Quy trình tách dữ liệu có loại ảnh lỗi và ảnh gần trùng giữa các tập (dHash), bảo đảm không rò rỉ sang tập test.")
    gach_dau_dong(doc, "Pipeline PyTorch hoàn chỉnh (dữ liệu, mô hình, huấn luyện, đánh giá, suy luận, demo) và 7 cấu hình thí nghiệm; "
                       "ba cấu hình chính chạy 3 seed.")
    gach_dau_dong(doc, "Phân tích định lượng cho từng RQ, kèm đường học, ma trận nhầm lẫn, F1 theo lớp và Grad-CAM.")
    gach_dau_dong(doc, "Ứng dụng demo Gradio nhận ảnh và trả về 5 món có xác suất cao nhất cùng vùng mô hình chú ý.")
    doan(doc, "Ghi chú: ResNet-18, trọng số ImageNet và bộ dữ liệu 30VNFoods là của bên thứ ba; đóng góp của báo cáo nằm ở thiết kế "
              "thí nghiệm, mã nguồn huấn luyện, phân tích và demo.")


def chuong2(doc):
    doc.add_heading("CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ NGHIÊN CỨU LIÊN QUAN", level=1)
    doc.add_heading("2.1. Mạng nơ-ron tích chập (CNN)", level=2)
    doan(doc, "CNN trích đặc trưng ảnh bằng các lớp tích chập: mỗi bộ lọc nhỏ trượt trên ảnh, dùng chung trọng số ở mọi vị trí, "
              "nên số tham số ít hơn mạng kết nối đầy đủ và đặc trưng bất biến theo phép tịnh tiến. Các lớp đầu học cạnh, màu, "
              "kết cấu; các lớp sâu học bộ phận và hình dạng đặc trưng của lớp đối tượng. Cuối mạng, đặc trưng được gộp "
              "(global average pooling) rồi đưa vào lớp tuyến tính cho ra điểm số của từng lớp, softmax chuyển điểm số thành xác suất.")
    doc.add_heading("2.2. ResNet-18", level=2)
    doan(doc, "ResNet [2] thêm kết nối tắt (shortcut): đầu ra của một khối là F(x) + x, nhờ đó gradient truyền ngược qua nhiều "
              "lớp dễ hơn và mạng sâu huấn luyện ổn định hơn. ResNet-18 gồm một lớp tích chập 7×7, các nhóm khối cơ bản "
              "(hai lớp tích chập 3×3 mỗi khối) với 64, 128, 256, 512 kênh, global average pooling và một lớp fc. "
              "Mạng có khoảng 11,2 triệu tham số, nhỏ gọn nên phù hợp huấn luyện trên một GPU T4 và chạy suy luận trên CPU. "
              "Chuẩn hóa theo lô (Batch Normalization) [10] được dùng sau mỗi lớp tích chập.")
    doc.add_heading("2.3. Transfer learning và fine-tuning", level=2)
    doan(doc, "Transfer learning tận dụng đặc trưng đã học từ bài toán nguồn. Với ảnh, các lớp đầu của CNN huấn luyện trên ImageNet [3] "
              "mang đặc trưng tổng quát (cạnh, kết cấu) dùng lại được cho bài toán khác [9]. Có hai cách dùng: (a) đóng băng "
              "backbone và chỉ huấn luyện lớp phân loại mới (feature extraction); (b) fine-tune toàn bộ mạng với tốc độ học nhỏ "
              "từ điểm khởi tạo pretrained. Đề tài so sánh cả hai cách với huấn luyện từ đầu (khởi tạo ngẫu nhiên).")
    doan(doc, "Nguồn trọng số: torchvision ResNet18_Weights.IMAGENET1K_V1 [12], huấn luyện trên ImageNet-1k.")
    doc.add_heading("2.4. Tăng cường dữ liệu (data augmentation)", level=2)
    doan(doc, "Augmentation tạo ra các biến thể ngẫu nhiên của ảnh huấn luyện (cắt ngẫu nhiên, lật ngang, đổi độ sáng, tương phản, "
              "bão hòa) nhằm giảm overfitting và tăng khả năng tổng quát hóa. Phép biến đổi chỉ áp dụng cho tập train; val và test "
              "chỉ resize, cắt giữa và chuẩn hóa.")
    doc.add_heading("2.5. Hàm mất mát, tối ưu và lịch học", level=2)
    gach_dau_dong(doc, "Cross-entropy có label smoothing 0,1 [7]: giảm độ tự tin quá mức của mô hình.")
    gach_dau_dong(doc, "AdamW [5]: tách weight decay khỏi bước cập nhật thích nghi, cho khả năng chính quy hóa tốt hơn Adam.")
    gach_dau_dong(doc, "OneCycleLR [6]: tốc độ học tăng nhanh lên giá trị lớn nhất rồi giảm dần về gần 0 trong một lần huấn luyện.")
    gach_dau_dong(doc, "Mixed precision (autocast + GradScaler) của PyTorch [8]: tính toán nửa độ chính xác trên GPU để nhanh hơn.")
    doc.add_heading("2.6. Grad-CAM", level=2)
    doan(doc, "Grad-CAM [4] cho biết vùng ảnh ảnh hưởng đến quyết định của mô hình: lấy gradient của điểm số lớp dự đoán theo bản đồ "
              "đặc trưng của khối tích chập cuối (layer4), lấy trung bình theo không gian để được trọng số từng kênh, "
              "cộng có trọng số các kênh rồi qua ReLU và phóng to lên kích thước ảnh.")
    doc.add_heading("2.7. Nghiên cứu liên quan", level=2)
    doan(doc, "Bộ dữ liệu 30VNFoods và bài báo đi kèm [1] công bố độ chính xác 77,54% (top-1) và 96,07% (top-5) trên tập test "
              "gốc; đây là mốc tham chiếu của đề tài. Bài báo đó và đề tài này khác nhau về mô hình và cách xử lý dữ liệu huấn luyện, "
              "nên so sánh chỉ mang tính tham khảo (xem mục 4.9).")


def chuong3(doc, tt, eda, chia):
    doc.add_heading("CHƯƠNG 3. DỮ LIỆU VÀ PHƯƠNG PHÁP", level=1)
    doc.add_heading("3.1. Bộ dữ liệu 30VNFoods", level=2)
    doan(doc, f"30VNFoods [1] gồm {ng(chia['tong_anh'])} ảnh của 30 món ăn Việt Nam, thu thập từ internet, có sẵn ba thư mục "
              "Train, Validate, Test. Bộ dữ liệu phát hành trên Kaggle [11] theo giấy phép CC BY-NC-SA 4.0 (dùng học thuật, "
              "phi thương mại, phải ghi nguồn), phù hợp mục đích của đề tài. Dữ liệu được gắn trực tiếp vào notebook Kaggle, "
              "không lưu về máy cá nhân.")
    doan(doc, f"Số ảnh theo tập gốc: Train {ng(chia['so_anh_theo_tap_goc']['train'])}, Validate {ng(chia['so_anh_theo_tap_goc']['val'])}, "
              f"Test {ng(chia['so_anh_theo_tap_goc']['test'])}.")
    doc.add_heading("3.2. Phân tích dữ liệu khám phá (EDA)", level=2)
    gach_dau_dong(doc, f"Phân bố lớp: sau khi lọc, lớp ít nhất trong tập train là {eda['train_it_nhat']['lop']} ({eda['train_it_nhat']['so']} ảnh), "
                       f"nhiều nhất là {eda['train_nhieu_nhat']['lop']} ({eda['train_nhieu_nhat']['so']} ảnh); tỉ lệ mất cân bằng "
                       f"khoảng {str(eda['ty_le_mat_can_bang']).replace('.', ',')} lần, mức vừa phải. Vì vậy Macro-F1 (trung bình F1 các lớp) "
                       "được chọn làm metric chính.")
    gach_dau_dong(doc, f"Kích thước ảnh: trung vị {eda['rong_trung_vi']:.0f}×{eda['cao_trung_vi']:.0f} điểm ảnh; chỉ "
                       f"{phan_tram(eda['ty_le_anh_nho_hon_224'])} ảnh có cạnh ngắn nhỏ hơn 224, cạnh ngắn nhỏ nhất là "
                       f"{eda['canh_ngan_nho_nhat']} điểm ảnh. Do đó resize về 224 hầu như không làm mất chi tiết.")
    gach_dau_dong(doc, "Chất lượng nhãn: ảnh thu từ internet nên có nhiễu (ảnh quảng cáo, món bày chung, ảnh gần giống giữa các lớp). "
                       "Lớp Bánh đúc được tác giả bộ dữ liệu ghi chú là nhiễu; đề tài giữ đủ 30 lớp để so sánh được với bài báo gốc "
                       "và phân tích riêng lớp này.")
    hinh(doc, THU_MUC_HINH / "phan_bo_lop.png", "Số ảnh mỗi lớp theo từng tập sau khi lọc.", rong=15)
    hinh(doc, THU_MUC_HINH / "anh_mau.png", "Ảnh mẫu của các lớp trong bộ dữ liệu.", rong=15)
    hinh(doc, THU_MUC_HINH / "kich_thuoc_anh.png", "Phân bố kích thước ảnh gốc.", rong=14)
    doc.add_heading("3.3. Loại ảnh lỗi, ảnh trùng và chống rò rỉ dữ liệu", level=2)
    ly_do = chia["ly_do_loai"]
    doan(doc, "Ảnh trùng hoặc gần trùng giữa tập train và test làm điểm test cao giả tạo. Đề tài kiểm tra từng ảnh bằng "
              f"dHash 64 bit (ảnh xám 9×8, so sánh điểm ảnh liền kề); hai ảnh được coi là gần trùng khi khoảng cách Hamming ≤ {NGUONG_TRUNG}. "
              "Khi hai ảnh trùng nhau, ảnh ở tập ưu tiên thấp hơn bị loại theo thứ tự giữ test, rồi validate, rồi train.")
    bang(doc, ["Lý do loại", "Số ảnh"], [
        ["Trùng giữa train với val hoặc test", ly_do["trung_train_val_test"]],
        ["Trùng trong nội bộ train", ly_do["trung_trong_train"]],
        ["Trùng giữa val và test", ly_do["trung_val_test"]],
        ["Trùng trong nội bộ val", ly_do["trung_trong_val"]],
        ["Tổng số ảnh bị loại", chia["so_anh_theo_tap"]["loai"]],
    ], do_rong=[10, 4])
    sl = chia["so_anh_theo_tap"]
    doan(doc, f"Kết quả: Train {ng(sl['train'])}, Validate {ng(sl['val'])}, Test {ng(sl['test'])} ảnh (Test giữ nguyên toàn bộ "
              f"{ng(sl['test'])} ảnh như bộ gốc, nên cùng tập đánh giá với bài báo). Trong riêng tập test còn {chia['trung_trong_test_giu_nguyen']} "
              "cặp ảnh gần trùng được giữ nguyên để không thay đổi tập đánh giá; mức ảnh hưởng tối đa dưới 0,4% số mẫu.")
    doan(doc, "Nguyên tắc sử dụng: mọi lựa chọn mô hình (chọn epoch tốt nhất, dừng sớm) chỉ dùng tập validation; tập test chỉ được "
              "chạy một lần để báo cáo kết quả cuối của từng thí nghiệm. Tập con 20% dữ liệu train cho E5, E6 được lấy phân tầng "
              f"theo lớp (seed {SEED_CHIA}), gồm {ng(tt['E5']['so_anh_train'])} ảnh.")
    hinh(doc, THU_MUC_HINH / "vi_du_trung_lap.png", "Ví dụ các cặp ảnh gần trùng bị loại.", rong=14)
    doc.add_heading("3.4. Tiền xử lý và tăng cường dữ liệu", level=2)
    bang(doc, ["Bước", "Train (có augmentation)", "Train (E3, không augmentation), Val, Test"], [
        ["Lưu đệm", "Resize cạnh ngắn về 256, cắt giữa 256×256, lưu mảng uint8", "Giống bên trái"],
        ["Biến đổi", "RandomResizedCrop 224 (scale 0,5–1,0); lật ngang ngẫu nhiên; ColorJitter (sáng 0,2; tương phản 0,2; bão hòa 0,2; sắc độ 0,02)", "Cắt giữa 224×224"],
        ["Chuẩn hóa", "Mean (0,485; 0,456; 0,406), std (0,229; 0,224; 0,225) của ImageNet", "Giống bên trái"],
    ], do_rong=[2.6, 8.0, 5.4], chu_nho=True)
    doc.add_heading("3.5. Kiến trúc mô hình", level=2)
    doan(doc, "Luồng xử lý: ảnh (3×224×224) → backbone CNN → véc-tơ đặc trưng → lớp tuyến tính 30 đầu ra → softmax.")
    bang(doc, ["Mô hình", "Cấu trúc", "Số tham số", "Khởi tạo"], [
        ["CNN nhỏ (E0)", "4 khối [Conv3×3–BN–ReLU]×2 + MaxPool, kênh 32, 64, 128, 256; global avg pool; Dropout 0,3; Linear 256→30",
         ng(tt['E0']['tong_tham_so']), "Ngẫu nhiên"],
        ["ResNet-18 (E1, E3, E5)", "ResNet-18 torchvision, thay fc 512→30; huấn luyện toàn bộ",
         ng(tt['E1']['tong_tham_so']), "ImageNet-1k"],
        ["ResNet-18 scratch (E2, E6)", "Như trên", ng(tt['E2']['tong_tham_so']), "Ngẫu nhiên"],
        ["ResNet-18 đóng băng (E4)", "Chỉ huấn luyện fc 512→30; các khối còn lại ở chế độ eval (BN dùng thống kê ImageNet)",
         f"{ng(tt['E4']['tham_so_huan_luyen'])} (huấn luyện)", "ImageNet-1k"],
    ], do_rong=[3.4, 7.6, 2.8, 2.2], chu_nho=True)
    doc.add_heading("3.6. Cấu hình huấn luyện", level=2)
    bang(doc, ["Thành phần", "Giá trị"], [
        ["Hàm mất mát", f"Cross-entropy, label smoothing {LABEL_SMOOTHING}".replace(".", ",")],
        ["Optimizer", f"AdamW, lr tối đa {TOC_DO_HOC:g}, weight decay {WEIGHT_DECAY}".replace(".", ",")],
        ["Lịch học", "OneCycleLR, 10% bước đầu tăng lr"],
        ["Batch / epoch", f"{BATCH} / tối đa {SO_EPOCH}"],
        ["Dừng sớm", f"Theo Macro-F1 trên validation, kiên nhẫn {KIEN_NHAN} epoch; lưu checkpoint tốt nhất theo validation"],
        ["Độ chính xác số", "Mixed precision (fp16) trên GPU"],
        ["Seed", "42, 43, 44 cho E1, E2, E3; seed 42 cho E0, E4, E5, E6"],
        ["Phần cứng", "Kaggle Notebook, GPU NVIDIA Tesla T4, PyTorch 2.11"],
    ], do_rong=[4, 12])
    doc.add_heading("3.7. Metric đánh giá", level=2)
    doan(doc, "Macro-F1 (chính), Accuracy (top-1), Top-5 accuracy, Balanced Accuracy, AUROC trung bình theo lớp (một-chống-tất-cả). "
              "Ngoài ra báo cáo số tham số, thời gian huấn luyện và độ trễ suy luận (một ảnh, GPU T4 và CPU của máy chủ Kaggle). "
              "Mức sử dụng bộ nhớ GPU (VRAM) chưa được đo.")
    doc.add_heading("3.8. Ma trận RQ – thí nghiệm và thiết kế ablation", level=2)
    doan(doc, "Mỗi thí nghiệm chỉ khác E1 (hoặc E2 với E6) ở một yếu tố, các phần còn lại cố định (cùng split, cùng cấu hình huấn luyện).")
    cac_dong = []
    for ma, c in THI_NGHIEM.items():
        cac_dong.append([ma, TEN_CAU_HINH[ma].split(" – ", 1)[1], {"E0": "–", "E1": "–", "E2": "pretrained", "E3": "augmentation",
                         "E4": "fine-tune", "E5": "lượng dữ liệu (20%)", "E6": "lượng dữ liệu (20%) so với E2"}[ma],
                         c["rq"], "42, 43, 44" if ma in ("E1", "E2", "E3") else "42"])
    bang(doc, ["Mã", "Thí nghiệm", "Thay đổi duy nhất", "RQ", "Seed"], cac_dong, do_rong=[1.2, 5.2, 5.4, 2.2, 2.0], chu_nho=True)
    doan(doc, "Ablation từ mô hình đầy đủ E1 gồm ba biến thể: bỏ pretrained (E2), bỏ augmentation (E3), đóng băng backbone (E4); "
              "thêm hai biến thể giảm dữ liệu (E5, E6) cho RQ1.")
    doc.add_heading("3.9. Tiêu chí kết luận", level=2)
    doan(doc, "Một giả thuyết được xem là ủng hộ khi hiệu Macro-F1 trung bình giữa hai cấu hình cùng dấu ở mọi seed chạy chung và lớn "
              "hơn hai lần độ lệch chuẩn của hiệu giữa các seed. Với cấu hình chỉ chạy một seed, kết luận chỉ mang tính chỉ báo. "
              "Với n = 3 seed, tiêu chí này không phải kiểm định thống kê chặt chẽ; các seed khác nhau ở khởi tạo và thứ tự dữ liệu "
              "nhưng dùng chung một lần chia dữ liệu. Ngưỡng định lượng này được chốt khi viết báo cáo; câu hỏi, giả thuyết và ma trận "
              "thí nghiệm đã chốt trước khi huấn luyện.")


def chuong4(doc, ket_qua, tt, rq, auroc, phan_tich, kq_e1):
    doc.add_heading("CHƯƠNG 4. THỰC NGHIỆM, KẾT QUẢ VÀ THẢO LUẬN", level=1)
    doc.add_heading("4.1. Môi trường thực nghiệm", level=2)
    doan(doc, f"Huấn luyện trên Kaggle (GPU {kq_e1['thiet_bi']}, PyTorch {kq_e1['phien_ban_torch']}). Máy cá nhân (Intel HD 520, không CUDA, RAM 8 GB) "
              "dùng để viết mã, phân tích và chạy demo suy luận trên CPU. Toàn bộ nhật ký từng epoch, kết quả và dự đoán test "
              "lưu trong thư mục ket_qua/ của mã nguồn.")
    doc.add_heading("4.2. Bảng kết quả trên tập test", level=2)
    cac_dong = []
    for ma, d in tt.items():
        au, au_sd = auroc_tb(auroc, ma)
        cac_dong.append([TEN_CAU_HINH[ma], int(d["so_seed"]), tb_sd(d["macro_f1_tb"], d["macro_f1_std"], 3), tb_sd(d["accuracy_tb"], d["accuracy_std"], 3),
                         s(d["balanced_accuracy_tb"], 3), s(d["top5_accuracy_tb"], 3), s(au, 3)])
    bang(doc, ["Cấu hình", "Số seed", "Macro-F1", "Accuracy", "Balanced Acc.", "Top-5", "AUROC"], cac_dong,
         do_rong=[3.9, 1.2, 2.5, 2.5, 1.6, 1.4, 1.9], chu_nho=True)
    doan(doc, "Giá trị ± là độ lệch chuẩn mẫu giữa các seed (chỉ có với E1, E2, E3).", nghieng=True, co=11)
    hinh(doc, THU_MUC_HINH / "so_sanh_thi_nghiem.png", "Macro-F1 trên tập test của các thí nghiệm (đường chấm: accuracy công bố của bài báo gốc).", rong=15)
    doc.add_heading("4.3. Chi phí huấn luyện và suy luận", level=2)
    cac_dong = []
    for ma, d in tt.items():
        cac_dong.append([TEN_CAU_HINH[ma], ng(d['tong_tham_so']), ng(d['tham_so_huan_luyen']),
                         s(d["epoch_tot_nhat_tb"], 1), s(d["phut_huan_luyen_tb"], 1), s(d["do_tre_ms_gpu"], 1), s(d["do_tre_ms_cpu"], 1)])
    bang(doc, ["Cấu hình", "Tổng tham số", "Tham số huấn luyện", "Epoch tốt nhất", "Phút huấn luyện", "Trễ GPU (ms)", "Trễ CPU (ms)"], cac_dong,
         do_rong=[4.2, 2.2, 2.2, 1.6, 1.8, 1.6, 1.6], chu_nho=True)
    doan(doc, "Phút huấn luyện là trung bình trên các seed, đo trên T4; độ trễ đo với một ảnh 224×224 (trung bình 30 lần sau khởi động). "
              "E3 dừng sớm nên thời gian ngắn hơn.", nghieng=True, co=11)
    doc.add_heading("4.4. Đường học và hiện tượng overfitting", level=2)
    hinh(doc, THU_MUC_HINH / "duong_hoc.png", "Loss train, loss validation và Macro-F1 validation theo epoch (seed 42).", rong=16)
    hinh(doc, THU_MUC_HINH / "train_val_accuracy.png", "Độ chính xác train và validation ở epoch tốt nhất.", rong=13)
    gap = {ma: d["khoang_cach_train_val_acc"] for ma, d in tt.items()}
    doan(doc, f"Khoảng cách accuracy train − validation ở epoch cuối: E1 {s(gap['E1'], 3)}, E3 (không augmentation) {s(gap['E3'], 3)}, "
              f"E5 (20% dữ liệu) {s(gap['E5'], 3)}. Bỏ augmentation hoặc giảm dữ liệu làm tăng khoảng cách, tức tăng overfitting. "
              f"E2 và E0 có khoảng cách nhỏ ({s(gap['E2'], 3)} và {s(gap['E0'], 3)}) vì còn underfit: accuracy train của chúng "
              "thấp do mô hình học chậm. Lưu ý accuracy train đo với augmentation nên thấp hơn accuracy train thực.")
    doan(doc, f"Ở E1 và E2, epoch tốt nhất là epoch cuối (trung bình {s(tt['E1']['epoch_tot_nhat_tb'], 1)} và {s(tt['E2']['epoch_tot_nhat_tb'], 1)} trên "
              "15 epoch) và đường Macro-F1 validation vẫn đi lên nhẹ; nghĩa là ngân sách 15 epoch chưa chắc đã đạt hội tụ hoàn toàn, "
              "đặc biệt với mô hình huấn luyện từ đầu. Vì mọi cấu hình dùng cùng ngân sách nên so sánh vẫn công bằng, nhưng khoảng "
              "cách giữa pretrained và scratch có thể nhỏ hơn nếu scratch được huấn luyện lâu hơn.")
    doc.add_heading("4.5. Trả lời RQ1: pretrained so với huấn luyện từ đầu", level=2)
    a, b, c20 = rq["RQ1"]["pretrained_vs_scratch_100"], rq["RQ1"]["pretrained_vs_scratch_20"], rq["RQ1"]["full_vs_cnn_nho"]
    bang(doc, ["So sánh", "Macro-F1 (A)", "Macro-F1 (B)", "Chênh lệch", "Chênh theo seed", "Kết luận"], [
        ["E1 (A) so E2 (B), 100% dữ liệu", s(a["tb_a"], 3), s(a["tb_b"], 3), "+" + s(a["chenh_tb"], 3),
         ", ".join("+" + s(v, 3) for v in a["chenh_theo_seed"]), "Ủng hộ H1"],
        ["E5 (A) so E6 (B), 20% dữ liệu", s(b["tb_a"], 3), s(b["tb_b"], 3), "+" + s(b["chenh_tb"], 3), "+" + s(b["chenh_theo_seed"][0], 3) + " (1 seed)",
         "Ủng hộ H1b (chỉ báo)"],
        ["E1 (A) so E0 (B), CNN nhỏ", s(c20["tb_a"], 3), s(c20["tb_b"], 3), "+" + s(c20["chenh_tb"], 3), "+" + s(c20["chenh_theo_seed"][0], 3) + " (1 seed)", "Tham khảo"],
    ], do_rong=[4.2, 2.0, 2.0, 1.9, 3.4, 2.5], chu_nho=True)
    ti_so = a["chenh_tb"] / a["std_chenh"]
    doan(doc, f"Với 100% dữ liệu, ResNet-18 pretrained cao hơn cùng mạng huấn luyện từ đầu {s(a['chenh_tb'], 3)} Macro-F1, hiệu dương ở cả "
              f"3 seed (độ lệch chuẩn của hiệu {s(a['std_chenh'], 3)}, tức chênh lệch bằng khoảng {ti_so:.0f} lần), thỏa tiêu chí ở mục 3.9: H1 được ủng hộ.")
    doan(doc, f"Khi chỉ còn 20% dữ liệu train ({ng(tt['E5']['so_anh_train'])} ảnh), pretrained mất {s(rq['RQ1']['mat_khi_con_20_pretrained']['chenh_tb'], 3)} Macro-F1 "
              f"(E1 → E5) còn mô hình từ đầu mất {s(rq['RQ1']['mat_khi_con_20_scratch']['chenh_tb'], 3)} (E2 → E6). Khoảng cách pretrained – scratch tăng từ "
              f"{s(a['chenh_tb'], 3)} lên {s(b['chenh_tb'], 3)}, tức gấp khoảng {b['chenh_tb'] / a['chenh_tb']:.1f} lần: H1b được ủng hộ. "
              "Bằng chứng này chỉ từ một seed nên chỉ là chỉ báo; tuy vậy độ lớn chênh lệch (0,33) lớn hơn nhiều dao động giữa các seed "
              "quan sát ở các cấu hình 100% dữ liệu (độ lệch chuẩn khoảng 0,005).")
    doan(doc, f"Quan sát thêm: CNN nhỏ tự thiết kế (E0, {s(c20['tb_b'], 3)}) gần bằng ResNet-18 huấn luyện từ đầu ({s(a['tb_b'], 3)}). "
              "Vì vậy lợi thế của E1 đến từ trọng số pretrained chứ không đến từ riêng kiến trúc ResNet-18 trong điều kiện dữ liệu và ngân sách này.")
    doc.add_heading("4.6. Trả lời RQ2: augmentation và fine-tune toàn bộ", level=2)
    g, h = rq["RQ2"]["dong_gop_augmentation"], rq["RQ2"]["dong_gop_fine_tune_toan_bo"]
    bang(doc, ["So sánh", "Macro-F1 (A)", "Macro-F1 (B)", "Chênh lệch", "Chênh theo seed", "Kết luận"], [
        ["E1 (A) so E3 (B), bỏ augmentation", s(g["tb_a"], 3), s(g["tb_b"], 3), "+" + s(g["chenh_tb"], 3),
         ", ".join("+" + s(v, 3) for v in g["chenh_theo_seed"]), "Ủng hộ H2a"],
        ["E1 (A) so E4 (B), chỉ train head", s(h["tb_a"], 3), s(h["tb_b"], 3), "+" + s(h["chenh_tb"], 3), "+" + s(h["chenh_theo_seed"][0], 3) + " (1 seed)", "Ủng hộ H2b (chỉ báo)"],
    ], do_rong=[4.4, 2.0, 2.0, 1.9, 3.3, 2.4], chu_nho=True)
    doan(doc, f"Augmentation đóng góp {s(g['chenh_tb'], 3)} Macro-F1 (hiệu dương ở cả 3 seed, độ lệch chuẩn của hiệu {s(g['std_chenh'], 3)}, "
              f"khoảng {g['chenh_tb'] / g['std_chenh']:.0f} lần): H2a được ủng hộ nhưng mức tăng khiêm tốn (khoảng 1,7 điểm phần trăm). "
              "Phù hợp với đường học: E3 đạt loss train thấp nhất nhưng validation phẳng sớm (epoch tốt nhất trung bình "
              f"{s(tt['E3']['epoch_tot_nhat_tb'], 1)}) và khoảng cách train – validation lớn nhất trong các cấu hình 100% dữ liệu.")
    doan(doc, f"Fine-tune toàn bộ backbone vượt chỉ train head {s(h['chenh_tb'], 3)} Macro-F1: H2b được ủng hộ (một seed). Đặc trưng ImageNet "
              "đóng băng đã cho 0,679, cao hơn cả mô hình huấn luyện từ đầu nhưng thấp hơn nhiều so với fine-tune; nghĩa là đặc trưng tổng quát hữu ích "
              "nhưng các lớp sâu cần điều chỉnh để phân biệt các món ăn có hình thức gần nhau.")
    doc.add_heading("4.7. Phân tích lỗi", level=2)
    hinh(doc, THU_MUC_HINH / "ma_tran_nham_lan_E1.png", "Ma trận nhầm lẫn của E1 (seed 42) trên tập test.", rong=14)
    cap = phan_tich["cap_nham_E1_seed42"][:6]
    bang(doc, ["Lớp thật", "Dự đoán nhầm", "Số ảnh", "Tỉ lệ trong lớp thật"],
         [[c["that"], c["du_doan"], c["so_anh"], phan_tram(c["ty_le"])] for c in cap], do_rong=[4.5, 4.5, 2.5, 4.0])
    doan(doc, "Các cặp nhầm nhiều đều là món có hình thức và nguyên liệu tương tự: bún riêu nhầm với bún bò Huế (nước dùng đỏ, "
              "topping gần giống); hủ tiếu và bánh canh (sợi và nước trong); phở với bún bò Huế; bánh chưng và bánh tét (cùng gói lá, "
              "khác hình dạng). Đây là các lỗi có thể giải thích được chứ không phải lỗi ngẫu nhiên.")
    f1 = phan_tich["f1_theo_lop"]
    yeu = phan_tich["lop_yeu_nhat_E1"]
    bang(doc, ["Lớp", "F1 của E1", "F1 của E2"], [[l, s(f1[l]["E1"], 3), s(f1[l]["E2"], 3)] for l in yeu], do_rong=[6, 4, 4])
    doan(doc, "Năm lớp yếu nhất của E1 (trung bình 3 seed): Banh canh, Hu tieu, Banh duc, Pho, Nem chua. Bánh đúc (F1 "
              f"{s(f1['Banh duc']['E1'], 3)}) đúng như ghi chú của tác giả bộ dữ liệu về nhiễu nhãn; mô hình pretrained vẫn tốt hơn "
              f"scratch rõ rệt ở lớp này (E2: {s(f1['Banh duc']['E2'], 3)}). Mọi lớp đều có F1 của E1 cao hơn E2.")
    hinh(doc, THU_MUC_HINH / "f1_theo_lop.png", "F1 theo lớp của E1 và E2 (trung bình 3 seed).", rong=15)
    hinh(doc, THU_MUC_HINH / "vi_du_dung_sai.png", "Ví dụ dự đoán đúng (hàng trên) và sai (hàng dưới) của E1.", rong=16)
    doc.add_heading("4.8. Grad-CAM", level=2)
    hinh(doc, THU_MUC_HINH / "grad_cam.png", "Grad-CAM của E1 (pretrained) và E2 (scratch) trên 3 ảnh đúng và 3 ảnh sai.", rong=11)
    doan(doc, "Với ảnh dự đoán đúng, cả hai mô hình chủ yếu tập trung vào vùng tô, nước dùng và topping (ví dụ bát phở), E1 cho vùng "
              "chú ý gọn hơn và độ tin cậy cao hơn (0,98–1,00 so với 0,66–0,90). Với ảnh sai, mô hình tập trung vào vùng có "
              "đặc trưng của lớp bị nhầm (nước dùng đỏ của bún bò Huế, sợi của hủ tiếu), cho thấy lỗi xuất phát từ độ giống nhau về "
              "hình thức chứ không phải do mô hình nhìn vào nền hoặc vật thể không liên quan. Đây là quan sát định tính trên vài ảnh, "
              "không dùng để khẳng định quan hệ nhân quả.")
    doc.add_heading("4.9. So sánh với bài báo gốc", level=2)
    doan(doc, f"Trên cùng tập Test gốc (5 040 ảnh), E1 đạt accuracy {phan_tram(tt['E1']['accuracy_tb'])} và top-5 "
              f"{phan_tram(tt['E1']['top5_accuracy_tb'])}, so với 77,54% và 96,07% của bài báo [1]. Hai kết quả khác nhau về mô hình, cách huấn luyện "
              "và việc loại ảnh trùng khỏi tập train, nên đây chỉ là mốc tham khảo, không khẳng định E1 vượt bài báo do thiết kế riêng. "
              "Đề tài không dùng hay tái lập mô hình SOTA.")
    doc.add_heading("4.10. Demo", level=2)
    doan(doc, "Ứng dụng demo (demo.py, Gradio) nhận ảnh người dùng tải lên, chạy ResNet-18 E1 bằng checkpoint PyTorch trên CPU, trả về 5 món có "
              f"xác suất cao nhất và bản đồ Grad-CAM. Độ trễ suy luận một ảnh trên CPU khoảng {s(tt['E1']['do_tre_ms_cpu'], 0)} ms (CPU máy chủ Kaggle). "
              "Kịch bản dùng: người dùng chụp món ăn trong 30 món được hỗ trợ và xem tên món gợi ý. Giới hạn: chỉ 30 lớp, "
              "ảnh một món, không có lớp “không phải món ăn” nên ảnh ngoài phạm vi vẫn bị gán vào một lớp. Cách chạy xem Phụ lục.")
    hinh(doc, THU_MUC_HINH / "demo_gradio.png", "Giao diện demo Gradio.", rong=15)


def chuong5(doc, rq, tt):
    a, b, g, h = (rq["RQ1"]["pretrained_vs_scratch_100"]["chenh_tb"], rq["RQ1"]["pretrained_vs_scratch_20"]["chenh_tb"],
                  rq["RQ2"]["dong_gop_augmentation"]["chenh_tb"], rq["RQ2"]["dong_gop_fine_tune_toan_bo"]["chenh_tb"])
    doc.add_heading("CHƯƠNG 5. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", level=1)
    doc.add_heading("5.1. Kết luận theo câu hỏi nghiên cứu", level=2)
    gach_dau_dong(doc, f"RQ1: Fine-tune ResNet-18 pretrained cao hơn huấn luyện từ đầu {s(a, 3)} Macro-F1 với 100% dữ liệu (E1 {s(tt['E1']['macro_f1_tb'], 3)} "
                       f"so E2 {s(tt['E2']['macro_f1_tb'], 3)}), nhất quán ở 3 seed; với 20% dữ liệu khoảng cách tăng lên {s(b, 3)} (một seed). "
                       "Dữ liệu càng ít, trọng số pretrained càng quan trọng.")
    gach_dau_dong(doc, f"RQ2: Augmentation đóng góp {s(g, 3)} Macro-F1 (nhất quán ở 3 seed), nhỏ hơn nhiều so với pretrained; fine-tune toàn bộ "
                       f"vượt chỉ train head {s(h, 3)} (một seed).")
    gach_dau_dong(doc, f"Mô hình đầy đủ E1 đạt Macro-F1 {s(tt['E1']['macro_f1_tb'], 3)} ± {s(tt['E1']['macro_f1_std'], 3)} và accuracy "
                       f"{phan_tram(tt['E1']['accuracy_tb'])} trên 5 040 ảnh test gốc, suy luận khoảng {s(tt['E1']['do_tre_ms_cpu'], 0)} ms/ảnh trên CPU.")
    doc.add_heading("5.2. Đóng góp", level=2)
    doan(doc, "Báo cáo cung cấp một so sánh có kiểm soát (cùng split, cùng ngân sách, mỗi lần đổi một yếu tố) kèm lọc ảnh trùng, "
              "mã tái lập được, phân tích lỗi và demo. Kết quả không mới về mặt phương pháp nhưng cho số liệu cụ thể cho 30 món ăn Việt Nam.")
    doc.add_heading("5.3. Hạn chế", level=2)
    for van_ban in (
            "Chỉ dùng một lần chia dữ liệu; độ lệch chuẩn giữa các seed không phản ánh biến động do chia dữ liệu khác.",
            "E0, E4, E5, E6 chỉ chạy một seed nên kết luận dựa trên chúng (nhất là RQ1 ở mức 20% dữ liệu và RQ2 về fine-tune) chỉ là chỉ báo.",
            "Ngân sách 15 epoch cố định; E1 và E2 đạt tốt nhất ở epoch cuối nên có thể chưa hội tụ, đặc biệt với huấn luyện từ đầu.",
            "Chưa dò siêu tham số riêng cho từng cấu hình (dùng chung một bộ siêu tham số), chưa đo VRAM, chưa kiểm tra trên dữ liệu ngoài bộ 30VNFoods.",
            "Tập test còn 18 cặp ảnh gần trùng nội bộ (giữ nguyên để không đổi tập đánh giá); nhãn nhiễu ở một số lớp (Bánh đúc).",
            "Chưa thử mô hình lớn hơn hay kiến trúc khác (EfficientNet, ViT) nên chưa so sánh với SOTA."):
        gach_dau_dong(doc, van_ban)
    doc.add_heading("5.4. Hướng phát triển", level=2)
    for van_ban in (
            "Thêm lớp “không phải món ăn” và hiệu chỉnh độ tin cậy để demo từ chối ảnh ngoài phạm vi.",
            "Thử mô hình lớn hơn, fine-tune theo từng tầng (tốc độ học khác nhau) và tăng epoch cho huấn luyện từ đầu.",
            "Làm sạch nhãn các lớp nhiễu và gộp hoặc bổ sung dữ liệu cho các cặp dễ nhầm (bún riêu – bún bò Huế, hủ tiếu – bánh canh).",
            "Chạy nhiều seed và nhiều cách chia dữ liệu cho mọi cấu hình; kiểm tra trên ảnh chụp thực tế bằng điện thoại."):
        gach_dau_dong(doc, van_ban)


def tai_lieu_tham_khao(doc):
    doc.add_heading("TÀI LIỆU THAM KHẢO", level=1)
    cac_muc = [
        "30VNFoods: A Dataset for Vietnamese Foods Recognition. IEEE Xplore, tài liệu 9530774. https://ieeexplore.ieee.org/abstract/document/9530774 (mã tác giả: https://github.com/ds4v/30VNFoods).",
        "K. He, X. Zhang, S. Ren, J. Sun. Deep Residual Learning for Image Recognition. CVPR, 2016.",
        "J. Deng, W. Dong, R. Socher, L.-J. Li, K. Li, L. Fei-Fei. ImageNet: A Large-Scale Hierarchical Image Database. CVPR, 2009.",
        "R. R. Selvaraju et al. Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization. ICCV, 2017.",
        "I. Loshchilov, F. Hutter. Decoupled Weight Decay Regularization. ICLR, 2019.",
        "L. N. Smith, N. Topin. Super-Convergence: Very Fast Training of Neural Networks Using Large Learning Rates. 2018.",
        "C. Szegedy et al. Rethinking the Inception Architecture for Computer Vision (label smoothing). CVPR, 2016.",
        "A. Paszke et al. PyTorch: An Imperative Style, High-Performance Deep Learning Library. NeurIPS, 2019.",
        "J. Yosinski, J. Clune, Y. Bengio, H. Lipson. How Transferable Are Features in Deep Neural Networks? NeurIPS, 2014.",
        "S. Ioffe, C. Szegedy. Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift. ICML, 2015.",
        "Bộ dữ liệu Vietnamese Foods (30VNFoods) trên Kaggle: https://www.kaggle.com/datasets/quandang/vietnamese-foods, giấy phép CC BY-NC-SA 4.0.",
        "Trọng số torchvision ResNet18_Weights.IMAGENET1K_V1 (thư viện torchvision của PyTorch).",
        "A. Abid et al. Gradio: Hassle-Free Sharing and Testing of ML Models in the Wild. 2019 (arXiv:1906.02569).",
        "N. Krawetz. Kind of Like That (thuật toán dHash). Blog Hacker Factor, 2013.",
        "Công cụ AI: Claude (Anthropic) hỗ trợ viết mã nguồn và soạn báo cáo; sinh viên kiểm tra, chạy thí nghiệm và chịu trách nhiệm về nội dung.",
    ]
    for i, m in enumerate(cac_muc, 1):
        doan(doc, f"[{i}] {m}")


def thanh_vien(doc):
    doc.add_heading("BẢNG THÀNH VIÊN", level=1)
    bang(doc, ["Họ tên", "MSSV", "Vai trò", "Công việc đã làm", "Đóng góp"], [
        [HO_TEN, MA_SV, "Nhóm trưởng (nhóm 1 người)",
         "Chọn đề tài và dữ liệu, thiết kế RQ và ma trận thí nghiệm, tách dữ liệu và EDA, viết pipeline PyTorch, huấn luyện trên Kaggle, "
         "phân tích kết quả, demo, báo cáo, slide, poster", "100%"],
    ], do_rong=[2.8, 2.6, 2.6, 6.2, 1.8], chu_nho=True)
    doan(doc, "Mã nguồn và báo cáo được viết với hỗ trợ của công cụ AI (Claude); sinh viên chịu trách nhiệm về thiết kế thí nghiệm, "
              "kết quả và kết luận.")


def phu_luc(doc):
    doc.add_heading("PHỤ LỤC. MÃ NGUỒN VÀ TÁI LẬP", level=1)
    doan(doc, f"Mã nguồn nằm trong thư mục {THU_MUC.name} trên nhánh {NHANH} của kho {REPO}. Dữ liệu và checkpoint không đưa lên GitHub.")
    bang(doc, ["File", "Nội dung"], [
        ["cau_hinh.py", "Hằng số, siêu tham số, ma trận thí nghiệm E0–E6, kế hoạch seed, tên món hiển thị"],
        ["tach_du_lieu.py", "Liệt kê ảnh, kiểm ảnh lỗi, lọc trùng dHash, chia tập, tập con 20%"],
        ["eda.py", "Phân bố lớp, kích thước ảnh, ảnh mẫu, ví dụ trùng lặp"],
        ["du_lieu.py", "Bộ nhớ đệm ảnh 256×256, Dataset, augmentation"],
        ["mo_hinh.py", "CNN nhỏ, ResNet-18 (pretrained, scratch, đóng băng)"],
        ["huan_luyen.py", "Vòng huấn luyện, dừng sớm, checkpoint, nhật ký CSV, đo độ trễ"],
        ["danh_gia.py", "Accuracy, Macro-F1, Balanced Accuracy, Top-5, ma trận nhầm lẫn"],
        ["chay_thi_nghiem.py", "Chạy thí nghiệm theo mã và seed, tổng hợp kết quả"],
        ["phan_tich.py", "Bảng mean ± std, trả lời RQ, đường học, ma trận nhầm lẫn, F1 theo lớp"],
        ["grad_cam.py", "Ví dụ đúng sai và Grad-CAM"],
        ["suy_luan.py", "Suy luận một hoặc nhiều ảnh bằng checkpoint"],
        ["demo.py", "Ứng dụng Gradio"],
        ["tao_bao_cao.py, word_tien_ich.py", "Sinh báo cáo Word này từ nhật ký thí nghiệm"],
        ["tao_slide_poster.py", "Sinh slide và poster"],
        ["kaggle/", "Notebook (kernel) Kaggle chạy tách dữ liệu và huấn luyện"],
    ], do_rong=[5, 11], chu_nho=True)
    doan(doc, "Cách chạy:")
    khoi_code(doc, "pip install -r requirements.txt\npython tach_du_lieu.py --du_lieu <thu_muc_dataset>\npython chay_thi_nghiem.py --du_lieu <thu_muc_dataset>\n"
                   "python phan_tich.py\npython grad_cam.py\npython suy_luan.py anh.jpg\npython demo.py\npython tao_bao_cao.py")
    doan(doc, "Checkpoint (E1 seed 42, khoảng 43 MB) và toàn bộ checkpoint được đính kèm trong tệp nộp hoặc theo liên kết nêu trong README.md.")


def main():
    ket_qua = doc_ket_qua()
    tt = {d.ma: d for _, d in bang_tong_hop(ket_qua).iterrows()}
    rq = tra_loi_rq(ket_qua)
    auroc = tinh_auroc(ket_qua)
    phan_tich = json.load(open(THU_MUC_KET_QUA / "phan_tich.json", encoding="utf-8"))
    eda = json.load(open(THU_MUC / "du_lieu_chia" / "thong_ke_eda.json", encoding="utf-8"))
    chia = json.load(open(THU_MUC / "du_lieu_chia" / "thong_ke_chia.json", encoding="utf-8"))
    doc = Document()
    cai_dat_tai_lieu(doc)
    them_so_trang(doc)
    trang_bia(doc)
    muc_luc(doc)
    chuong1(doc, tt)
    chuong2(doc)
    chuong3(doc, tt, eda, chia)
    chuong4(doc, ket_qua, tt, rq, auroc, phan_tich, ket_qua[("E1", 42)])
    chuong5(doc, rq, tt)
    tai_lieu_tham_khao(doc)
    thanh_vien(doc)
    phu_luc(doc)
    duong_dan = THU_MUC_RA / TEN_FILE
    doc.save(duong_dan)
    print("Da tao:", duong_dan.name)


if __name__ == "__main__":
    main()
