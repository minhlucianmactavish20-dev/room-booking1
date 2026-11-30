import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Ellipse, Polygon
import numpy as np

def draw_clean_chen_erd(output_file="erd_chen_notation.png"):
    fig = plt.figure(figsize=(24, 13.5), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor('#ffffff')
    fig.patch.set_facecolor('#ffffff')
    ax.set_xlim(0, 24)
    ax.set_ylim(0, 13.5)
    ax.axis('off')

    BORDER = '#000000'
    LINE = '#000000'
    FONT_FAMILY = 'DejaVu Sans'

    # Entity (Rectangle)
    def entity(x, y, w, h, name):
        r = patches.Rectangle((x - w/2, y - h/2), w, h, fc='#ffffff', ec=BORDER, lw=2.0, zorder=3)
        ax.add_patch(r)
        ax.text(x, y, name, ha='center', va='center', fontsize=12.5, fontweight='bold', fontfamily=FONT_FAMILY, color='#000000', zorder=4)
        return (x, y)

    # Relationship (Diamond)
    def rel(x, y, w, h, name):
        pts = np.array([[x, y + h/2], [x + w/2, y], [x, y - h/2], [x - w/2, y]])
        d = Polygon(pts, closed=True, fc='#ffffff', ec=BORDER, lw=1.8, zorder=3)
        ax.add_patch(d)
        ax.text(x, y, name, ha='center', va='center', fontsize=10.5, fontweight='bold', fontfamily=FONT_FAMILY, color='#000000', zorder=4)
        return (x, y)

    # Attribute (Oval)
    def attr(x, y, text, is_pk=False, is_fk=False, w=1.65, h=0.65):
        ls = '--' if is_fk else '-'
        el = Ellipse((x, y), w, h, fc='#ffffff', ec=BORDER, lw=1.3, ls=ls, zorder=3)
        ax.add_patch(el)
        if is_pk:
            ax.text(x, y, text, ha='center', va='center', fontsize=9, fontweight='bold', fontfamily=FONT_FAMILY, color='#000000', zorder=4)
            slen = len(text) * 0.055
            ax.plot([x - slen, x + slen], [y - 0.14, y - 0.14], color=BORDER, lw=1.5, zorder=4)
        else:
            ax.text(x, y, text, ha='center', va='center', fontsize=8.5, fontfamily=FONT_FAMILY, color='#000000', zorder=4)
        return (x, y)

    def line(p1, p2):
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=LINE, lw=1.2, zorder=2)

    # TITLE
    ax.text(12.0, 12.8, "SƠ ĐỒ THỰC THỂ KẾT HỢP (MÔ HÌNH ER - CHUẨN CHEN)", 
            ha='center', va='center', fontsize=20, fontweight='bold', fontfamily=FONT_FAMILY, color='#000000')
    ax.text(12.0, 12.35, "ĐỀ TÀI WEB 5: HỆ THỐNG ĐẶT LỊCH PHÒNG HỌC & PHÒNG LAB (NHÓM 5)", 
            ha='center', va='center', fontsize=13, fontfamily=FONT_FAMILY, color='#333333')

    # ==========================================
    # 1. VAITRO (Top Left)
    # ==========================================
    vx, vy = 3.5, 10.5
    entity(vx, vy, 2.4, 1.0, "VAITRO")
    attr(1.5, 11.7, "MAVT", is_pk=True); line((vx, vy), (1.5, 11.7))
    attr(3.5, 11.9, "TENVAITRO"); line((vx, vy), (3.5, 11.9))
    attr(1.3, 10.5, "MOTA"); line((vx, vy), (1.3, 10.5))

    # ==========================================
    # 2. NGUOIDUNG (Top Center-Right)
    # ==========================================
    ux, uy = 13.0, 10.5
    entity(ux, uy, 2.8, 1.0, "NGUOIDUNG")
    attr(10.2, 11.9, "MAND", is_pk=True); line((ux, uy), (10.2, 11.9))
    attr(12.1, 12.0, "USERNAME"); line((ux, uy), (12.1, 12.0))
    attr(13.9, 12.0, "MATKHAU"); line((ux, uy), (13.9, 12.0))
    attr(15.7, 11.9, "EMAIL"); line((ux, uy), (15.7, 11.9))
    attr(16.5, 11.0, "HOTEN"); line((ux, uy), (16.5, 11.0))
    attr(16.5, 10.0, "SDT"); line((ux, uy), (16.5, 10.0))
    attr(15.7, 9.1, "VAITRO"); line((ux, uy), (15.7, 9.1))

    # Rel: VAITRO - NGUOIDUNG (CO_VAITRO)
    r_ur = rel(8.2, 10.5, 2.0, 0.9, "CO_VAITRO")
    line((vx + 1.2, vy), (r_ur[0] - 1.0, r_ur[1]))
    line((r_ur[0] + 1.0, r_ur[1]), (ux - 1.4, uy))
    ax.text(5.5, 10.8, "(1,N)", fontsize=10, fontweight='bold')
    ax.text(10.7, 10.8, "(1,1)", fontsize=10, fontweight='bold')

    # ==========================================
    # 3. PHONGHOC (Middle Left)
    # ==========================================
    px, py = 4.5, 6.0
    entity(px, py, 2.6, 1.0, "PHONGHOC")
    attr(2.0, 7.5, "MAPHONG", is_pk=True); line((px, py), (2.0, 7.5))
    attr(3.8, 7.7, "TENPHONG"); line((px, py), (3.8, 7.7))
    attr(1.8, 6.4, "LOAIPHONG"); line((px, py), (1.8, 6.4))
    attr(1.8, 5.3, "TOANHA"); line((px, py), (1.8, 5.3))
    attr(2.3, 4.3, "SUCCHUA"); line((px, py), (2.3, 4.3))
    attr(4.0, 4.4, "TRANGTHAI"); line((px, py), (4.0, 4.4))

    # ==========================================
    # 4. DATPHONG (Middle Right)
    # ==========================================
    bx, by = 16.5, 6.0
    entity(bx, by, 2.8, 1.0, "DATPHONG")
    # Attributes fanning out to right and bottom
    attr(20.0, 7.8, "MADAT", is_pk=True); line((bx, by), (20.0, 7.8))
    attr(20.3, 7.0, "MAND", is_fk=True); line((bx, by), (20.3, 7.0))
    attr(20.4, 6.2, "MAPHONG", is_fk=True); line((bx, by), (20.4, 6.2))
    attr(20.3, 5.4, "NGUOIDUYET", is_fk=True); line((bx, by), (20.3, 5.4))
    attr(20.0, 4.6, "MUCDICH"); line((bx, by), (20.0, 4.6))
    attr(19.2, 3.8, "SONGUOI"); line((bx, by), (19.2, 3.8))
    attr(17.8, 3.4, "GIOBATDAU"); line((bx, by), (17.8, 3.4))
    attr(16.0, 3.3, "GIOKETTHUC"); line((bx, by), (16.0, 3.3))
    attr(14.2, 3.4, "TRANGTHAI"); line((bx, by), (14.2, 3.4))
    attr(12.8, 4.0, "QR_TOKEN"); line((bx, by), (12.8, 4.0))
    attr(12.6, 5.0, "CHECKIN_AT"); line((bx, by), (12.6, 5.0))

    # Rel: NGUOIDUNG - DATPHONG (DAT)
    r_ub = rel(15.2, 8.4, 1.8, 0.85, "DAT")
    line((ux + 0.4, uy - 0.5), (r_ub[0] - 0.2, r_ub[1] + 0.42))
    line((r_ub[0] + 0.2, r_ub[1] - 0.42), (bx - 0.4, by + 0.5))
    ax.text(13.5, 9.4, "(1,N)", fontsize=10, fontweight='bold')
    ax.text(16.2, 7.0, "(1,1)", fontsize=10, fontweight='bold')

    # Rel: PHONGHOC - DATPHONG (DUOC_DAT)
    r_pb = rel(10.5, 6.0, 2.0, 0.9, "DUOC_DAT")
    line((px + 1.3, py), (r_pb[0] - 1.0, r_pb[1]))
    line((r_pb[0] + 1.0, r_pb[1]), (bx - 1.4, by))
    ax.text(6.8, 6.25, "(1,N)", fontsize=10, fontweight='bold')
    ax.text(14.0, 6.25, "(1,1)", fontsize=10, fontweight='bold')

    # Recursive Rel: DATPHONG - DATPHONG (CHUOI_LAP)
    ax.plot([bx + 1.4, bx + 3.2, bx + 3.2, bx + 1.0], [by + 0.2, by + 0.2, by + 2.5, by + 0.5], color=LINE, lw=1.3)
    rel(bx + 3.2, by + 1.35, 2.0, 0.85, "CHUOI_LAP")
    ax.text(bx + 1.6, by + 0.35, "(1,1)", fontsize=9.5, fontweight='bold')
    ax.text(bx + 1.05, by + 0.85, "(1,N)", fontsize=10, fontweight='bold')

    # ==========================================
    # 5. THIETBI (Bottom Left)
    # ==========================================
    tx, ty = 4.5, 1.8
    entity(tx, ty, 2.4, 0.95, "THIETBI")
    attr(2.0, 2.4, "MATB", is_pk=True); line((tx, ty), (2.0, 2.4))
    attr(2.0, 1.4, "TENTB"); line((tx, ty), (2.0, 1.4))
    attr(4.5, 0.7, "HANGSX"); line((tx, ty), (4.5, 0.7))

    # Rel: PHONGHOC - THIETBI (TRANG_BI) (N - M)
    r_pt = rel(7.2, 3.8, 2.0, 0.85, "TRANG_BI")
    line((px + 0.5, py - 0.5), (r_pt[0] - 0.8, r_pt[1] + 0.3))
    line((r_pt[0] - 0.8, r_pt[1] - 0.3), (tx + 0.6, ty + 0.48))
    ax.text(4.8, 4.8, "(1,N)", fontsize=10, fontweight='bold')
    ax.text(5.2, 2.6, "(1,N)", fontsize=10, fontweight='bold')
    attr(9.3, 3.8, "SOLUONG"); line((r_pt[0] + 1.0, r_pt[1]), (8.5, 3.8))

    # ==========================================
    # 6. HANGCHO (Bottom Center-Right)
    # ==========================================
    wx, wy = 11.5, 1.8
    entity(wx, wy, 2.4, 0.95, "HANGCHO")
    attr(9.3, 1.0, "MAHC", is_pk=True); line((wx, wy), (9.3, 1.0))
    attr(11.5, 0.7, "MAPHONG", is_fk=True); line((wx, wy), (11.5, 0.7))
    attr(13.6, 1.0, "MAND", is_fk=True); line((wx, wy), (13.6, 1.0))
    attr(14.3, 1.8, "GIOBATDAU"); line((wx, wy), (14.3, 1.8))
    attr(14.3, 2.6, "GIOKETTHUC"); line((wx, wy), (14.3, 2.6))

    # Rel: PHONGHOC - HANGCHO (CHO_PHONG)
    r_pw = rel(8.2, 2.4, 2.0, 0.85, "CHO_PHONG")
    line((px + 0.8, py - 0.5), (r_pw[0] - 0.8, r_pw[1] + 0.3))
    line((r_pw[0] + 0.8, r_pw[1] - 0.3), (wx - 1.0, wy + 0.48))
    ax.text(6.0, 3.6, "(1,N)", fontsize=10, fontweight='bold')
    ax.text(9.7, 2.2, "(1,1)", fontsize=10, fontweight='bold')

    # LEGEND (Bottom Banner)
    leg_y = 0.45
    ax.add_patch(patches.Rectangle((1.5, leg_y - 0.15), 0.9, 0.3, fc='#ffffff', ec=BORDER, lw=1.6))
    ax.text(2.6, leg_y, ": Thực thể", va='center', fontsize=10, fontfamily=FONT_FAMILY)

    pts_leg = np.array([[4.8, leg_y + 0.16], [5.25, leg_y], [4.8, leg_y - 0.16], [4.35, leg_y]])
    ax.add_patch(Polygon(pts_leg, closed=True, fc='#ffffff', ec=BORDER, lw=1.6))
    ax.text(5.45, leg_y, ": Mối quan hệ", va='center', fontsize=10, fontfamily=FONT_FAMILY)

    ax.add_patch(Ellipse((8.2, leg_y), 0.9, 0.3, fc='#ffffff', ec=BORDER, lw=1.3))
    ax.text(8.85, leg_y, ": Thuộc tính", va='center', fontsize=10, fontfamily=FONT_FAMILY)

    ax.add_patch(Ellipse((12.0, leg_y), 0.9, 0.3, fc='#ffffff', ec=BORDER, lw=1.3))
    ax.text(12.0, leg_y, "PK", ha='center', va='center', fontsize=8.5, fontweight='bold')
    ax.plot([11.8, 12.2], [leg_y - 0.1, leg_y - 0.1], color=BORDER, lw=1.4)
    ax.text(12.65, leg_y, ": Khóa chính (Gạch chân)", va='center', fontsize=10, fontfamily=FONT_FAMILY)

    ax.add_patch(Ellipse((17.2, leg_y), 0.9, 0.3, fc='#ffffff', ec=BORDER, lw=1.3, ls='--'))
    ax.text(17.85, leg_y, ": Khóa ngoại (Nét đứt)", va='center', fontsize=10, fontfamily=FONT_FAMILY)

    ax.text(21.2, leg_y, "(1,1), (1,N): Bản số quan hệ", va='center', fontsize=10, fontweight='bold', fontfamily=FONT_FAMILY)

    plt.savefig(output_file, dpi=300, facecolor='#ffffff', edgecolor='none')
    plt.close()
    print("Clean Chen ERD created at:", output_file)

if __name__ == '__main__':
    draw_clean_chen_erd()
