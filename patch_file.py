with open(r'C:\Users\QUOC BAO\Documents\room-booking-main\room-booking-main\build_perfect_erd_and_slides.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
skip = False
for i, line in enumerate(lines):
    if i == 162 and 'MAHC' in line:
        skip = True
        new_lines.append('    attr(8.8, 0.8, "MAHC", is_pk=True); line((wx, wy), (8.8, 0.8))\n')
        new_lines.append('    attr(10.6, 0.6, "MAPHONG", is_fk=True); line((wx, wy), (10.6, 0.6))\n')
        new_lines.append('    attr(12.4, 0.6, "MAND", is_fk=True); line((wx, wy), (12.4, 0.6))\n')
        new_lines.append('    attr(14.2, 0.8, "BATDAU_HC"); line((wx, wy), (14.2, 0.8))\n')
        new_lines.append('    attr(14.5, 1.8, "KETTHUC_HC"); line((wx, wy), (14.5, 1.8))\n')
        new_lines.append('\n')
        new_lines.append('    # Rel: PHONGHOC - HANGCHO (CHO_PHONG)\n')
        new_lines.append('    r_pw = rel(8.0, 2.8, 2.2, 0.9, "CHO_PHONG")\n')
        new_lines.append('    line((px + 1.2, py - 0.4), (r_pw[0] - 0.9, r_pw[1] + 0.4))\n')
        new_lines.append('    line((r_pw[0] + 0.9, r_pw[1] - 0.4), (wx - 1.2, wy + 0.5))\n')
        new_lines.append('    ax.text(6.0, 4.2, "(1,N)", fontsize=11, fontweight=\'bold\', color=text_c)\n')
        new_lines.append('    ax.text(9.8, 2.3, "(1,1)", fontsize=11, fontweight=\'bold\', color=text_c)\n')
        new_lines.append('\n')
        new_lines.append('    # LEGEND (Bottom Banner)\n')
        new_lines.append('    leg_y = 0.2\n')
        new_lines.append('    ax.add_patch(patches.Rectangle((1.5, leg_y - 0.15), 1.0, 0.3, fc=card_bg, ec=border_c, lw=1.8))\n')
        new_lines.append('    ax.text(2.65, leg_y, ": Thực thể", va=\'center\', fontsize=10.5, fontfamily=FONT_FAMILY, color=text_c)\n')
        new_lines.append('\n')
        new_lines.append('    pts_leg = np.array([[5.2, leg_y + 0.16], [5.7, leg_y], [5.2, leg_y - 0.16], [4.7, leg_y]])\n')
        new_lines.append('    ax.add_patch(Polygon(pts_leg, closed=True, fc=card_bg, ec=border_c, lw=1.8))\n')
        new_lines.append('    ax.text(5.95, leg_y, ": Mối quan hệ", va=\'center\', fontsize=10.5, fontfamily=FONT_FAMILY, color=text_c)\n')
        new_lines.append('\n')
        new_lines.append('    ax.add_patch(Ellipse((8.8, leg_y), 1.0, 0.3, fc=card_bg, ec=border_c, lw=1.5))\n')
        new_lines.append('    ax.text(9.5, leg_y, ": Thuộc tính", va=\'center\', fontsize=10.5, fontfamily=FONT_FAMILY, color=text_c)\n')
        new_lines.append('\n')
        new_lines.append('    ax.add_patch(Ellipse((13.0, leg_y), 1.0, 0.3, fc=card_bg, ec=border_c, lw=1.5))\n')
        new_lines.append('    ax.text(13.0, leg_y, "PK", ha=\'center\', va=\'center\', fontsize=9, fontweight=\'bold\', color=pk_color)\n')
        new_lines.append('    ax.plot([12.8, 13.2], [leg_y - 0.09, leg_y - 0.09], color=pk_line, lw=1.6)\n')
        new_lines.append('    ax.text(13.75, leg_y, ": Khóa chính (Gạch chân)", va=\'center\', fontsize=10.5, fontfamily=FONT_FAMILY, color=text_c)\n')
        new_lines.append('\n')
        new_lines.append("    ax.add_patch(Ellipse((19.0, leg_y), 1.0, 0.3, fc=card_bg, ec=border_c, lw=1.5, ls='--'))\n")
        new_lines.append('    ax.text(19.75, leg_y, ": Khóa ngoại (Nét đứt)", va=\'center\', fontsize=10.5, fontfamily=FONT_FAMILY, color=text_c)\n')
        new_lines.append('\n')
        new_lines.append('    ax.text(23.2, leg_y, "(1,1), (1,N): Bản số", va=\'center\', fontsize=10.5, fontweight=\'bold\', fontfamily=FONT_FAMILY, color=text_c)\n')
    elif skip and i <= 196:
        continue
    else:
        skip = False
        new_lines.append(line)

with open(r'C:\Users\QUOC BAO\Documents\room-booking-main\room-booking-main\build_perfect_erd_and_slides.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
print("Updated successfully!")
