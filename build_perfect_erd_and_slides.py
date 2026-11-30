import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Ellipse, Polygon
import numpy as np
import os

FONT_FAMILY = 'DejaVu Sans'

def generate_perfect_erd(output_file, is_dark=True):
    bg_color = '#0f172a' if is_dark else '#ffffff'
    card_bg = '#1e293b' if is_dark else '#ffffff'
    line_color = '#94a3b8' if is_dark else '#000000'
    text_c = '#f8fafc' if is_dark else '#000000'
    pk_color = '#38bdf8' if is_dark else '#000000'
    pk_line = '#38bdf8' if is_dark else '#000000'
    fk_color = '#c084fc' if is_dark else '#000000'
    border_c = '#38bdf8' if is_dark else '#000000'
    entity_border = '#38bdf8' if is_dark else '#000000'

    fig = plt.figure(figsize=(26, 14.5), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(bg_color)
    fig.patch.set_facecolor(bg_color)
    ax.set_xlim(0, 26)
    ax.set_ylim(0, 14.5)
    ax.axis('off')

    # Entity (Rectangle)
    def entity(x, y, w, h, name):
        r = patches.Rectangle((x - w/2, y - h/2), w, h, 
                              fc=card_bg, ec=entity_border, lw=2.4, zorder=3)
        ax.add_patch(r)
        ax.text(x, y, name, ha='center', va='center', fontsize=14, fontweight='bold', 
                fontfamily=FONT_FAMILY, color=text_c, zorder=4)
        return (x, y)

    # Relationship (Diamond)
    def rel(x, y, w, h, name):
        pts = np.array([[x, y + h/2], [x + w/2, y], [x, y - h/2], [x - w/2, y]])
        d = Polygon(pts, closed=True, fc=card_bg, ec=border_c, lw=2.0, zorder=3)
        ax.add_patch(d)
        ax.text(x, y, name, ha='center', va='center', fontsize=11, fontweight='bold', 
                fontfamily=FONT_FAMILY, color=text_c, zorder=4)
        return (x, y)

    # Attribute (Oval)
    def attr(x, y, text, is_pk=False, is_fk=False, w=1.85, h=0.72):
        ls = '--' if is_fk else '-'
        col = fk_color if is_fk else (pk_color if is_pk else text_c)
        el = Ellipse((x, y), w, h, fc=card_bg, ec=border_c, lw=1.5, ls=ls, zorder=3)
        ax.add_patch(el)
        if is_pk:
            ax.text(x, y, text, ha='center', va='center', fontsize=10.5, fontweight='bold', 
                    fontfamily=FONT_FAMILY, color=col, zorder=4)
            slen = len(text) * 0.065
            ax.plot([x - slen, x + slen], [y - 0.16, y - 0.16], color=pk_line, lw=1.8, zorder=4)
        else:
            font_wt = 'bold' if is_fk else 'normal'
            ax.text(x, y, text, ha='center', va='center', fontsize=9.5, fontweight=font_wt,
                    fontfamily=FONT_FAMILY, color=col, zorder=4)
        return (x, y)

    def line(p1, p2):
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=line_color, lw=1.5, zorder=2)

    # TITLE (Clean: No Chen or Ký pháp!)
    ax.text(13.0, 13.85, "SƠ ĐỒ THỰC THỂ QUAN HỆ (MÔ HÌNH ER)", 
            ha='center', va='center', fontsize=22, fontweight='bold', fontfamily=FONT_FAMILY, color=text_c)
    ax.text(13.0, 13.3, "HỆ THỐNG ĐẶT LỊCH PHÒNG HỌC & PHÒNG LAB (WEB 5 - NHÓM 5)", 
            ha='center', va='center', fontsize=13.5, fontfamily=FONT_FAMILY, color=line_color)

    # 1. VAITRO (Top Left)
    vx, vy = 3.6, 11.2
    entity(vx, vy, 2.6, 1.0, "VAITRO")
    attr(1.5, 12.4, "MAVT", is_pk=True); line((vx, vy), (1.5, 12.4))
    attr(3.6, 12.6, "TENVAITRO"); line((vx, vy), (3.6, 12.6))
    attr(1.4, 11.2, "MOTA"); line((vx, vy), (1.4, 11.2))

    # 2. NGUOIDUNG (Top Right Center)
    ux, uy = 14.5, 11.2
    entity(ux, uy, 3.2, 1.0, "NGUOIDUNG")
    attr(11.0, 12.6, "MAND", is_pk=True); line((ux, uy), (11.0, 12.6))
    attr(13.0, 12.7, "USERNAME"); line((ux, uy), (13.0, 12.7))
    attr(15.0, 12.7, "MATKHAU"); line((ux, uy), (15.0, 12.7))
    attr(17.0, 12.6, "EMAIL"); line((ux, uy), (17.0, 12.6))
    attr(18.4, 11.8, "HOTEN"); line((ux, uy), (18.4, 11.8))
    attr(18.5, 10.7, "SDT"); line((ux, uy), (18.5, 10.7))
    attr(17.6, 9.7, "VAITRO"); line((ux, uy), (17.6, 9.7))

    # Rel: VAITRO - NGUOIDUNG (CO_VAITRO)
    r_ur = rel(9.0, 11.2, 2.4, 1.0, "CO_VAITRO")
    line((vx + 1.3, vy), (r_ur[0] - 1.2, r_ur[1]))
    line((r_ur[0] + 1.2, r_ur[1]), (ux - 1.6, uy))
    ax.text(5.8, 11.5, "(1,N)", fontsize=11, fontweight='bold', color=text_c)
    ax.text(12.0, 11.5, "(1,1)", fontsize=11, fontweight='bold', color=text_c)

    # 3. PHONGHOC (Middle Left)
    px, py = 4.0, 6.2
    entity(px, py, 2.8, 1.0, "PHONGHOC")
    attr(1.4, 7.8, "MAPHONG", is_pk=True); line((px, py), (1.4, 7.8))
    attr(3.4, 8.0, "TENPHONG"); line((px, py), (3.4, 8.0))
    attr(1.2, 6.7, "LOAIPHONG"); line((px, py), (1.2, 6.7))
    attr(1.2, 5.5, "TOANHA"); line((px, py), (1.2, 5.5))
    attr(1.4, 4.3, "SUCCHUA"); line((px, py), (1.4, 4.3))
    attr(2.6, 4.4, "TRANGTHAI"); line((px, py), (2.6, 4.4))

    # 4. DATPHONG (Middle Right)
    bx, by = 18.5, 6.2
    entity(bx, by, 3.2, 1.0, "DATPHONG")
    
    attr(22.6, 8.2, "MADAT", is_pk=True); line((bx, by), (22.6, 8.2))
    attr(22.8, 7.2, "MAND", is_fk=True); line((bx, by), (22.8, 7.2))
    attr(22.8, 6.2, "MAPHONG", is_fk=True); line((bx, by), (22.8, 6.2))
    attr(22.7, 5.2, "NGUOIDUYET", is_fk=True); line((bx, by), (22.7, 5.2))
    attr(22.2, 4.2, "MUCDICH"); line((bx, by), (22.2, 4.2))
    attr(21.2, 3.3, "SONGUOI"); line((bx, by), (21.2, 3.3))
    attr(19.6, 2.8, "GIOBATDAU"); line((bx, by), (19.6, 2.8))
    attr(17.8, 2.7, "GIOKETTHUC"); line((bx, by), (17.8, 2.7))
    attr(16.0, 2.8, "TRANGTHAI"); line((bx, by), (16.0, 2.8))
    attr(14.4, 3.4, "QR_TOKEN"); line((bx, by), (14.4, 3.4))
    attr(14.0, 4.6, "CHECKIN_AT"); line((bx, by), (14.0, 4.6))

    # Rel: NGUOIDUNG - DATPHONG (DAT)
    r_ub = rel(16.2, 8.8, 2.2, 0.95, "DAT")
    line((ux + 0.3, uy - 0.5), (r_ub[0] - 0.2, r_ub[1] + 0.48))
    line((r_ub[0] + 0.2, r_ub[1] - 0.48), (bx - 0.5, by + 0.5))
    ax.text(14.7, 9.8, "(1,N)", fontsize=11, fontweight='bold', color=text_c)
    ax.text(17.6, 7.4, "(1,1)", fontsize=11, fontweight='bold', color=text_c)

    # Rel: PHONGHOC - DATPHONG (DUOC_DAT)
    r_pb = rel(11.2, 6.2, 2.4, 1.0, "DUOC_DAT")
    line((px + 1.4, py), (r_pb[0] - 1.2, r_pb[1]))
    line((r_pb[0] + 1.2, r_pb[1]), (bx - 1.6, by))
    ax.text(6.8, 6.5, "(1,N)", fontsize=11, fontweight='bold', color=text_c)
    ax.text(15.4, 6.5, "(1,1)", fontsize=11, fontweight='bold', color=text_c)

    # Recursive Loop: CHUOI_LAP
    ax.plot([bx - 0.5, bx - 0.5, bx + 1.2, bx + 1.2], 
            [by + 0.5, by + 1.8, by + 1.8, by + 0.5], 
            color=line_color, lw=1.6)
    rel(bx + 0.35, by + 1.8, 2.2, 0.85, "CHUOI_LAP")
    ax.text(bx - 0.9, by + 1.2, "(1,1)", fontsize=10.5, fontweight='bold', color=text_c)
    ax.text(bx + 1.4, by + 1.2, "(1,N)", fontsize=11, fontweight='bold', color=text_c)

    # 5. THIETBI (Bottom Left)
    tx, ty = 4.0, 1.8
    entity(tx, ty, 2.6, 1.0, "THIETBI")
    attr(1.4, 2.3, "MATB", is_pk=True); line((tx, ty), (1.4, 2.3))
    attr(1.4, 1.2, "TENTB"); line((tx, ty), (1.4, 1.2))
    attr(4.0, 0.8, "HANGSX"); line((tx, ty), (4.0, 0.8))

    # Rel: PHONGHOC - THIETBI (TRANG_BI) (N - M)
    r_pt = rel(4.0, 3.8, 2.2, 0.9, "TRANG_BI")
    line((px, py - 0.5), (r_pt[0], r_pt[1] + 0.45))
    line((r_pt[0], r_pt[1] - 0.45), (tx, ty + 0.5))
    ax.text(4.25, 4.8, "(1,N)", fontsize=11, fontweight='bold', color=text_c)
    ax.text(4.25, 2.6, "(1,N)", fontsize=11, fontweight='bold', color=text_c)
    attr(6.6, 3.8, "SOLUONG"); line((r_pt[0] + 1.1, r_pt[1]), (5.68, 3.8))

    # 6. HANGCHO (Bottom Center-Right)
    wx, wy = 11.5, 1.8
    entity(wx, wy, 2.6, 1.0, "HANGCHO")
    attr(8.8, 0.8, "MAHC", is_pk=True); line((wx, wy), (8.8, 0.8))
    attr(10.6, 0.6, "MAPHONG", is_fk=True); line((wx, wy), (10.6, 0.6))
    attr(12.4, 0.6, "MAND", is_fk=True); line((wx, wy), (12.4, 0.6))
    attr(14.2, 0.8, "BATDAU_HC"); line((wx, wy), (14.2, 0.8))
    attr(14.5, 1.8, "KETTHUC_HC"); line((wx, wy), (14.5, 1.8))

    # Rel: PHONGHOC - HANGCHO (CHO_PHONG)
    r_pw = rel(8.0, 2.8, 2.2, 0.9, "CHO_PHONG")
    line((px + 1.2, py - 0.4), (r_pw[0] - 0.9, r_pw[1] + 0.4))
    line((r_pw[0] + 0.9, r_pw[1] - 0.4), (wx - 1.2, wy + 0.5))
    ax.text(6.0, 4.2, "(1,N)", fontsize=11, fontweight='bold', color=text_c)
    ax.text(9.8, 2.3, "(1,1)", fontsize=11, fontweight='bold', color=text_c)

    # LEGEND (Bottom Banner)
    leg_y = 0.2
    ax.add_patch(patches.Rectangle((1.5, leg_y - 0.15), 1.0, 0.3, fc=card_bg, ec=border_c, lw=1.8))
    ax.text(2.65, leg_y, ": Thực thể", va='center', fontsize=10.5, fontfamily=FONT_FAMILY, color=text_c)

    pts_leg = np.array([[5.2, leg_y + 0.16], [5.7, leg_y], [5.2, leg_y - 0.16], [4.7, leg_y]])
    ax.add_patch(Polygon(pts_leg, closed=True, fc=card_bg, ec=border_c, lw=1.8))
    ax.text(5.95, leg_y, ": Mối quan hệ", va='center', fontsize=10.5, fontfamily=FONT_FAMILY, color=text_c)

    ax.add_patch(Ellipse((8.8, leg_y), 1.0, 0.3, fc=card_bg, ec=border_c, lw=1.5))
    ax.text(9.5, leg_y, ": Thuộc tính", va='center', fontsize=10.5, fontfamily=FONT_FAMILY, color=text_c)

    ax.add_patch(Ellipse((13.0, leg_y), 1.0, 0.3, fc=card_bg, ec=border_c, lw=1.5))
    ax.text(13.0, leg_y, "PK", ha='center', va='center', fontsize=9, fontweight='bold', color=pk_color)
    ax.plot([12.8, 13.2], [leg_y - 0.09, leg_y - 0.09], color=pk_line, lw=1.6)
    ax.text(13.75, leg_y, ": Khóa chính (Gạch chân)", va='center', fontsize=10.5, fontfamily=FONT_FAMILY, color=text_c)

    ax.add_patch(Ellipse((19.0, leg_y), 1.0, 0.3, fc=card_bg, ec=border_c, lw=1.5, ls='--'))
    ax.text(19.75, leg_y, ": Khóa ngoại (Nét đứt)", va='center', fontsize=10.5, fontfamily=FONT_FAMILY, color=text_c)

    ax.text(23.2, leg_y, "(1,1), (1,N): Bản số", va='center', fontsize=10.5, fontweight='bold', fontfamily=FONT_FAMILY, color=text_c)
    plt.savefig(output_file, dpi=300, facecolor=bg_color, edgecolor='none')
    plt.close()
    print("Generated perfect ERD at:", output_file)


def generate_perfect_relational_schema(output_file, is_dark=True):
    bg_color = '#0f172a' if is_dark else '#ffffff'
    card_bg = '#1e293b' if is_dark else '#f8fafc'
    border_c = '#334155' if is_dark else '#e2e8f0'
    text_c = '#f8fafc' if is_dark else '#0f172a'
    col_text = '#cbd5e1' if is_dark else '#334155'
    pk_color = '#38bdf8' if is_dark else '#0f172a'
    fk_color = '#c084fc' if is_dark else '#0284c7'

    fig = plt.figure(figsize=(20, 11), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(bg_color)
    fig.patch.set_facecolor(bg_color)
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 11)
    ax.axis('off')

    ax.text(10.0, 10.4, "MÔ HÌNH QUAN HỆ (RELATIONAL SCHEMA)", 
            ha='center', va='center', fontsize=20, fontweight='bold', fontfamily=FONT_FAMILY, color=text_c)
    ax.text(10.0, 9.9, "Biểu diễn chuẩn quan hệ & Toàn vẹn tham chiếu khóa chính - khóa ngoại", 
            ha='center', va='center', fontsize=12, fontfamily=FONT_FAMILY, color='#94a3b8' if is_dark else '#64748b')

    schemas = [
        ("VAITRO", "MAVT", ["TENVAITRO", "MOTA"], []),
        ("NGUOIDUNG", "MAND", ["USERNAME", "MATKHAU", "EMAIL", "HOTEN", "SDT"], [("MAVT", "VAITRO.MAVT")]),
        ("PHONGHOC", "MAPHONG", ["TENPHONG", "LOAIPHONG", "TOANHA", "SUCCHUA", "TRANGTHAI"], []),
        ("THIETBI", "MATB", ["TENTB", "HANGSX"], []),
        ("PHONG_THIETBI", "MAPHONG, MATB", ["SOLUONG"], [("MAPHONG", "PHONGHOC.MAPHONG"), ("MATB", "THIETBI.MATB")]),
        ("DATPHONG", "MADAT", ["MUCDICH", "SONGUOI", "GIOBATDAU", "GIOKETTHUC", "TRANGTHAI", "QR_TOKEN", "CHECKIN_AT"], 
         [("MAND", "NGUOIDUNG.MAND"), ("MAPHONG", "PHONGHOC.MAPHONG"), ("NGUOIDUYET", "NGUOIDUNG.MAND")]),
        ("HANGCHO", "MAHC", ["GIOBATDAU", "GIOKETTHUC"], [("MAPHONG", "PHONGHOC.MAPHONG"), ("MAND", "NGUOIDUNG.MAND")])
    ]

    start_y = 8.8
    for idx, (tname, pk, cols, fks) in enumerate(schemas):
        curr_y = start_y - idx * 1.05

        # Row box
        rect = patches.FancyBboxPatch((0.8, curr_y - 0.4), 18.4, 0.75, boxstyle="round,pad=0.03,rounding_size=0.1",
                                      fc=card_bg, ec=border_c, lw=1.2, zorder=2)
        ax.add_patch(rect)

        # Table name in Bold
        ax.text(1.2, curr_y, tname, fontsize=12, fontweight='bold', fontfamily=FONT_FAMILY, color=text_c, zorder=3)
        ax.text(3.8, curr_y, "(", fontsize=12, fontweight='bold', fontfamily=FONT_FAMILY, color=text_c, zorder=3)

        # PK with underline
        ax.text(4.0, curr_y, pk, fontsize=11.5, fontweight='bold', fontfamily=FONT_FAMILY, color=pk_color, zorder=3)
        pk_len = len(pk) * 0.13
        ax.plot([4.0, 4.0 + pk_len], [curr_y - 0.1, curr_y - 0.1], color=pk_color, lw=1.6, zorder=4)

        offset_x = 4.0 + pk_len + 0.2
        for c in cols:
            ax.text(offset_x, curr_y, f",  {c}", fontsize=11, fontfamily=FONT_FAMILY, color=col_text, zorder=3)
            offset_x += len(c) * 0.13 + 0.4

        for fk_name, ref in fks:
            ax.text(offset_x, curr_y, f",  {fk_name}", fontsize=11, fontstyle='italic', fontweight='bold',
                    fontfamily=FONT_FAMILY, color=fk_color, zorder=3)
            fk_len = len(fk_name) * 0.13
            ax.plot([offset_x + 0.28, offset_x + 0.28 + fk_len], [curr_y - 0.1, curr_y - 0.1], 
                    color=fk_color, lw=1.4, ls='--', zorder=4)
            offset_x += len(fk_name) * 0.13 + 0.5

        ax.text(offset_x, curr_y, " )", fontsize=12, fontweight='bold', fontfamily=FONT_FAMILY, color=text_c, zorder=3)

    # Legend at bottom
    ax.text(1.2, 0.8, "Chú thích chuẩn: ", fontsize=11, fontweight='bold', fontfamily=FONT_FAMILY, color=text_c)
    ax.text(3.2, 0.8, "KHÓA CHÍNH (GẠCH CHÂN LIỀN)", fontsize=10.5, fontweight='bold', fontfamily=FONT_FAMILY, color=pk_color)
    ax.plot([3.2, 7.2], [0.7, 0.7], color=pk_color, lw=1.6)
    ax.text(8.2, 0.8, "KHÓA NGOẠI (IN NGHIÊNG, GẠCH CHÂN NÉT ĐỨT)", fontsize=10.5, fontstyle='italic', fontweight='bold', fontfamily=FONT_FAMILY, color=fk_color)
    ax.plot([8.2, 14.2], [0.7, 0.7], color=fk_color, lw=1.4, ls='--')

    plt.savefig(output_file, dpi=300, facecolor=bg_color, edgecolor='none')
    plt.close()
    print("Generated relational schema at:", output_file)


def generate_perfect_database_diagram(output_file, is_dark=True):
    bg_color = '#0f172a' if is_dark else '#ffffff'
    card_bg = '#1e293b' if is_dark else '#ffffff'
    hdr_bg = '#334155' if is_dark else '#e2e8f0'
    border_c = '#475569' if is_dark else '#94a3b8'
    text_c = '#f8fafc' if is_dark else '#0f172a'
    col_text = '#cbd5e1' if is_dark else '#334155'
    type_text = '#94a3b8' if is_dark else '#64748b'

    fig = plt.figure(figsize=(20, 11), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(bg_color)
    fig.patch.set_facecolor(bg_color)
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 11)
    ax.axis('off')

    ax.text(10.0, 10.4, "DATABASE DIAGRAMS CỦA MÔ HÌNH (LƯỢC ĐỒ VẬT LÝ SQL)", 
            ha='center', va='center', fontsize=18, fontweight='bold', fontfamily=FONT_FAMILY, color=text_c)
    ax.text(10.0, 10.0, "Cấu trúc bảng, khóa chính [PK] và quan hệ khóa ngoại [FK] toàn vẹn tham chiếu", 
            ha='center', va='center', fontsize=11, fontfamily=FONT_FAMILY, color='#94a3b8' if is_dark else '#64748b')

    def draw_sql_table(x, y, w, title, columns):
        h = 0.5 + len(columns) * 0.32
        rect = patches.Rectangle((x, y - h), w, h, fc=card_bg, ec=border_c, lw=1.5, zorder=3)
        ax.add_patch(rect)
        hdr = patches.Rectangle((x, y - 0.45), w, 0.45, fc=hdr_bg, ec=border_c, lw=1.5, zorder=3)
        ax.add_patch(hdr)
        ax.text(x + w/2, y - 0.22, title, ha='center', va='center', fontsize=10.5, fontweight='bold', 
                fontfamily=FONT_FAMILY, color=text_c, zorder=4)

        curr_y = y - 0.65
        for is_pk, is_fk, col_name, col_type in columns:
            if is_pk:
                ax.text(x + 0.15, curr_y, "[PK]", fontsize=8, fontweight='bold', color='#38bdf8', zorder=4)
                ax.text(x + 0.65, curr_y, col_name, fontsize=9, fontweight='bold', fontfamily=FONT_FAMILY, color=text_c, zorder=4)
            elif is_fk:
                ax.text(x + 0.15, curr_y, "[FK]", fontsize=8, fontweight='bold', color='#c084fc', zorder=4)
                ax.text(x + 0.65, curr_y, col_name, fontsize=9, fontfamily=FONT_FAMILY, color='#c084fc', zorder=4)
            else:
                ax.text(x + 0.65, curr_y, col_name, fontsize=9, fontfamily=FONT_FAMILY, color=col_text, zorder=4)
            
            ax.text(x + w - 0.15, curr_y, col_type, ha='right', fontsize=8, fontfamily='monospace', color=type_text, zorder=4)
            ax.plot([x, x + w], [curr_y - 0.12, curr_y - 0.12], color='#334155' if is_dark else '#f1f5f9', lw=1.0, zorder=3)
            curr_y -= 0.32
        return (x, y, w, h)

    # 1. VAITRO
    draw_sql_table(1.0, 9.3, 3.2, "VAITRO", [
        (True, False, "MAVT", "INT PK"),
        (False, False, "TENVAITRO", "NVARCHAR(50)"),
        (False, False, "MOTA", "NVARCHAR(200)")
    ])

    # 2. NGUOIDUNG
    draw_sql_table(6.0, 9.3, 3.8, "NGUOIDUNG", [
        (True, False, "MAND", "INT PK"),
        (False, False, "USERNAME", "VARCHAR(150)"),
        (False, False, "MATKHAU", "VARCHAR(128)"),
        (False, False, "EMAIL", "VARCHAR(254)"),
        (False, False, "HOTEN", "NVARCHAR(150)"),
        (False, False, "SDT", "VARCHAR(15)"),
        (False, True, "MAVT", "INT FK")
    ])

    # 3. PHONGHOC
    draw_sql_table(1.0, 6.2, 3.8, "PHONGHOC", [
        (True, False, "MAPHONG", "INT PK"),
        (False, False, "TENPHONG", "VARCHAR(100)"),
        (False, False, "LOAIPHONG", "VARCHAR(50)"),
        (False, False, "TOANHA", "VARCHAR(50)"),
        (False, False, "SUCCHUA", "INT"),
        (False, False, "TRANGTHAI", "BIT")
    ])

    # 4. THIETBI
    draw_sql_table(1.0, 2.2, 3.5, "THIETBI", [
        (True, False, "MATB", "INT PK"),
        (False, False, "TENTB", "NVARCHAR(100)"),
        (False, False, "HANGSX", "NVARCHAR(100)")
    ])

    # 5. PHONG_THIETBI
    draw_sql_table(6.0, 3.0, 3.8, "PHONG_THIETBI", [
        (True, True, "MAPHONG", "INT PK, FK"),
        (True, True, "MATB", "INT PK, FK"),
        (False, False, "SOLUONG", "INT")
    ])

    # 6. DATPHONG
    draw_sql_table(11.5, 9.3, 4.2, "DATPHONG", [
        (True, False, "MADAT", "INT PK"),
        (False, True, "MAND", "INT FK"),
        (False, True, "MAPHONG", "INT FK"),
        (False, True, "NGUOIDUYET", "INT FK"),
        (False, True, "MADAT_GOC", "INT FK (Lặp)"),
        (False, False, "MUCDICH", "NVARCHAR(255)"),
        (False, False, "SONGUOI", "INT"),
        (False, False, "GIOBATDAU", "DATETIME"),
        (False, False, "GIOKETTHUC", "DATETIME"),
        (False, False, "TRANGTHAI", "VARCHAR(20)"),
        (False, False, "QR_TOKEN", "UNIQUEIDENTIFIER"),
        (False, False, "CHECKIN_AT", "DATETIME")
    ])

    # 7. HANGCHO
    draw_sql_table(11.5, 3.5, 4.0, "HANGCHO", [
        (True, False, "MAHC", "INT PK"),
        (False, True, "MAPHONG", "INT FK"),
        (False, True, "MAND", "INT FK"),
        (False, False, "GIOBATDAU", "DATETIME"),
        (False, False, "GIOKETTHUC", "DATETIME")
    ])

    def sql_conn(p1, p2):
        mid_x = (p1[0] + p2[0]) / 2
        ax.plot([p1[0], mid_x, mid_x, p2[0]], [p1[1], p1[1], p2[1], p2[1]], color='#38bdf8' if is_dark else '#475569', lw=1.5, zorder=2)
        ax.text(p1[0], p1[1], "1", fontsize=9.5, fontweight='bold', va='center', color='#38bdf8' if is_dark else '#0f172a', zorder=5)
        ax.text(p2[0], p2[1], "N", fontsize=10, fontweight='bold', va='center', color='#c084fc' if is_dark else '#0284c7', zorder=5)

    sql_conn((4.2, 8.7), (6.0, 7.1))
    sql_conn((4.8, 4.5), (6.0, 2.7))
    sql_conn((4.5, 1.8), (6.0, 2.4))
    sql_conn((9.8, 8.9), (11.5, 8.7))
    sql_conn((4.8, 5.5), (11.5, 8.4))
    sql_conn((4.8, 5.0), (11.5, 3.0))

    plt.savefig(output_file, dpi=300, facecolor=bg_color, edgecolor='none')
    plt.close()
    print("Generated database diagram at:", output_file)

if __name__ == '__main__':
    generate_perfect_erd("erd_dark.png", is_dark=True)
    generate_perfect_erd("erd_white.png", is_dark=False)
    generate_perfect_relational_schema("relational_dark.png", is_dark=True)
    generate_perfect_relational_schema("relational_white.png", is_dark=False)
    generate_perfect_database_diagram("db_dark.png", is_dark=True)
    generate_perfect_database_diagram("db_white.png", is_dark=False)
