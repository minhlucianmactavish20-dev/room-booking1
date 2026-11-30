import matplotlib.pyplot as plt
import matplotlib.patches as patches

def draw_erd(output_file="erd_diagram_3nf.png"):
    fig, ax = plt.subplots(figsize=(16, 9), dpi=300)
    fig.patch.set_facecolor('#0b1120')  # Very deep slate
    ax.set_facecolor('#0b1120')
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis('off')

    # Title Banner
    ax.text(8.0, 8.65, "SƠ ĐỒ QUAN HỆ THỰC THỂ (ERD) CHUẨN HÓA 3NF", 
            ha='center', va='center', color='#38bdf8', fontsize=18, fontweight='bold', fontfamily='sans-serif')
    ax.text(8.0, 8.3, "HỆ THỐNG ĐẶT LỊCH PHÒNG HỌC & LAB - NHÓM 5 (WEB 5)", 
            ha='center', va='center', color='#94a3b8', fontsize=11, fontfamily='sans-serif')

    # Color Palette for Entity Headers
    COLOR_USER = '#0284c7'       # Blue
    COLOR_ROLE = '#6366f1'       # Indigo
    COLOR_ROOM = '#059669'       # Emerald
    COLOR_EQUIP = '#d97706'      # Amber
    COLOR_BOOKING = '#e11d48'    # Rose
    COLOR_CHECKIN = '#0d9488'    # Teal
    COLOR_WAIT = '#9333ea'       # Purple
    BOX_BG = '#1e293b'           # Slate 800
    BORDER_COLOR = '#334155'     # Slate 700

    def draw_entity(x, y, w, h, title, header_col, attributes):
        # Card Body
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.15",
                                      facecolor=BOX_BG, edgecolor=BORDER_COLOR, linewidth=1.5, zorder=2)
        ax.add_patch(rect)
        
        # Header Box
        header_h = 0.45
        hdr = patches.FancyBboxPatch((x, y + h - header_h), w, header_h, 
                                     boxstyle="round,pad=0.04,rounding_size=0.15",
                                     facecolor=header_col, edgecolor='none', zorder=3)
        ax.add_patch(hdr)
        # Fix bottom corners of header
        sq = patches.Rectangle((x, y + h - header_h), w, header_h / 2, facecolor=header_col, edgecolor='none', zorder=3)
        ax.add_patch(sq)

        # Header Text
        ax.text(x + w/2, y + h - header_h/2, title, ha='center', va='center', 
                color='#ffffff', fontsize=10.5, fontweight='bold', fontfamily='sans-serif', zorder=4)

        # Attributes List
        curr_y = y + h - header_h - 0.22
        for is_key, text in attributes:
            if is_key == 'PK':
                badge_col = '#f59e0b' # Gold
                ax.text(x + 0.12, curr_y, "PK", color=badge_col, fontsize=8, fontweight='bold', fontfamily='monospace', zorder=4)
                ax.text(x + 0.42, curr_y, text, color='#ffffff', fontsize=8.5, fontweight='bold', fontfamily='sans-serif', zorder=4)
            elif is_key == 'FK':
                badge_col = '#38bdf8' # Cyan
                ax.text(x + 0.12, curr_y, "FK", color=badge_col, fontsize=8, fontweight='bold', fontfamily='monospace', zorder=4)
                ax.text(x + 0.42, curr_y, text, color='#e2e8f0', fontsize=8.5, fontfamily='sans-serif', zorder=4)
            else:
                ax.text(x + 0.22, curr_y, "•", color='#64748b', fontsize=9, zorder=4)
                ax.text(x + 0.42, curr_y, text, color='#cbd5e1', fontsize=8, fontfamily='sans-serif', zorder=4)
            curr_y -= 0.26

    # 1. ROLE (Top Left)
    draw_entity(0.5, 5.2, 2.0, 2.6, "ROLE (Vai trò)", COLOR_ROLE, [
        ('PK', 'role_id : INT'),
        ('-', 'role_code : VARCHAR'),
        ('-', 'role_name : VARCHAR'),
        ('-', 'description : TEXT')
    ])

    # 2. USER_ROLE (Top Mid-Left)
    draw_entity(2.8, 5.2, 2.1, 2.6, "USER_ROLE (Phân quyền)", COLOR_ROLE, [
        ('PK', 'id : INT'),
        ('FK', 'user_id : INT'),
        ('FK', 'role_id : INT'),
        ('-', 'assigned_at : DATETIME')
    ])

    # 3. USER (Top Center)
    draw_entity(5.3, 4.8, 2.6, 3.2, "USER (Người dùng)", COLOR_USER, [
        ('PK', 'user_id : INT'),
        ('-', 'username : VARCHAR'),
        ('-', 'password_hash : VARCHAR'),
        ('-', 'email : VARCHAR'),
        ('-', 'full_name : VARCHAR'),
        ('-', 'is_active : BOOLEAN'),
        ('-', 'date_joined : DATETIME')
    ])

    # 4. ROOM_TYPE (Bottom Left)
    draw_entity(0.5, 1.2, 2.2, 2.8, "ROOM_TYPE (Loại phòng)", COLOR_ROOM, [
        ('PK', 'type_id : INT'),
        ('-', 'type_name : VARCHAR'),
        ('-', 'requires_approval : BOOL'),
        ('-', 'description : TEXT')
    ])

    # 5. ROOM (Bottom Mid-Left)
    draw_entity(3.0, 0.8, 2.5, 3.4, "ROOM (Phòng học / Lab)", COLOR_ROOM, [
        ('PK', 'room_id : INT'),
        ('FK', 'type_id : INT'),
        ('-', 'room_name : VARCHAR'),
        ('-', 'building : VARCHAR(50)'),
        ('-', 'floor : INT'),
        ('-', 'capacity : INT'),
        ('-', 'is_active : BOOLEAN')
    ])

    # 6. ROOM_EQUIPMENT (Bottom Mid-Right)
    draw_entity(5.8, 1.2, 2.3, 2.8, "ROOM_EQUIPMENT", COLOR_EQUIP, [
        ('PK', 'id : INT'),
        ('FK', 'room_id : INT'),
        ('FK', 'equipment_id : INT'),
        ('-', 'quantity : INT'),
        ('-', 'status : VARCHAR(50)')
    ])

    # 7. EQUIPMENT (Bottom Right)
    draw_entity(8.4, 1.2, 2.2, 2.8, "EQUIPMENT (Thiết bị)", COLOR_EQUIP, [
        ('PK', 'equipment_id : INT'),
        ('-', 'equipment_name : VARCHAR'),
        ('-', 'brand : VARCHAR(100)'),
        ('-', 'unit : VARCHAR(20)')
    ])

    # 8. BOOKING (Center Right)
    draw_entity(8.7, 4.4, 3.5, 3.8, "BOOKING (Lượt đặt phòng)", COLOR_BOOKING, [
        ('PK', 'booking_id : INT'),
        ('FK', 'room_id : INT (Phòng)'),
        ('FK', 'user_id : INT (Người đặt)'),
        ('FK', 'approver_id : INT (Người duyệt)'),
        ('FK', 'parent_booking_id : INT (Lặp)'),
        ('-', 'purpose : VARCHAR(255)'),
        ('-', 'attendees : INT (Số người)'),
        ('-', 'start_time : DATETIME'),
        ('-', 'end_time : DATETIME'),
        ('-', 'status : VARCHAR (pending..)'),
        ('-', 'created_at : DATETIME')
    ])

    # 9. CHECKIN_LOG (Top Far-Right)
    draw_entity(12.7, 5.2, 2.8, 2.8, "CHECKIN_LOG (Quét QR)", COLOR_CHECKIN, [
        ('PK', 'checkin_id : INT'),
        ('FK', 'booking_id : INT (1-1)'),
        ('-', 'qr_token : UUIDv4'),
        ('-', 'checked_in_at : DATETIME'),
        ('-', 'is_noshow : BOOLEAN')
    ])

    # 10. WAITLIST (Bottom Far-Right)
    draw_entity(12.7, 1.2, 2.8, 2.8, "WAITLIST (Hàng chờ)", COLOR_WAIT, [
        ('PK', 'waitlist_id : INT'),
        ('FK', 'room_id : INT'),
        ('FK', 'user_id : INT'),
        ('-', 'start_time : DATETIME'),
        ('-', 'end_time : DATETIME'),
        ('-', 'is_notified : BOOLEAN')
    ])

    # ---------------- CONNECTOR ARROWS & RELATIONS ----------------
    def draw_rel(p1, p2, label1="", label2="", col="#64748b", style="-", curved=0):
        # Draw connection line
        if curved == 0:
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=col, linestyle=style, linewidth=1.5, zorder=1)
        else:
            mid_x = (p1[0] + p2[0]) / 2
            mid_y = (p1[1] + p2[1]) / 2 + curved
            ax.annotate('', xy=p2, xytext=p1,
                        arrowprops=dict(arrowstyle="-", color=col, lw=1.5,
                                        connectionstyle=f"arc3,rad={curved}"), zorder=1)
            
        # Draw cardinalities
        if label1:
            ax.text(p1[0], p1[1], label1, color='#38bdf8', fontsize=8, fontweight='bold', zorder=5,
                    bbox=dict(boxstyle="square,pad=0.1", fc='#0b1120', ec='none'))
        if label2:
            ax.text(p2[0], p2[1], label2, color='#f43f5e', fontsize=8, fontweight='bold', zorder=5,
                    bbox=dict(boxstyle="square,pad=0.1", fc='#0b1120', ec='none'))

    # ROLE (1) -> USER_ROLE (N)
    draw_rel((2.5, 6.5), (2.8, 6.5), " 1 ", " N ", col="#818cf8")
    # USER (1) -> USER_ROLE (N)
    draw_rel((5.3, 6.5), (4.9, 6.5), " 1 ", " N ", col="#38bdf8")

    # ROOM_TYPE (1) -> ROOM (N)
    draw_rel((2.7, 2.4), (3.0, 2.4), " 1 ", " N ", col="#34d399")

    # ROOM (1) -> ROOM_EQUIPMENT (N)
    draw_rel((5.5, 2.4), (5.8, 2.4), " 1 ", " N ", col="#fbbf24")
    # EQUIPMENT (1) -> ROOM_EQUIPMENT (N)
    draw_rel((8.4, 2.4), (8.1, 2.4), " 1 ", " N ", col="#fbbf24")

    # USER (1) -> BOOKING (N) (places)
    draw_rel((7.9, 6.8), (8.7, 6.8), " 1 ", " N ", col="#38bdf8")

    # ROOM (1) -> BOOKING (N)
    draw_rel((5.5, 3.2), (8.7, 4.8), " 1 ", " N ", col="#34d399")

    # BOOKING (1) -> CHECKIN_LOG (1)
    draw_rel((12.2, 6.6), (12.7, 6.6), " 1 ", " 1 ", col="#2dd4bf")

    # BOOKING (1) -> WAITLIST (N) / ROOM & USER to WAITLIST
    draw_rel((12.2, 4.8), (12.7, 3.2), " 1 ", " N ", col="#c084fc")

    # Footer Notes
    legend_y = 0.35
    ax.text(0.5, legend_y, "PK: Primary Key (Khoa chinh)    |    FK: Foreign Key (Khoa ngoai)    |    1 - N: Quan he Mot - Nhieu    |    1 - 1: Quan he Mot - Mot",
            color='#94a3b8', fontsize=9.5, fontweight='bold', fontfamily='sans-serif')
    ax.text(15.5, legend_y, "Chuan 3NF (Loai bo phu thuoc ham & da tri)", 
            ha='right', color='#38bdf8', fontsize=9.5, fontweight='bold', fontfamily='sans-serif')

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print("ERD image successfully created at:", output_file)

if __name__ == '__main__':
    draw_erd()
