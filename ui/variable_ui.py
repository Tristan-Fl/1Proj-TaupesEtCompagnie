# Espace titre boutons
spaceTilte = 0.22

# Boutons
btn_w, btn_h = 320, 60
spacing = 18
margin_left = 60
target_offset = 20
anim_speed = 0.18

# Zoom des menu
current_zoom = 1.0
target_zoom = 1.0

welcome_zoom = 1.0
menu_zoom = 1.15
settigs_zoom = 1.35
mode_zoom = 1.45
custom_zoom = 1.75
players_zoom = 2
version_zoom = 2.2
orientation_zoom = 2.5
loading_zoom = 4

victory_zoom = 1.45

# In game
player_colors = [(220,70,70),(70,120,220),(70,200,70),(220,190,60)]
dead_color = (128,128,128)

your_turn_color = (255, 210, 50)
eliminated_color = (170, 170, 170)

# Assets des menu
asset_files = {
            'pawn_red':'assets/pawn/pion_rouge.png',
            'pawn_yellow':'assets/pawn/pion_jaune.png',
            'pawn_blue':'assets/pawn/pion_bleu.png',
            'pawn_green':'assets/pawn/pion_vert.png',
            'hole':'assets/trap/trappe1.png',
            'disk_return':'assets/disk/disk_return.png',
            'disk_1':'assets/disk/disk1.png',
            'disk_2':'assets/disk/disk2.png',
            'disk_3':'assets/disk/disk3.png',
            'disk_4':'assets/disk/disk4.png',
        }

# Hover tuile hex
COLORS = {
    'normal': (30, 30, 30),
    'hole': (30, 30, 30),
    'special': (255, 255, 0),
    'occupied': (30, 30, 30),
}

# Phase de jeux
PHASE_LABELS = {
    'PLACEMENT': ("PLACEMENT", (100, 200, 255)),
    'WAIT_DISK': ("PICK A DISK", (255, 200, 80)),
    'SELECT_PAWN': ("SELECT PAWN", (180, 120, 255)),
    'MOVE': ("MOVE PAWN", (100, 255, 150)),
}

# Type de case board
def get_tile_color(tile):
    if tile.get_hole():
        return COLORS['hole']
    elif tile.get_special():
        return COLORS['special']
    elif tile.is_occupied():
        return COLORS['occupied']
    return COLORS['normal']