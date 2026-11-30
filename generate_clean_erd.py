import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Ellipse, Polygon
import numpy as np

def generate_super_clean_erd(output_file, bg_color='#ffffff', text_color='#000000', border_color='#000000'):
    is_dark = (bg_color != '#ffffff')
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

    FONT_FAMILY = 'DejaVu Sans'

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
    ax.text(13.0, 13.8, "SƠ ĐỒ THỰC THỂ QUAN HỆ (MÔ HÌNH ER)", 
            ha='center', va='center', fontsize=22, fontweight='bold', fontfamily=FONT_FAMILY, color=text_c)
    ax.text(13.0, 13.25, "HỆ THỐNG ĐẶT LỊCH PHÒNG HỌC & PHÒNG LAB (WEB 5 - NHÓM 5)", 
            ha='center', va='center', fontsize=13.5, fontfamily=FONT_FAMILY, color=line_color)

    # ==========================================
    # 1. VAITRO (Top Left)
    # ==========================================
    vx, vy = 3.6, 11.2
    entity(vx, vy, 2.6, 1.0, "VAITRO")
    attr(1.5, 12.4, "MAVT", is_pk=True); line((vx, vy), (1.5, 12.4))
    attr(3.6, 12.6, "TENVAITRO"); line((vx, vy), (3.6, 12.6))
    attr(1.4, 11.2, "MOTA"); line((vx, vy), (1.4, 11.2))

    # ==========================================
    # 2. NGUOIDUNG (Top Center-Right)
    # ==========================================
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

    # ==========================================
    # 3. PHONGHOC (Middle Left)
    # ==========================================
    px, py = 4.0, 6.2
    entity(px, py, 2.8, 1.0, "PHONGHOC")
    attr(1.4, 7.8, "MAPHONG", is_pk=True); line((px, py), (1.4, 7.8))
    attr(3.4, 8.0, "TENPHONG"); line((px, py), (3.4, 8.0))
    attr(1.2, 6.7, "LOAIPHONG"); line((px, py), (1.2, 6.7))
    attr(1.2, 5.5, "TOANHA"); line((px, py), (1.2, 5.5))
    attr(1.6, 4.3, "SUCCHUA"); line((px, py), (1.6, 4.3))
    attr(3.4, 4.3, "TRANGTHAI"); line((px, py), (3.4, 4.3))

    # ==========================================
    # 4. DATPHONG (Middle Right)
    # ==========================================
    bx, by = 18.5, 6.2
    entity(bx, by, 3.2, 1.0, "DATPHONG")
    
    # Attributes neatly arranged on Right and Bottom (NO CROSSING!)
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

    # Recursive Loop: CHUOI_LAP - arches high above DATPHONG cleanly
    ax.plot([bx - 0.5, bx - 0.5, bx + 1.2, bx + 1.2], 
            [by + 0.5, by + 1.8, by + 1.8, by + 0.5], 
            color=line_color, lw=1.6)
    rel(bx + 0.35, by + 1.8, 2.2, 0.85, "CHUOI_LAP")
    ax.text(bx - 0.9, by + 1.2, "(1,1)", fontsize=10.5, fontweight='bold', color=text_c)
    ax.text(bx + 1.4, by + 1.2, "(1,N)", fontsize=11, fontweight='bold', color=text_c)

    # ==========================================
    # 5. THIETBI (Bottom Left)
    # ==========================================
    tx, ty = 4.0, 1.6
    entity(tx, ty, 2.6, 1.0, "THIETBI")
    attr(1.4, 2.3, "MATB", is_pk=True); line((tx, ty), (1.4, 2.3))
    attr(1.4, 1.1, "TENTB"); line((tx, ty), (1.4, 1.1))
    attr(4.0, 0.4, "HANGSX"); line((tx, ty), (4.0, 0.4))

    # Rel: PHONGHOC - THIETBI (TRANG_BI) (N - M)
    r_pt = rel(4.0, 3.8, 2.2, 0.9, "TRANG_BI")
    line((px, py - 0.5), (r_pt[0], r_pt[1] + 0.45))
    line((r_pt[0], r_pt[1] - 0.45), (tx, ty + 0.5))
    ax.text(4.25, 4.8, "(1,N)", fontsize=11, fontweight='bold', color=text_c)
    ax.text(4.25, 2.6, "(1,N)", fontsize=11, fontweight='bold', color=text_c)
    attr(6.8, 3.8, "SOLUONG"); line((r_pt[0] + 1.1, r_pt[1]), (5.88, 3.8))

    # ==========================================
    # 6. HANGCHO (Bottom Center-Right)
    # ==========================================
    wx, wy = 11.5, 1.6
    entity(wx, wy, 2.6, 1.0, "HANGCHO")
    attr(9.2, 0.6, "MAHC", is_pk=True); line((wx, wy), (9.2, 0.6))
    attr(11.5, 0.4, "MAPHONG", is_fk=True); line((wx, wy), (11.5, 0.4))
    attr(13.8, 0.6, "MAND", is_fk=True); line((wx, wy), (13.8, 0.6))
    attr(14.6, 1.5, "GIOBATDAU"); line((wx, wy), (14.6, 1.5))
    attr(14.6, 2.5, "GIOKETTHUC"); line((wx, wy), (14.6, 2.5))

    # Rel: PHONGHOC - HANGCHO (CHO_PHONG)
    r_pw = rel(8.0, 2.5, 2.2, 0.9, "CHO_PHONG")
    line((px + 1.0, py - 0.5), (r_pw[0] - 0.9, r_pw[1] + 0.4))
    line((r_pw[0] + 0.9, r_pw[1] - 0.4), (wx - 1.1, wy + 0.5))
    ax.text(5.8, 3.7, "(1,N)", fontsize=11, fontweight='bold', color=text_c)
    ax.text(9.8, 2.2, "(1,1)", fontsize=11, fontweight='bold', color=text_c)

    # LEGEND
    leg_y = 0.45
    ax.add_patch(patches.Rectangle((1.5, leg_y - 0.18), 1.1, 0.36, fc=card_bg, ec=border_c, lw=1.8))
    ax.text(2.8, leg_y, ": Thực thể", va='center', fontsize=11, fontfamily=FONT_FAMILY, color=text_c)

    pts_leg = np.array([[5.5, leg_y + 0.2], [6.05, leg_y], [5.5, leg_y - 0.2], [4.95, leg_y]])
    ax.add_patch(Polygon(pts_leg, closed=True, fc=card_bg, ec=border_c, lw=1.8))
    ax.text(6.3, leg_y, ": Mối quan hệ", va='center', fontsize=11, fontfamily=FONT_FAMILY, color=text_c)

    ax.add_patch(Ellipse((9.7, leg_y), 1.1, 0.36, fc=card_bg, ec=border_c, lw=1.5))
    ax.text(10.45, leg_y, ": Thuộc tính", va='center', fontsize=11, fontfamily=FONT_FAMILY, color=text_c)

    ax.add_patch(Ellipse((14.3, leg_y), 1.1, 0.36, fc=card_bg, ec=border_c, lw=1.5))
    ax.text(14.3, leg_y, "PK", ha='center', va='center', fontsize=9.5, fontweight='bold', color=pk_color)
    ax.plot([14.1, 14.5], [leg_y - 0.11, leg_y - 0.11], color=pk_line, lw=1.6)
    ax.text(15.1, leg_y, ": Khóa chính (Gạch chân)", va='center', fontsize=11, fontfamily=FONT_FAMILY, color=text_c)

    ax.add_patch(Ellipse((20.4, leg_y), 1.1, 0.36, fc=card_bg, ec=border_c, lw=1.5, ls='--'))
    ax.text(21.2, leg_y, ": Khóa ngoại (Nét đứt)", va='center', fontsize=11, fontfamily=FONT_FAMILY, color=text_c)

    ax.text(24.3, leg_y, "(1,1), (1,N): Bản số", va='center', fontsize=11, fontweight='bold', fontfamily=FONT_FAMILY, color=text_c)

    plt.savefig(output_file, dpi=300, facecolor=bg_color, edgecolor='none')
    plt.close()
    print("Generated clean ERD at:", output_file)

if __name__ == '__main__':
    generate_super_clean_erd("erd_clean_white.png", bg_color='#ffffff')
    generate_super_clean_erd("erd_clean_dark.png", bg_color='#0f172a', text_color='#ffffff', border_color='#38bdf8')
