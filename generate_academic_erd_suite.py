import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Ellipse, Polygon
import numpy as np
import os

FONT_FAMILY = 'DejaVu Sans'
BORDER = '#0f172a'
LINE = '#334155'

def draw_chen_erd(output_file="erd_chen_notation.png"):
    fig, ax = plt.subplots(figsize=(22, 12), dpi=300)
    fig.patch.set_facecolor('#ffffff')
    ax.set_facecolor('#ffffff')
    ax.set_xlim(0, 22)
    ax.set_ylim(0, 12)
    ax.axis('off')

    # Helper: Entity
    def entity(x, y, w, h, name):
        r = patches.Rectangle((x - w/2, y - h/2), w, h, fc='#ffffff', ec=BORDER, lw=2.2, zorder=3)
        ax.add_patch(r)
        ax.text(x, y, name, ha='center', va='center', fontsize=12, fontweight='bold', fontfamily=FONT_FAMILY, color='#0f172a', zorder=4)
        return (x, y)

    # Helper: Relationship (Diamond)
    def rel(x, y, w, h, name):
        pts = np.array([[x, y + h/2], [x + w/2, y], [x, y - h/2], [x - w/2, y]])
        d = Polygon(pts, closed=True, fc='#f8fafc', ec=BORDER, lw=1.8, zorder=3)
        ax.add_patch(d)
        ax.text(x, y, name, ha='center', va='center', fontsize=10, fontweight='bold', fontfamily=FONT_FAMILY, color='#0f172a', zorder=4)
        return (x, y)

    # Helper: Attribute (Oval)
    def attr(x, y, text, is_pk=False, is_fk=False, w=1.5, h=0.6):
        ls = '--' if is_fk else '-'
        el = Ellipse((x, y), w, h, fc='#ffffff', ec=BORDER, lw=1.3, ls=ls, zorder=3)
        ax.add_patch(el)
        if is_pk:
            ax.text(x, y, text, ha='center', va='center', fontsize=8.5, fontweight='bold', fontfamily=FONT_FAMILY, color='#0f172a', zorder=4)
            slen = len(text) * 0.05
            ax.plot([x - slen, x + slen], [y - 0.13, y - 0.13], color=BORDER, lw=1.4, zorder=4)
        else:
            ax.text(x, y, text, ha='center', va='center', fontsize=8, fontfamily=FONT_FAMILY, color='#334155', zorder=4)
        return (x, y)

    def line(p1, p2):
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=LINE, lw=1.2, zorder=2)

    # 1. VAITRO (Top Left)
    vx, vy = 3.5, 9.5
    entity(vx, vy, 2.2, 0.9, "VAITRO")
    attr(1.6, 10.8, "MAVT", is_pk=True); line((vx, vy), (1.6, 10.8))
    attr(3.5, 11.0, "TENVAITRO"); line((vx, vy), (3.5, 11.0))
    attr(1.4, 9.5, "MOTA"); line((vx, vy), (1.4, 9.5))

    # 2. NGUOIDUNG (Top Right)
    ux, uy = 12.0, 9.5
    entity(ux, uy, 2.6, 0.9, "NGUOIDUNG")
    attr(9.5, 11.1, "MAND", is_pk=True); line((ux, uy), (9.5, 11.1))
    attr(11.2, 11.2, "USERNAME"); line((ux, uy), (11.2, 11.2))
    attr(12.8, 11.2, "MATKHAU"); line((ux, uy), (12.8, 11.2))
    attr(14.5, 11.0, "EMAIL"); line((ux, uy), (14.5, 11.0))
    attr(9.2, 10.1, "HOTEN"); line((ux, uy), (9.2, 10.1))
    attr(9.4, 8.8, "SDT"); line((ux, uy), (9.4, 8.8))
    attr(14.7, 10.0, "VAITRO"); line((ux, uy), (14.7, 10.0))

    # Rel: VAITRO - NGUOIDUNG (CO_VAITRO)
    r_ur = rel(7.5, 9.5, 1.8, 0.8, "CO_VAITRO")
    line((vx + 1.1, vy), (r_ur[0] - 0.9, r_ur[1]))
    line((r_ur[0] + 0.9, r_ur[1]), (ux - 1.3, uy))
    ax.text(5.0, 9.75, "(1,N)", fontsize=9.5, fontweight='bold')
    ax.text(9.8, 9.75, "(1,1)", fontsize=9.5, fontweight='bold')

    # 3. PHONGHOC (Center Left)
    px, py = 4.0, 5.0
    entity(px, py, 2.5, 0.9, "PHONGHOC")
    attr(1.6, 6.4, "MAPHONG", is_pk=True); line((px, py), (1.6, 6.4))
    attr(3.4, 6.6, "TENPHONG"); line((px, py), (3.4, 6.6))
    attr(1.4, 5.3, "LOAIPHONG"); line((px, py), (1.4, 5.3))
    attr(1.4, 4.2, "TOANHA"); line((px, py), (1.4, 4.2))
    attr(1.8, 3.2, "SUCCHUA"); line((px, py), (1.8, 3.2))
    attr(3.4, 3.3, "TRANGTHAI"); line((px, py), (3.4, 3.3))

    # 4. THIETBI (Bottom Left)
    tx, ty = 4.0, 1.2
    entity(tx, ty, 2.2, 0.9, "THIETBI")
    attr(1.6, 1.8, "MATB", is_pk=True); line((tx, ty), (1.6, 1.8))
    attr(1.8, 0.8, "TENTB"); line((tx, ty), (1.8, 0.8))
    attr(4.0, 0.2, "HANGSX"); line((tx, ty), (4.0, 0.2))

    # Rel: PHONGHOC - THIETBI (TRANG_BI) (N - M)
    r_pt = rel(5.8, 3.0, 1.8, 0.8, "TRANG_BI")
    line((px, py - 0.45), (r_pt[0] - 0.7, r_pt[1] + 0.3))
    line((r_pt[0] - 0.7, r_pt[1] - 0.3), (tx + 0.6, ty + 0.45))
    ax.text(3.9, 3.9, "(1,N)", fontsize=9.5, fontweight='bold')
    ax.text(4.4, 2.0, "(1,N)", fontsize=9.5, fontweight='bold')
    attr(7.8, 3.0, "SOLUONG"); line((r_pt[0] + 0.9, r_pt[1]), (7.05, 3.0))

    # 5. DATPHONG (Center Right)
    bx, by = 14.5, 5.0
    entity(bx, by, 2.6, 0.9, "DATPHONG")
    attr(17.8, 6.8, "MADAT", is_pk=True); line((bx, by), (17.8, 6.8))
    attr(16.3, 7.5, "MAND", is_fk=True); line((bx, by), (16.3, 7.5))
    attr(14.5, 7.6, "MAPHONG", is_fk=True); line((bx, by), (14.5, 7.6))
    attr(18.6, 5.8, "NGUOIDUYET", is_fk=True); line((bx, by), (18.6, 5.8))
    attr(18.8, 4.9, "MUCDICH"); line((bx, by), (18.8, 4.9))
    attr(18.7, 4.0, "SONGUOI"); line((bx, by), (18.7, 4.0))
    attr(18.0, 3.1, "GIOBATDAU"); line((bx, by), (18.0, 3.1))
    attr(16.6, 2.5, "GIOKETTHUC"); line((bx, by), (16.6, 2.5))
    attr(14.8, 2.4, "TRANGTHAI"); line((bx, by), (14.8, 2.4))
    attr(13.2, 2.6, "QR_TOKEN"); line((bx, by), (13.2, 2.6))
    attr(12.0, 3.4, "CHECKIN_AT"); line((bx, by), (12.0, 3.4))

    # Rel: NGUOIDUNG - DATPHONG (DAT)
    r_ub = rel(13.5, 7.5, 1.6, 0.75, "DAT")
    line((ux + 0.4, uy - 0.45), (r_ub[0] - 0.2, r_ub[1] + 0.35))
    line((r_ub[0] + 0.2, r_ub[1] - 0.35), (bx - 0.3, by + 0.45))
    ax.text(12.3, 8.4, "(1,N)", fontsize=9.5, fontweight='bold')
    ax.text(14.2, 5.8, "(1,1)", fontsize=9.5, fontweight='bold')

    # Rel: PHONGHOC - DATPHONG (DUOC_DAT)
    r_pb = rel(9.2, 5.0, 1.8, 0.8, "DUOC_DAT")
    line((px + 1.25, py), (r_pb[0] - 0.9, r_pb[1]))
    line((r_pb[0] + 0.9, r_pb[1]), (bx - 1.3, by))
    ax.text(5.8, 5.2, "(1,N)", fontsize=9.5, fontweight='bold')
    ax.text(12.2, 5.2, "(1,1)", fontsize=9.5, fontweight='bold')

    # Recursive Rel: DATPHONG - DATPHONG (CHUOI_LAP)
    ax.plot([bx + 1.3, bx + 3.2, bx + 3.2, bx + 1.0], [by + 0.2, by + 0.2, by + 2.2, by + 0.45], color=LINE, lw=1.3)
    rel(bx + 3.2, by + 1.2, 1.8, 0.75, "CHUOI_LAP")
    ax.text(bx + 1.45, by + 0.35, "(1,1)", fontsize=9, fontweight='bold')
    ax.text(bx + 1.05, by + 0.75, "(1,N)", fontsize=9.5, fontweight='bold')

    # 6. HANGCHO (Bottom Center)
    wx, wy = 9.5, 1.2
    entity(wx, wy, 2.2, 0.9, "HANGCHO")
    attr(7.6, 0.5, "MAHC", is_pk=True); line((wx, wy), (7.6, 0.5))
    attr(9.5, 0.25, "MAPHONG", is_fk=True); line((wx, wy), (9.5, 0.25))
    attr(11.4, 0.5, "MAND", is_fk=True); line((wx, wy), (11.4, 0.5))
    attr(12.0, 1.4, "GIOBATDAU"); line((wx, wy), (12.0, 1.4))
    attr(12.0, 2.2, "GIOKETTHUC"); line((wx, wy), (12.0, 2.2))

    # Rel: PHONGHOC - HANGCHO (CHO_PHONG)
    r_pw = rel(7.0, 2.2, 1.8, 0.75, "CHO_PHONG")
    line((px + 0.8, py - 0.45), (r_pw[0] - 0.7, r_pw[1] + 0.3))
    line((r_pw[0] + 0.7, r_pw[1] - 0.3), (wx - 0.8, wy + 0.45))
    ax.text(5.1, 3.4, "(1,N)", fontsize=9, fontweight='bold')
    ax.text(8.2, 1.7, "(1,1)", fontsize=9, fontweight='bold')

    # Title
    ax.text(11.0, 11.75, "SƠ ĐỒ THỰC THỂ KẾT HỢP (MÔ HÌNH ER - CHUẨN CHEN)", 
            ha='center', va='center', fontsize=18, fontweight='bold', fontfamily=FONT_FAMILY, color='#0f172a')

    # Legend at bottom
    leg_y = 0.25
    ax.add_patch(patches.Rectangle((1.0, leg_y - 0.12), 0.8, 0.25, fc='#ffffff', ec=BORDER, lw=1.5))
    ax.text(1.9, leg_y, ": Thực thể", va='center', fontsize=9, fontfamily=FONT_FAMILY)

    pts_leg = np.array([[3.8, leg_y + 0.13], [4.2, leg_y], [3.8, leg_y - 0.13], [3.4, leg_y]])
    ax.add_patch(Polygon(pts_leg, closed=True, fc='#ffffff', ec=BORDER, lw=1.5))
    ax.text(4.35, leg_y, ": Mối quan hệ", va='center', fontsize=9, fontfamily=FONT_FAMILY)

    ax.add_patch(Ellipse((6.8, leg_y), 0.8, 0.25, fc='#ffffff', ec=BORDER, lw=1.3))
    ax.text(7.35, leg_y, ": Thuộc tính", va='center', fontsize=9, fontfamily=FONT_FAMILY)

    ax.add_patch(Ellipse((9.8, leg_y), 0.8, 0.25, fc='#ffffff', ec=BORDER, lw=1.3))
    ax.text(9.8, leg_y, "PK", ha='center', va='center', fontsize=8, fontweight='bold')
    ax.plot([9.6, 10.0], [leg_y - 0.08, leg_y - 0.08], color=BORDER, lw=1.3)
    ax.text(10.35, leg_y, ": Khóa chính (Gạch chân)", va='center', fontsize=9, fontfamily=FONT_FAMILY)

    ax.add_patch(Ellipse((14.5, leg_y), 0.8, 0.25, fc='#ffffff', ec=BORDER, lw=1.3, ls='--'))
    ax.text(15.05, leg_y, ": Khóa ngoại (Nét đứt)", va='center', fontsize=9, fontfamily=FONT_FAMILY)

    ax.text(18.5, leg_y, "(1,1), (1,N): Bản số quan hệ", va='center', fontsize=9, fontweight='bold', fontfamily=FONT_FAMILY)

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, facecolor='#ffffff', edgecolor='none')
    plt.close()
    print("Chen ERD saved to:", output_file)


def draw_relational_schema(output_file="relational_schema.png"):
    fig, ax = plt.subplots(figsize=(16, 9), dpi=300)
    fig.patch.set_facecolor('#ffffff')
    ax.set_facecolor('#ffffff')
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis('off')

    ax.text(8.0, 8.6, "MÔ HÌNH QUAN HỆ (RELATIONAL SCHEMA)", 
            ha='center', va='center', fontsize=18, fontweight='bold', fontfamily=FONT_FAMILY, color='#0f172a')
    ax.text(8.0, 8.2, "Biểu diễn chuẩn quan hệ & Toàn vẹn tham chiếu khóa chính - khóa ngoại", 
            ha='center', va='center', fontsize=11, fontfamily=FONT_FAMILY, color='#64748b')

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

    start_y = 7.4
    for idx, (tname, pk, cols, fks) in enumerate(schemas):
        curr_y = start_y - idx * 0.95

        # Table name in Bold
        ax.text(1.0, curr_y, tname, fontsize=11.5, fontweight='bold', fontfamily=FONT_FAMILY, color='#1e293b')
        ax.text(3.4, curr_y, "(", fontsize=11.5, fontweight='bold', fontfamily=FONT_FAMILY, color='#1e293b')

        # PK with underline
        ax.text(3.6, curr_y, pk, fontsize=11, fontweight='bold', fontfamily=FONT_FAMILY, color='#0f172a')
        pk_len = len(pk) * 0.125
        ax.plot([3.6, 3.6 + pk_len], [curr_y - 0.08, curr_y - 0.08], color='#0f172a', lw=1.4)

        offset_x = 3.6 + pk_len + 0.15
        for c in cols:
            ax.text(offset_x, curr_y, f",  {c}", fontsize=10.5, fontfamily=FONT_FAMILY, color='#334155')
            offset_x += len(c) * 0.125 + 0.35

        for fk_name, ref in fks:
            ax.text(offset_x, curr_y, f",  {fk_name}", fontsize=10.5, fontstyle='italic', fontweight='bold',
                    fontfamily=FONT_FAMILY, color='#0284c7')
            # dotted underline for FK
            fk_len = len(fk_name) * 0.125
            ax.plot([offset_x + 0.25, offset_x + 0.25 + fk_len], [curr_y - 0.08, curr_y - 0.08], 
                    color='#0284c7', lw=1.2, ls='--')
            offset_x += len(fk_name) * 0.125 + 0.45

        ax.text(offset_x, curr_y, " )", fontsize=11.5, fontweight='bold', fontfamily=FONT_FAMILY, color='#1e293b')

    # Legend at bottom
    ax.text(1.0, 0.5, "Chú thích chuẩn: ", fontsize=10, fontweight='bold', fontfamily=FONT_FAMILY, color='#0f172a')
    ax.text(2.6, 0.5, "KHÓA CHÍNH (GẠCH CHÂN LIỀN)", fontsize=9.5, fontweight='bold', fontfamily=FONT_FAMILY, color='#0f172a')
    ax.plot([2.6, 6.0], [0.42, 0.42], color='#0f172a', lw=1.4)
    ax.text(7.0, 0.5, "KHÓA NGOẠI (IN NGHIÊNG, GẠCH CHÂN NÉT ĐỨT)", fontsize=9.5, fontstyle='italic', fontweight='bold', fontfamily=FONT_FAMILY, color='#0284c7')
    ax.plot([7.0, 12.0], [0.42, 0.42], color='#0284c7', lw=1.2, ls='--')

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, facecolor='#ffffff', edgecolor='none')
    plt.close()
    print("Relational schema saved to:", output_file)

if __name__ == '__main__':
    draw_chen_erd()
    draw_relational_schema()
