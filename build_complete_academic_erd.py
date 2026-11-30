import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Ellipse, Polygon
import numpy as np
import os

FONT_FAMILY = 'DejaVu Sans'
BORDER = '#000000'
LINE = '#000000'

def draw_chen_erd(output_file="erd_chen_notation.png"):
    fig = plt.figure(figsize=(26, 14), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor('#ffffff')
    fig.patch.set_facecolor('#ffffff')
    ax.set_xlim(0, 26)
    ax.set_ylim(0, 14)
    ax.axis('off')

    # Entity (Rectangle)
    def entity(x, y, w, h, name):
        r = patches.Rectangle((x - w/2, y - h/2), w, h, fc='#ffffff', ec=BORDER, lw=2.2, zorder=3)
        ax.add_patch(r)
        ax.text(x, y, name, ha='center', va='center', fontsize=13, fontweight='bold', fontfamily=FONT_FAMILY, color='#000000', zorder=4)
        return (x, y)

    # Relationship (Diamond)
    def rel(x, y, w, h, name):
        pts = np.array([[x, y + h/2], [x + w/2, y], [x, y - h/2], [x - w/2, y]])
        d = Polygon(pts, closed=True, fc='#ffffff', ec=BORDER, lw=1.8, zorder=3)
        ax.add_patch(d)
        ax.text(x, y, name, ha='center', va='center', fontsize=10.5, fontweight='bold', fontfamily=FONT_FAMILY, color='#000000', zorder=4)
        return (x, y)

    # Attribute (Oval)
    def attr(x, y, text, is_pk=False, is_fk=False, w=1.75, h=0.68):
        ls = '--' if is_fk else '-'
        el = Ellipse((x, y), w, h, fc='#ffffff', ec=BORDER, lw=1.3, ls=ls, zorder=3)
        ax.add_patch(el)
        if is_pk:
            ax.text(x, y, text, ha='center', va='center', fontsize=9.5, fontweight='bold', fontfamily=FONT_FAMILY, color='#000000', zorder=4)
            slen = len(text) * 0.058
            ax.plot([x - slen, x + slen], [y - 0.14, y - 0.14], color=BORDER, lw=1.6, zorder=4)
        else:
            ax.text(x, y, text, ha='center', va='center', fontsize=9, fontfamily=FONT_FAMILY, color='#000000', zorder=4)
        return (x, y)

    def line(p1, p2):
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=LINE, lw=1.3, zorder=2)

    # TITLE
    ax.text(13.0, 13.3, "SƠ ĐỒ THỰC THỂ KẾT HỢP (MÔ HÌNH ER - CHUẨN CHEN)", 
            ha='center', va='center', fontsize=21, fontweight='bold', fontfamily=FONT_FAMILY, color='#000000')
    ax.text(13.0, 12.8, "ĐỀ TÀI WEB 5: HỆ THỐNG ĐẶT LỊCH PHÒNG HỌC & PHÒNG LAB (NHÓM 5)", 
            ha='center', va='center', fontsize=13.5, fontfamily=FONT_FAMILY, color='#333333')

    # ==========================================
    # 1. VAITRO (Top Left)
    # ==========================================
    vx, vy = 3.8, 10.8
    entity(vx, vy, 2.4, 1.0, "VAITRO")
    attr(1.8, 12.0, "MAVT", is_pk=True); line((vx, vy), (1.8, 12.0))
    attr(3.8, 12.3, "TENVAITRO"); line((vx, vy), (3.8, 12.3))
    attr(1.5, 10.8, "MOTA"); line((vx, vy), (1.5, 10.8))

    # ==========================================
    # 2. NGUOIDUNG (Top Right Center)
    # ==========================================
    ux, uy = 14.5, 10.8
    entity(ux, uy, 3.0, 1.0, "NGUOIDUNG")
    attr(11.2, 12.3, "MAND", is_pk=True); line((ux, uy), (11.2, 12.3))
    attr(13.2, 12.4, "USERNAME"); line((ux, uy), (13.2, 12.4))
    attr(15.2, 12.4, "MATKHAU"); line((ux, uy), (15.2, 12.4))
    attr(17.2, 12.3, "EMAIL"); line((ux, uy), (17.2, 12.3))
    attr(18.2, 11.4, "HOTEN"); line((ux, uy), (18.2, 11.4))
    attr(18.2, 10.2, "SDT"); line((ux, uy), (18.2, 10.2))
    attr(17.5, 9.2, "VAITRO"); line((ux, uy), (17.5, 9.2))

    # Rel: VAITRO - NGUOIDUNG (CO_VAITRO)
    r_ur = rel(9.0, 10.8, 2.2, 0.9, "CO_VAITRO")
    line((vx + 1.2, vy), (r_ur[0] - 1.1, r_ur[1]))
    line((r_ur[0] + 1.1, r_ur[1]), (ux - 1.5, uy))
    ax.text(6.0, 11.1, "(1,N)", fontsize=10.5, fontweight='bold')
    ax.text(12.0, 11.1, "(1,1)", fontsize=10.5, fontweight='bold')

    # ==========================================
    # 3. PHONGHOC (Middle Left)
    # ==========================================
    px, py = 4.5, 6.0
    entity(px, py, 2.8, 1.0, "PHONGHOC")
    attr(1.8, 7.5, "MAPHONG", is_pk=True); line((px, py), (1.8, 7.5))
    attr(3.8, 7.7, "TENPHONG"); line((px, py), (3.8, 7.7))
    attr(1.6, 6.4, "LOAIPHONG"); line((px, py), (1.6, 6.4))
    attr(1.6, 5.2, "TOANHA"); line((px, py), (1.6, 5.2))
    attr(2.0, 4.1, "SUCCHUA"); line((px, py), (2.0, 4.1))
    attr(3.8, 4.2, "TRANGTHAI"); line((px, py), (3.8, 4.2))

    # ==========================================
    # 4. DATPHONG (Middle Right)
    # ==========================================
    bx, by = 18.0, 6.0
    entity(bx, by, 3.0, 1.0, "DATPHONG")
    # Attributes fanning out to right
    attr(22.0, 8.0, "MADAT", is_pk=True); line((bx, by), (22.0, 8.0))
    attr(22.2, 7.1, "MAND", is_fk=True); line((bx, by), (22.2, 7.1))
    attr(22.3, 6.2, "MAPHONG", is_fk=True); line((bx, by), (22.3, 6.2))
    attr(22.2, 5.3, "NGUOIDUYET", is_fk=True); line((bx, by), (22.2, 5.3))
    attr(21.8, 4.4, "MUCDICH"); line((bx, by), (21.8, 4.4))
    attr(21.0, 3.6, "SONGUOI"); line((bx, by), (21.0, 3.6))
    attr(19.6, 3.2, "GIOBATDAU"); line((bx, by), (19.6, 3.2))
    attr(17.8, 3.1, "GIOKETTHUC"); line((bx, by), (17.8, 3.1))
    attr(16.0, 3.2, "TRANGTHAI"); line((bx, by), (16.0, 3.2))
    attr(14.4, 3.8, "QR_TOKEN"); line((bx, by), (14.4, 3.8))
    attr(14.0, 4.8, "CHECKIN_AT"); line((bx, by), (14.0, 4.8))

    # Rel: NGUOIDUNG - DATPHONG (DAT)
    r_ub = rel(16.5, 8.4, 2.0, 0.9, "DAT")
    line((ux + 0.5, uy - 0.5), (r_ub[0] - 0.3, r_ub[1] + 0.45))
    line((r_ub[0] + 0.3, r_ub[1] - 0.45), (bx - 0.5, by + 0.5))
    ax.text(15.2, 9.4, "(1,N)", fontsize=10.5, fontweight='bold')
    ax.text(17.7, 7.2, "(1,1)", fontsize=10.5, fontweight='bold')

    # Rel: PHONGHOC - DATPHONG (DUOC_DAT)
    r_pb = rel(11.2, 6.0, 2.2, 0.9, "DUOC_DAT")
    line((px + 1.4, py), (r_pb[0] - 1.1, r_pb[1]))
    line((r_pb[0] + 1.1, r_pb[1]), (bx - 1.5, by))
    ax.text(7.2, 6.25, "(1,N)", fontsize=10.5, fontweight='bold')
    ax.text(15.1, 6.25, "(1,1)", fontsize=10.5, fontweight='bold')

    # Recursive Rel: DATPHONG - DATPHONG (CHUOI_LAP)
    ax.plot([bx + 1.5, bx + 3.8, bx + 3.8, bx + 1.1], [by + 0.3, by + 0.3, by + 2.8, by + 0.5], color=LINE, lw=1.4)
    rel(bx + 3.8, by + 1.55, 2.2, 0.9, "CHUOI_LAP")
    ax.text(bx + 1.7, by + 0.45, "(1,1)", fontsize=10, fontweight='bold')
    ax.text(bx + 1.15, by + 1.05, "(1,N)", fontsize=10.5, fontweight='bold')

    # ==========================================
    # 5. THIETBI (Bottom Left)
    # ==========================================
    tx, ty = 4.5, 1.8
    entity(tx, ty, 2.6, 1.0, "THIETBI")
    attr(1.8, 2.4, "MATB", is_pk=True); line((tx, ty), (1.8, 2.4))
    attr(1.8, 1.3, "TENTB"); line((tx, ty), (1.8, 1.3))
    attr(4.5, 0.6, "HANGSX"); line((tx, ty), (4.5, 0.6))

    # Rel: PHONGHOC - THIETBI (TRANG_BI) (N - M)
    r_pt = rel(4.5, 3.8, 2.0, 0.85, "TRANG_BI")
    line((px, py - 0.5), (r_pt[0], r_pt[1] + 0.42))
    line((r_pt[0], r_pt[1] - 0.42), (tx, ty + 0.5))
    ax.text(4.7, 4.8, "(1,N)", fontsize=10.5, fontweight='bold')
    ax.text(4.7, 2.6, "(1,N)", fontsize=10.5, fontweight='bold')
    attr(7.0, 3.8, "SOLUONG"); line((r_pt[0] + 1.0, r_pt[1]), (6.12, 3.8))

    # ==========================================
    # 6. HANGCHO (Bottom Center-Right)
    # ==========================================
    wx, wy = 12.0, 1.8
    entity(wx, wy, 2.6, 1.0, "HANGCHO")
    attr(9.6, 0.9, "MAHC", is_pk=True); line((wx, wy), (9.6, 0.9))
    attr(12.0, 0.6, "MAPHONG", is_fk=True); line((wx, wy), (12.0, 0.6))
    attr(14.4, 0.9, "MAND", is_fk=True); line((wx, wy), (14.4, 0.9))
    attr(15.2, 1.8, "GIOBATDAU"); line((wx, wy), (15.2, 1.8))
    attr(15.2, 2.7, "GIOKETTHUC"); line((wx, wy), (15.2, 2.7))

    # Rel: PHONGHOC - HANGCHO (CHO_PHONG)
    r_pw = rel(8.2, 2.4, 2.2, 0.9, "CHO_PHONG")
    line((px + 0.9, py - 0.5), (r_pw[0] - 0.9, r_pw[1] + 0.35))
    line((r_pw[0] + 0.9, r_pw[1] - 0.35), (wx - 1.1, wy + 0.5))
    ax.text(5.9, 3.7, "(1,N)", fontsize=10.5, fontweight='bold')
    ax.text(9.9, 2.1, "(1,1)", fontsize=10.5, fontweight='bold')

    # LEGEND
    leg_y = 0.45
    ax.add_patch(patches.Rectangle((1.5, leg_y - 0.16), 1.0, 0.32, fc='#ffffff', ec=BORDER, lw=1.6))
    ax.text(2.7, leg_y, ": Thực thể", va='center', fontsize=10, fontfamily=FONT_FAMILY)

    pts_leg = np.array([[5.2, leg_y + 0.18], [5.7, leg_y], [5.2, leg_y - 0.18], [4.7, leg_y]])
    ax.add_patch(Polygon(pts_leg, closed=True, fc='#ffffff', ec=BORDER, lw=1.6))
    ax.text(5.95, leg_y, ": Mối quan hệ", va='center', fontsize=10, fontfamily=FONT_FAMILY)

    ax.add_patch(Ellipse((9.2, leg_y), 1.0, 0.32, fc='#ffffff', ec=BORDER, lw=1.3))
    ax.text(9.9, leg_y, ": Thuộc tính", va='center', fontsize=10, fontfamily=FONT_FAMILY)

    ax.add_patch(Ellipse((13.5, leg_y), 1.0, 0.32, fc='#ffffff', ec=BORDER, lw=1.3))
    ax.text(13.5, leg_y, "PK", ha='center', va='center', fontsize=9, fontweight='bold')
    ax.plot([13.3, 13.7], [leg_y - 0.1, leg_y - 0.1], color=BORDER, lw=1.5)
    ax.text(14.25, leg_y, ": Khóa chính (Gạch chân)", va='center', fontsize=10, fontfamily=FONT_FAMILY)

    ax.add_patch(Ellipse((19.5, leg_y), 1.0, 0.32, fc='#ffffff', ec=BORDER, lw=1.3, ls='--'))
    ax.text(20.25, leg_y, ": Khóa ngoại (Nét đứt)", va='center', fontsize=10, fontfamily=FONT_FAMILY)

    ax.text(23.5, leg_y, "(1,1), (1,N): Bản số quan hệ", va='center', fontsize=10, fontweight='bold', fontfamily=FONT_FAMILY)

    plt.savefig(output_file, dpi=300, facecolor='#ffffff', edgecolor='none')
    plt.close()
    print("Clean Chen ERD created at:", output_file)


def draw_database_diagram(output_file="database_diagram.png"):
    fig = plt.figure(figsize=(20, 11), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor('#ffffff')
    fig.patch.set_facecolor('#ffffff')
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 11)
    ax.axis('off')

    # Title
    ax.text(10.0, 10.5, "DATABASE DIAGRAMS CỦA MÔ HÌNH (LƯỢC ĐỒ VẬT LÝ SQL)", 
            ha='center', va='center', fontsize=18, fontweight='bold', fontfamily=FONT_FAMILY, color='#0f172a')
    ax.text(10.0, 10.1, "Cấu trúc bảng, khóa chính [PK] và quan hệ khóa ngoại [FK] toàn vẹn tham chiếu", 
            ha='center', va='center', fontsize=11, fontfamily=FONT_FAMILY, color='#64748b')

    # Helper: SQL Server Table Box
    def draw_sql_table(x, y, w, title, columns):
        h = 0.5 + len(columns) * 0.32
        # Card container
        rect = patches.Rectangle((x, y - h), w, h, fc='#ffffff', ec='#94a3b8', lw=1.5, zorder=3)
        ax.add_patch(rect)
        # Header
        hdr = patches.Rectangle((x, y - 0.45), w, 0.45, fc='#e2e8f0', ec='#94a3b8', lw=1.5, zorder=3)
        ax.add_patch(hdr)
        ax.text(x + w/2, y - 0.22, title, ha='center', va='center', fontsize=10.5, fontweight='bold', 
                fontfamily=FONT_FAMILY, color='#0f172a', zorder=4)

        # Columns
        curr_y = y - 0.65
        for is_pk, is_fk, col_name, col_type in columns:
            if is_pk:
                ax.text(x + 0.15, curr_y, "[PK]", fontsize=8, fontweight='bold', color='#f59e0b', zorder=4)
                ax.text(x + 0.65, curr_y, col_name, fontsize=9, fontweight='bold', fontfamily=FONT_FAMILY, color='#0f172a', zorder=4)
            elif is_fk:
                ax.text(x + 0.15, curr_y, "[FK]", fontsize=8, fontweight='bold', color='#0284c7', zorder=4)
                ax.text(x + 0.65, curr_y, col_name, fontsize=9, fontfamily=FONT_FAMILY, color='#0284c7', zorder=4)
            else:
                ax.text(x + 0.65, curr_y, col_name, fontsize=9, fontfamily=FONT_FAMILY, color='#334155', zorder=4)
            
            ax.text(x + w - 0.15, curr_y, col_type, ha='right', fontsize=8, fontfamily='monospace', color='#64748b', zorder=4)
            # Row divider
            ax.plot([x, x + w], [curr_y - 0.12, curr_y - 0.12], color='#f1f5f9', lw=1.0, zorder=3)
            curr_y -= 0.32
        return (x, y, w, h)

    # 1. VAITRO
    t_role = draw_sql_table(1.0, 9.4, 3.2, "VAITRO", [
        (True, False, "MAVT", "INT PK"),
        (False, False, "TENVAITRO", "NVARCHAR(50)"),
        (False, False, "MOTA", "NVARCHAR(200)")
    ])

    # 2. NGUOIDUNG
    t_user = draw_sql_table(6.0, 9.4, 3.8, "NGUOIDUNG", [
        (True, False, "MAND", "INT PK"),
        (False, False, "USERNAME", "VARCHAR(150)"),
        (False, False, "MATKHAU", "VARCHAR(128)"),
        (False, False, "EMAIL", "VARCHAR(254)"),
        (False, False, "HOTEN", "NVARCHAR(150)"),
        (False, False, "SDT", "VARCHAR(15)"),
        (False, True, "MAVT", "INT FK")
    ])

    # 3. PHONGHOC
    t_room = draw_sql_table(1.0, 6.2, 3.8, "PHONGHOC", [
        (True, False, "MAPHONG", "INT PK"),
        (False, False, "TENPHONG", "VARCHAR(100)"),
        (False, False, "LOAIPHONG", "VARCHAR(50)"),
        (False, False, "TOANHA", "VARCHAR(50)"),
        (False, False, "SUCCHUA", "INT"),
        (False, False, "TRANGTHAI", "BIT")
    ])

    # 4. THIETBI
    t_tb = draw_sql_table(1.0, 2.2, 3.5, "THIETBI", [
        (True, False, "MATB", "INT PK"),
        (False, False, "TENTB", "NVARCHAR(100)"),
        (False, False, "HANGSX", "NVARCHAR(100)")
    ])

    # 5. PHONG_THIETBI
    t_ptb = draw_sql_table(6.0, 3.0, 3.8, "PHONG_THIETBI", [
        (True, True, "MAPHONG", "INT PK, FK"),
        (True, True, "MATB", "INT PK, FK"),
        (False, False, "SOLUONG", "INT")
    ])

    # 6. DATPHONG
    t_book = draw_sql_table(11.5, 9.4, 4.2, "DATPHONG", [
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
    t_wait = draw_sql_table(11.5, 3.5, 4.0, "HANGCHO", [
        (True, False, "MAHC", "INT PK"),
        (False, True, "MAPHONG", "INT FK"),
        (False, True, "MAND", "INT FK"),
        (False, False, "GIOBATDAU", "DATETIME"),
        (False, False, "GIOKETTHUC", "DATETIME")
    ])

    # Connectors (1 to Infinity lines)
    def sql_conn(p1, p2):
        mid_x = (p1[0] + p2[0]) / 2
        ax.plot([p1[0], mid_x, mid_x, p2[0]], [p1[1], p1[1], p2[1], p2[1]], color='#475569', lw=1.4, zorder=2)
        # Endpoints symbols: 1 at p1, ∞ at p2
        ax.text(p1[0], p1[1], "1", fontsize=9, fontweight='bold', va='center', color='#0f172a', zorder=5)
        ax.text(p2[0], p2[1], "N", fontsize=9.5, fontweight='bold', va='center', color='#0284c7', zorder=5)

    # VAITRO -> NGUOIDUNG
    sql_conn((4.2, 8.8), (6.0, 7.2))
    # PHONGHOC -> PHONG_THIETBI
    sql_conn((4.8, 4.5), (6.0, 2.7))
    # THIETBI -> PHONG_THIETBI
    sql_conn((4.5, 1.8), (6.0, 2.4))
    # NGUOIDUNG -> DATPHONG
    sql_conn((9.8, 9.0), (11.5, 8.8))
    # PHONGHOC -> DATPHONG
    sql_conn((4.8, 5.5), (11.5, 8.5))
    # PHONGHOC -> HANGCHO
    sql_conn((4.8, 5.0), (11.5, 3.0))

    plt.savefig(output_file, dpi=300, facecolor='#ffffff', edgecolor='none')
    plt.close()
    print("Database Diagram saved to:", output_file)

if __name__ == '__main__':
    draw_chen_erd()
    draw_database_diagram()
