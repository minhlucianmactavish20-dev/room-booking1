import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_deck(is_dark=True, output_filename="BaoCao_Task1_Nhom5_Web5.pptx"):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    if is_dark:
        erd_img = os.path.join(base_dir, "erd_dark.png")
        rel_img = os.path.join(base_dir, "relational_dark.png")
        db_img = os.path.join(base_dir, "db_dark.png")
        BG_COLOR = RGBColor(15, 23, 42)        # #0f172a Deep Slate Navy
        CARD_BG = RGBColor(30, 41, 59)         # #1e293b Card Navy
        CARD_BORDER = RGBColor(51, 65, 85)     # #334155
        CYAN = RGBColor(0, 242, 254)           # #00f2fe Accent Cyan
        BLUE = RGBColor(56, 189, 248)          # #38bdf8 Sky Blue
        EMERALD = RGBColor(16, 185, 129)       # #10b981
        PURPLE = RGBColor(168, 85, 247)        # #a855f7
        TEXT_MAIN = RGBColor(248, 250, 252)    # #f8fafc White
        TEXT_MUTED = RGBColor(148, 163, 184)   # #94a3b8 Slate Muted
    else:
        erd_img = os.path.join(base_dir, "erd_white.png")
        rel_img = os.path.join(base_dir, "relational_white.png")
        db_img = os.path.join(base_dir, "db_white.png")
        BG_COLOR = RGBColor(248, 250, 252)     # #f8fafc Light
        CARD_BG = RGBColor(255, 255, 255)      # White
        CARD_BORDER = RGBColor(226, 232, 240)  # #e2e8f0
        CYAN = RGBColor(2, 132, 199)           # #0284c7 Sky
        BLUE = RGBColor(3, 105, 161)           # #0369a1
        EMERALD = RGBColor(5, 150, 105)        # #059669
        PURPLE = RGBColor(126, 34, 206)        # #7e22ce
        TEXT_MAIN = RGBColor(15, 23, 42)       # #0f172a Dark Navy
        TEXT_MUTED = RGBColor(71, 85, 105)     # #475569 Slate Muted

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    def add_background(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_COLOR
        bg.line.fill.background()
        return bg

    def add_header(slide, tag_text, title_text):
        tag_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.35))
        tf_tag = tag_box.text_frame
        tf_tag.word_wrap = True
        tf_tag.margin_left = tf_tag.margin_top = tf_tag.margin_right = tf_tag.margin_bottom = 0
        p_tag = tf_tag.paragraphs[0]
        p_tag.text = tag_text.upper()
        p_tag.font.name = "Segoe UI"
        p_tag.font.size = Pt(11)
        p_tag.font.bold = True
        p_tag.font.color.rgb = CYAN

        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.75), Inches(11.7), Inches(0.6))
        tf_title = title_box.text_frame
        tf_title.word_wrap = True
        tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
        p_title = tf_title.paragraphs[0]
        p_title.text = title_text
        p_title.font.name = "Segoe UI"
        p_title.font.size = Pt(22)
        p_title.font.bold = True
        p_title.font.color.rgb = TEXT_MAIN

    # ==========================================
    # SLIDE 1: TIÊU ĐỀ
    # ==========================================
    s1 = prs.slides.add_slide(blank_layout)
    add_background(s1)

    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.2), Inches(3.2), Inches(0.45))
    badge.fill.solid()
    badge.fill.fore_color.rgb = CARD_BG
    badge.line.color.rgb = CYAN
    badge.line.width = Pt(1.5)
    tb = badge.text_frame
    p = tb.paragraphs[0]
    p.text = "ĐỒ ÁN PHÁT TRIỂN ỨNG DỤNG WEB"
    p.font.name = "Segoe UI"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = CYAN
    p.alignment = PP_ALIGN.CENTER

    t1_box = s1.shapes.add_textbox(Inches(0.8), Inches(1.85), Inches(11.7), Inches(1.6))
    tf1 = t1_box.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    p1.text = "HỆ THỐNG ĐẶT LỊCH PHÒNG HỌC & LAB"
    p1.font.name = "Segoe UI"
    p1.font.size = Pt(36)
    p1.font.bold = True
    p1.font.color.rgb = TEXT_MAIN

    p1_sub = tf1.add_paragraph()
    p1_sub.text = "CÓ KIỂM TRA XUNG ĐỘT TỰ ĐỘNG (WEB 5 - NHÓM 5)"
    p1_sub.font.name = "Segoe UI"
    p1_sub.font.size = Pt(22)
    p1_sub.font.bold = True
    p1_sub.font.color.rgb = BLUE

    t1_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(3.8), Inches(11.7), Inches(2.9))
    t1_card.fill.solid()
    t1_card.fill.fore_color.rgb = CARD_BG
    t1_card.line.color.rgb = CARD_BORDER
    t1_card.line.width = Pt(1.5)

    tc_tf = t1_card.text_frame
    tc_tf.word_wrap = True
    tc_tf.margin_left = Inches(0.4)
    tc_tf.margin_top = Inches(0.3)

    p_c1 = tc_tf.paragraphs[0]
    p_c1.text = "BÁO CÁO CHUYÊN ĐỀ PHÂN VIỆC: TASK 1"
    p_c1.font.name = "Segoe UI"
    p_c1.font.size = Pt(18)
    p_c1.font.bold = True
    p_c1.font.color.rgb = EMERALD

    items = [
        "Mô hình hóa CSDL hoàn chỉnh: Sơ đồ ERD thực thể kết hợp, Lược đồ quan hệ & Database Diagram",
        "Lập trình cấu trúc Models: Room, Booking, User, Profile & Waitlist",
        "Xác thực phân quyền đa vai trò (RBAC): Sinh viên, Giảng viên (Người duyệt), Quản trị viên",
        "Pipeline tự động nạp dữ liệu mẫu (Seed Data) phòng học & tài khoản kiểm thử",
        "Kịch bản Live Demo chuẩn bị cho buổi báo cáo nghiệm thu"
    ]
    for it in items:
        p_item = tc_tf.add_paragraph()
        p_item.text = f"•  {it}"
        p_item.font.name = "Segoe UI"
        p_item.font.size = Pt(13.5)
        p_item.font.color.rgb = TEXT_MAIN
        p_item.space_before = Pt(8)

    # ==========================================
    # SLIDE 2: MỤC TIÊU & PHẠM VI
    # ==========================================
    s2 = prs.slides.add_slide(blank_layout)
    add_background(s2)
    add_header(s2, "Phân việc Nhóm 5 — Task 1", "Mục tiêu, Phạm vi & Trách nhiệm bàn giao")

    cards_data = [
        ("1. CƠ SỞ DỮ LIỆU & ERD", CYAN, [
            "Mô hình ERD thực thể quan hệ đầy đủ thuộc tính.",
            "Lược đồ quan hệ (Relational Schema) toàn vẹn khóa ngoại.",
            "Database Diagram vật lý SQL đồng bộ.",
            "Ràng buộc CheckConstraint: end_time > start_time.",
            "Khóa đệ quy (parent_booking) phục vụ đặt lịch lặp."
        ]),
        ("2. XÁC THỰC & PHÂN QUYỀN", EMERALD, [
            "Xác thực đa kênh: Form Django + REST API Nexus.",
            "Mở rộng User Model qua Profile liên kết 1-1.",
            "3 vai trò rõ rệt: Sinh viên, Giảng viên, Quản trị viên.",
            "Chức năng đổi mật khẩu tức thì và giữ phiên làm việc."
        ]),
        ("3. SEED DỮ LIỆU & SẴN SÀNG", PURPLE, [
            "Script tự động init_admin_and_data.py chạy khi build.",
            "Khởi tạo sẵn 3 tài khoản chuẩn cho 3 vai trò.",
            "Khởi tạo 8 phòng học & Lab thực tế kèm thiết bị.",
            "Sẵn sàng 100% dữ liệu để bàn giao cho Task 2, 3, 4, 5."
        ])
    ]

    for idx, (title, color, bullets) in enumerate(cards_data):
        left = Inches(0.8 + idx * 4.0)
        card = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(1.8), Inches(3.7), Inches(4.8))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = color
        card.line.width = Pt(1.5)

        ctf = card.text_frame
        ctf.word_wrap = True
        ctf.margin_left = ctf.margin_right = Inches(0.25)
        ctf.margin_top = Inches(0.3)

        cp1 = ctf.paragraphs[0]
        cp1.text = title
        cp1.font.name = "Segoe UI"
        cp1.font.size = Pt(15.5)
        cp1.font.bold = True
        cp1.font.color.rgb = color

        for b in bullets:
            bp = ctf.add_paragraph()
            bp.text = f"✔  {b}"
            bp.font.name = "Segoe UI"
            bp.font.size = Pt(12)
            bp.font.color.rgb = TEXT_MAIN
            bp.space_before = Pt(12)

    # ==========================================
    # SLIDE 3: SƠ ĐỒ THỰC THỂ QUAN HỆ (MÔ HÌNH ER) - CLEAN TITLE
    # ==========================================
    s3 = prs.slides.add_slide(blank_layout)
    add_background(s3)
    add_header(s3, "Mô hình Dữ liệu Cốt lõi", "Sơ đồ Thực thể Quan hệ (ERD) của Hệ thống")
    s3.shapes.add_picture(erd_img, Inches(0.8), Inches(1.4), Inches(11.733), Inches(5.8))

    # ==========================================
    # SLIDE 4: LƯỢC ĐỒ QUAN HỆ (RELATIONAL SCHEMA)
    # ==========================================
    s4 = prs.slides.add_slide(blank_layout)
    add_background(s4)
    add_header(s4, "Cơ chế Quan hệ & Toàn vẹn", "Lược đồ Quan hệ (Relational Schema) & Khóa Ngoại")
    s4.shapes.add_picture(rel_img, Inches(0.8), Inches(1.4), Inches(11.733), Inches(5.8))

    # ==========================================
    # SLIDE 5: DATABASE DIAGRAMS (LƯỢC ĐỒ VẬT LÝ SQL)
    # ==========================================
    s5 = prs.slides.add_slide(blank_layout)
    add_background(s5)
    add_header(s5, "Lược đồ Vật lý Database", "Database Diagrams (Mô hình Bảng CSDL SQL)")
    s5.shapes.add_picture(db_img, Inches(0.8), Inches(1.4), Inches(11.733), Inches(5.8))

    # ==========================================
    # SLIDE 6: CHUẨN HÓA CSDL 3NF & RÀNG BUỘC TOÀN VẸN
    # ==========================================
    s6 = prs.slides.add_slide(blank_layout)
    add_background(s6)
    add_header(s6, "Chuẩn hóa CSDL & Toàn vẹn Dữ liệu", "Phân tích Chuẩn hóa 3NF & Các Ràng buộc Toàn vẹn (Constraints)")

    col_w = Inches(5.7)
    b1 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), col_w, Inches(5.2))
    b1.fill.solid()
    b1.fill.fore_color.rgb = CARD_BG
    b1.line.color.rgb = CYAN
    b1.line.width = Pt(1.5)
    tf1 = b1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_right = Inches(0.25)
    tf1.margin_top = Inches(0.25)
    p = tf1.paragraphs[0]
    p.text = "📐 QUÁ TRÌNH CHUẨN HÓA CSDL ĐẠT 3NF"
    p.font.name = "Segoe UI"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = CYAN

    schemas = [
        "Đạt chuẩn 1NF (First Normal Form): Triệt tiêu hoàn toàn thuộc tính đa trị. Danh mục thiết bị được tách riêng thành bảng trung gian PHONG_THIETBI có trường số lượng quantity thay vì lưu text gộp.",
        "Đạt chuẩn 2NF (Second Normal Form): Toàn bộ thuộc tính không khóa phụ thuộc hàm đầy đủ vào khóa chính. Bảng PHONG_THIETBI có SOLUONG phụ thuộc vào cả cặp (MAPHONG, MATB).",
        "Đạt chuẩn 3NF (Third Normal Form): Triệt tiêu hoàn toàn phụ thuộc bắc cầu (transitive dependency):",
        "  • Tách riêng bảng VAITRO: Quản lý ma trận phân quyền chuẩn mực RBAC.",
        "  • Tách riêng HANGCHO: Hàng đợi độc lập không làm phình to bảng DATPHONG.",
        "  • Khóa đệ quy MADAT_GOC: Hỗ trợ đặt lịch lặp cả kỳ an toàn."
    ]
    for it in schemas:
        ip = tf1.add_paragraph()
        ip.text = f"✔ {it}"
        ip.font.name = "Segoe UI"
        ip.font.size = Pt(11.5)
        ip.font.color.rgb = TEXT_MAIN
        ip.space_before = Pt(8)

    b2 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.6), col_w, Inches(5.2))
    b2.fill.solid()
    b2.fill.fore_color.rgb = CARD_BG
    b2.line.color.rgb = EMERALD
    b2.line.width = Pt(1.5)
    tf2 = b2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_right = Inches(0.25)
    tf2.margin_top = Inches(0.25)
    p = tf2.paragraphs[0]
    p.text = "🔒 CÁC RÀNG BUỘC TOÀN VẸN (CONSTRAINTS)"
    p.font.name = "Segoe UI"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = EMERALD

    constraints = [
        "Toàn vẹn thực thể (PK): Khóa chính tự tăng Auto-increment INT, đảm bảo duy nhất và NOT NULL.",
        "Toàn vẹn tham chiếu (FK): Áp dụng ON DELETE CASCADE (xóa phòng/user thì xóa booking liên quan) và ON DELETE SET_NULL (xóa approver).",
        "CheckConstraint thời gian: Bắt buộc end_time > start_time ở mức tầng CSDL Database.",
        "Ràng buộc sức chứa: attendees <= room.capacity, chặn lập tức đơn vượt quá số ghế.",
        "Chống trùng lịch (Double-booking): Ràng buộc giao thoa thời gian (start < end_cũ VÀ end > start_cũ) kết hợp Transaction Lock chống tranh chấp.",
        "Mã QR độc bản bảo mật: Trường qr_token sử dụng kiểu dữ liệu UUIDv4 duy nhất toàn cục."
    ]
    for it in constraints:
        ip = tf2.add_paragraph()
        ip.text = f"✔ {it}"
        ip.font.name = "Segoe UI"
        ip.font.size = Pt(11.5)
        ip.font.color.rgb = TEXT_MAIN
        ip.space_before = Pt(8)

    # ==========================================
    # SLIDE 7: XÁC THỰC & PHÂN QUYỀN RBAC
    # ==========================================
    s7 = prs.slides.add_slide(blank_layout)
    add_background(s7)
    add_header(s7, "Kiểm soát truy cập & Bảo mật", "Hệ thống Xác thực (Auth) & Ma trận Phân quyền (RBAC)")

    roles = [
        ("🎓 SINH VIÊN (STUDENT)", EMERALD, Inches(0.8), [
            "Xem trực quan bản đồ 3D và lịch phòng toàn trường.",
            "Đặt phòng học thông thường (Classroom).",
            "Bị chặn đặt phòng họp (Meeting) và không được đặt lặp lại cả kỳ.",
            "Giới hạn tối đa 3 ca đặt / tuần để chống giữ chỗ ảo.",
            "Tự xem mã QR cá nhân để check-in tại phòng học."
        ]),
        ("👨‍🏫 GIẢNG VIÊN (TEACHER / APPROVER)", BLUE, Inches(4.8), [
            "Toàn quyền đặt mọi loại phòng (Classroom, Lab AI, Meeting).",
            "Quyền đặt lặp lại định kỳ hàng tuần cả kỳ (4 - 15 tuần).",
            "Không bị giới hạn số ca đặt trong tuần.",
            "Có quyền Phê duyệt (Approve) hoặc Từ chối (Reject) kèm lý do các đơn đặt phòng của sinh viên.",
            "Xem báo cáo thống kê tỷ lệ sử dụng phòng."
        ]),
        ("👑 QUẢN TRỊ VIÊN (ADMIN)", PURPLE, Inches(8.8), [
            "Toàn quyền cao nhất trên toàn bộ hệ thống.",
            "Quản lý người dùng: Tạo tài khoản, Đổi quyền tức thì, Xoá user.",
            "Quản lý danh mục phòng: Sửa sức chứa, vị trí, khóa bảo trì phòng.",
            "Phê duyệt / Huỷ khẩn cấp bất kỳ đơn đặt phòng nào.",
            "Xem biểu đồ doanh thu, tỷ lệ No-show và xuất file CSV Excel."
        ])
    ]

    for title, col, left, bullets in roles:
        card = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(1.8), Inches(3.7), Inches(4.8))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = col
        card.line.width = Pt(1.5)

        ctf = card.text_frame
        ctf.word_wrap = True
        ctf.margin_left = ctf.margin_right = Inches(0.25)
        ctf.margin_top = Inches(0.3)

        cp = ctf.paragraphs[0]
        cp.text = title
        cp.font.name = "Segoe UI"
        cp.font.size = Pt(15)
        cp.font.bold = True
        cp.font.color.rgb = col

        for b in bullets:
            bp = ctf.add_paragraph()
            bp.text = f"•  {b}"
            bp.font.name = "Segoe UI"
            bp.font.size = Pt(12.5)
            bp.font.color.rgb = TEXT_MAIN
            bp.space_before = Pt(12)

    # ==========================================
    # SLIDE 8: SEED DATA PIPELINE
    # ==========================================
    s8 = prs.slides.add_slide(blank_layout)
    add_background(s8)
    add_header(s8, "Tự động hóa triển khai", "Khởi tạo dữ liệu mẫu (Seed Data Pipeline) cho Buổi Demo")

    t_card = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.7), Inches(4.8))
    t_card.fill.solid()
    t_card.fill.fore_color.rgb = CARD_BG
    t_card.line.color.rgb = CYAN
    t_card.line.width = Pt(1.5)
    ttf = t_card.text_frame
    ttf.word_wrap = True
    ttf.margin_left = ttf.margin_right = Inches(0.3)
    ttf.margin_top = Inches(0.3)
    p = ttf.paragraphs[0]
    p.text = "👥 BỘ TÀI KHOẢN MẪU TEST THỰC TẾ"
    p.font.name = "Segoe UI"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = CYAN

    acc_info = [
        "1. Quản trị viên (Superuser Admin):",
        "   • Tài khoản: admin | Mật khẩu: admin123",
        "   • Vai trò: Admin - Toàn quyền cấu hình & User CRUD.",
        "2. Giảng viên / Người duyệt (Teacher):",
        "   • Tài khoản: giaovien | Mật khẩu: giaovien123",
        "   • Vai trò: Giảng viên - Đặt lặp lại & Phê duyệt đơn.",
        "3. Sinh viên / Người đặt (Student):",
        "   • Tài khoản: sinhvien | Mật khẩu: sinhvien123",
        "   • Vai trò: Sinh viên - Đặt phòng học & Check-in QR."
    ]
    for it in acc_info:
        ip = ttf.add_paragraph()
        ip.text = it
        ip.font.name = "Segoe UI"
        ip.font.size = Pt(13)
        ip.font.color.rgb = TEXT_MAIN
        ip.space_before = Pt(8)

    r_card = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.8), Inches(5.7), Inches(4.8))
    r_card.fill.solid()
    r_card.fill.fore_color.rgb = CARD_BG
    r_card.line.color.rgb = EMERALD
    r_card.line.width = Pt(1.5)
    rtf = r_card.text_frame
    rtf.word_wrap = True
    rtf.margin_left = rtf.margin_right = Inches(0.3)
    rtf.margin_top = Inches(0.3)
    p = rtf.paragraphs[0]
    p.text = "🏫 DANH MỤC 8 PHÒNG HỌC MẪU ĐỒNG BỘ 3D"
    p.font.name = "Segoe UI"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = EMERALD

    rooms_info = [
        "Tòa A (Khu lý thuyết):",
        "  • A101 (40 chỗ, Máy chiếu, ĐH) - A102 (30 chỗ, Máy chiếu, ĐH)",
        "Tòa B (Khu thực hành Lab máy tính):",
        "  • B201 (30 chỗ, Dàn PC AI, Máy chiếu, ĐH)",
        "  • B202 (24 chỗ, Dàn PC cấu hình cao, ĐH)",
        "Tòa C (Giảng đường lớn & Đa năng):",
        "  • C301 (120 chỗ, Giảng đường hội trường lớn)",
        "  • C302 (60 chỗ, Phòng Seminar) | C303 (20 chỗ, Studio)",
        "  • C304 (36 chỗ, Lab Đồ họa & Thiết kế)"
    ]
    for it in rooms_info:
        ip = rtf.add_paragraph()
        ip.text = it
        ip.font.name = "Segoe UI"
        ip.font.size = Pt(13)
        ip.font.color.rgb = TEXT_MAIN
        ip.space_before = Pt(8)

    # ==========================================
    # SLIDE 9: KỊCH BẢN DEMO TRỰC TIẾP
    # ==========================================
    s9 = prs.slides.add_slide(blank_layout)
    add_background(s9)
    add_header(s9, "Kế hoạch thuyết trình", "Kịch bản Demo trực tiếp Task 1 trước Hội đồng chấm điểm")

    steps = [
        ("BƯỚC 1: TRÌNH BÀY ERD", CYAN, Inches(0.8), [
            "Mở slide sơ đồ ERD, trình bày liên kết các thực thể Nguoidung, Phonghoc, Datphong, Thietbi, Hangcho.",
            "Trình bày Lược đồ quan hệ và các ràng buộc toàn vẹn khóa ngoại."
        ]),
        ("BƯỚC 2: DEMO SINH VIÊN", EMERALD, Inches(3.8), [
            "Đăng nhập sinhvien / sinhvien123.",
            "Đặt thử phòng A101 thành công.",
            "Thử đặt phòng họp Meeting hoặc đặt lặp lại -> Hệ thống chặn và báo quyền Giảng viên."
        ]),
        ("BƯỚC 3: DEMO GIẢNG VIÊN", BLUE, Inches(6.8), [
            "Đăng nhập giaovien / giaovien123.",
            "Thực hiện đặt lịch chuỗi lặp lại 15 tuần cả học kỳ.",
            "Mở giao diện duyệt đơn /approvals/ và duyệt yêu cầu của sinh viên."
        ]),
        ("BƯỚC 4: DEMO ADMIN", PURPLE, Inches(9.8), [
            "Đăng nhập admin / admin123.",
            "Mở Admin Portal in-app.",
            "Thực hiện đổi vai trò người dùng, sửa thông số phòng và khóa bảo trì."
        ])
    ]

    for title, col, left, bullets in steps:
        card = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(1.8), Inches(2.7), Inches(4.8))
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = col
        card.line.width = Pt(1.5)

        ctf = card.text_frame
        ctf.word_wrap = True
        ctf.margin_left = ctf.margin_right = Inches(0.2)
        ctf.margin_top = Inches(0.3)

        cp = ctf.paragraphs[0]
        cp.text = title
        cp.font.name = "Segoe UI"
        cp.font.size = Pt(14)
        cp.font.bold = True
        cp.font.color.rgb = col

        for b in bullets:
            bp = ctf.add_paragraph()
            bp.text = f"✔ {b}"
            bp.font.name = "Segoe UI"
            bp.font.size = Pt(12)
            bp.font.color.rgb = TEXT_MAIN
            bp.space_before = Pt(14)

    # ==========================================
    # SLIDE 10: TỔNG KẾT & CHUYỂN GIAO NỀN TẢNG
    # ==========================================
    s10 = prs.slides.add_slide(blank_layout)
    add_background(s10)
    add_header(s10, "Tổng kết nghiệm thu Task 1", "Đóng góp nền tảng cho toàn bộ chuỗi Task 2, 3, 4, 5")

    box_final = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(11.7), Inches(4.8))
    box_final.fill.solid()
    box_final.fill.fore_color.rgb = CARD_BG
    box_final.line.color.rgb = CYAN
    box_final.line.width = Pt(1.5)

    ftf = box_final.text_frame
    ftf.word_wrap = True
    ftf.margin_left = ftf.margin_right = Inches(0.4)
    ftf.margin_top = Inches(0.3)

    fp = ftf.paragraphs[0]
    fp.text = "🎯 ĐÁNH GIÁ MỨC ĐỘ HOÀN THÀNH TASK 1: 100% ĐẠT CHUẨN"
    fp.font.name = "Segoe UI"
    fp.font.size = Pt(18)
    fp.font.bold = True
    fp.font.color.rgb = CYAN

    points = [
        "1. Thiết kế CSDL (ERD): Đầy đủ 3 cấp độ học thuật (Mô hình ERD thực thể kết hợp, Lược đồ quan hệ Relational Schema và Database Diagram vật lý SQL).",
        "2. Xác thực & Đổi mật khẩu: Vận hành mượt mà trên cả giao diện 3D SPA hiện đại và trang xác thực Django chuẩn.",
        "3. Phân quyền đa vai trò (RBAC): Thực thi chính xác các quy tắc đặc thù của giảng đường (Sinh viên tối đa 3 ca/tuần, chỉ đặt phòng học; Giảng viên được đặt lặp lại cả kỳ và có quyền duyệt).",
        "4. Tự động hóa Seed Data: Sẵn sàng ngay lập tức 3 tài khoản thử nghiệm và danh mục 8 phòng học mẫu trên máy chủ Render online.",
        "5. Cung cấp nền tảng vững chắc cho các Task kế tiếp: Cung cấp Model Room cho Task 2 (Lịch trực quan), Model Booking cho Task 3 (Khóa dòng chống double-booking), trường QR & trạng thái cho Task 4 (Check-in & Báo cáo), và thuộc tính phòng cho Task 5 (AI gợi ý thông minh)."
    ]
    for pt in points:
        pp = ftf.add_paragraph()
        pp.text = f"✔  {pt}"
        pp.font.name = "Segoe UI"
        pp.font.size = Pt(13.5)
        pp.font.color.rgb = TEXT_MAIN
        pp.space_before = Pt(12)

    # Save outputs
    targets = [
        os.path.join(base_dir, output_filename),
        os.path.join(r"C:\Users\QUOC BAO\Downloads", output_filename)
    ]
    for out_p in targets:
        try:
            prs.save(out_p)
            print(f"Successfully saved to: {out_p}")
        except Exception as e:
            print(f"Notice for {out_p}: {e}")

if __name__ == '__main__':
    # 1. Deck 1: Dong bo Dark Slate Navy (100% nhat quan)
    create_deck(is_dark=True, output_filename="BaoCao_Task1_Nhom5_Web5_DongBo_Dark.pptx")
    # 2. Deck 2: Dong bo Light White (100% nhat quan tone sang)
    create_deck(is_dark=False, output_filename="BaoCao_Task1_Nhom5_Web5_ToneSang.pptx")
