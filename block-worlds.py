import pygame
import sys
import copy

GREEN_TEXT = (106, 176, 76)

COLORS = {
    "A": (255, 90, 95),   
    "B": (43, 192, 228),  
    "C": (255, 190, 60),  
    "D": (155, 89, 182),  
    "E": (46, 204, 113)   
}

# INITIAL: E on B, A on C, D on Table
initial_state = {
    'B':'table','E':'B','C':'table','A':'C','D':'table'
}

pygame.init()

# Lebar window diperluas agar teks tidak menumpuk
WIDTH, HEIGHT = 850, 520
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Block World - STEP MODE")

# ======================
# PENGATURAN FONT (Arial)
# ======================
FONT = pygame.font.SysFont('arial', 28, bold=True) 
TITLE_FONT = pygame.font.SysFont('arial', 48, bold=True)
DESC_TITLE_FONT = pygame.font.SysFont('arial', 22, bold=True) 
DESC_FONT = pygame.font.SysFont('arial', 19) 
BLOCK_FONT = pygame.font.SysFont('arial', 42, bold=True)
MINI_FONT = pygame.font.SysFont('arial', 14, bold=True) 
LABEL_FONT = pygame.font.SysFont('arial', 16, bold=True) 

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED_TEXT = (231, 76, 60)
# GOAL (FIXED SEUAI GAMBAR TERBARU): A on B, C on Table, E on D
goal_state_fixed = {
    'B':'table', 'A':'B', 'C':'table', 'D':'table', 'E':'D'
}

state = copy.deepcopy(initial_state)

table_positions = [280, 400, 520]
RESTING_Y = 75 

gripper_x = 280
gripper_y = RESTING_Y
holding = None

step_index = 0
current_target = None

# ======================
# LOGIKA BLOCK WORLD
# ======================
def is_clear(block, s):
    for b in s:
        if b == holding: continue
        if s[b] == block: return False
    return True

def get_stacks(s):
    stacks = []
    # Urutan kunci dipastikan agar posisi kolom miniatur konsisten (Kiri, Tengah, Kanan)
    order = ['B', 'C', 'D'] 
    for start_node in order:
        if s[start_node] == 'table':
            stack = [start_node]
            cur = start_node
            while True:
                found = None
                for x in s:
                    if s[x] == cur:
                        found = x
                        break
                if not found: break
                stack.append(found)
                cur = found
            stacks.append(stack)
    return stacks

def get_description():
    on_table, on, clear = [], [], []
    for b in state:
        if b == holding: continue
        if state[b] == "table": on_table.append(f"ON-TABLE({b})")
        else:
            if state[b] != holding: on.append(f"ON({b},{state[b]})")
    for b in state:
        is_clear_flag = True
        for x in state:
            if x == holding: continue
            if state[x] == b: is_clear_flag = False
        if is_clear_flag: clear.append(f"CLEAR({b})")
    arm = "ARM-EMPTY" if holding is None else f"HOLDING({holding})"
    return arm, on_table, on, clear

# AI PLANNING LOGIC
def heuristic(s):
    return sum(1 for b in s if s[b] != goal_state_fixed[b])

def neighbors(s):
    res = []
    for b in s:
        if not is_clear(b, s): continue
        for t in list(s.keys()) + ["table"]:
            if b == t: continue
            if t != "table" and not is_clear(t, s): continue
            new_s = copy.deepcopy(s)
            new_s[b] = t
            res.append((b,t,new_s))
    return res

def generate_plan():
    cur = copy.deepcopy(initial_state)
    plan = []
    limit = 50
    while cur != goal_state_fixed and limit > 0:
        neigh = neighbors(cur)
        best = min(neigh, key=lambda x: heuristic(x[2]))
        if heuristic(best[2]) >= heuristic(cur): break
        plan.append((best[0], best[1]))
        cur = best[2]
        limit -= 1
    return plan

plan = generate_plan()

# ======================
# VISUAL FUNCTIONS
# ======================
def draw_3d_block(surface, color, x, y, w, h, text_str, font=None, radius=10):
    if font is None: font = BLOCK_FONT
    s = pygame.Surface((w + 10, h + 10), pygame.SRCALPHA)
    pygame.draw.rect(s, (0, 0, 0, 40), (4, 4, w, h), border_radius=radius)
    pygame.draw.rect(s, color, (0, 0, w, h), border_radius=radius)
    pygame.draw.rect(s, (255, 255, 255, 70), (0, 0, w, h), width=2, border_radius=radius)
    text_surf = font.render(text_str, True, WHITE)
    s.blit(text_surf, (w//2 - text_surf.get_width()//2, h//2 - text_surf.get_height()//2))
    surface.blit(s, (x, y))

def draw_mini_state(s_dict, base_x, base_y, title):
    pygame.draw.rect(screen, (248, 248, 248), (base_x, base_y, 110, 130), border_radius=8)
    pygame.draw.rect(screen, BLACK, (base_x, base_y, 110, 130), 1, border_radius=8)
    label_surf = LABEL_FONT.render(title, True, BLACK)
    screen.blit(label_surf, (base_x + (110 - label_surf.get_width())//2, base_y + 5))

    stacks = get_stacks(s_dict)
    mini_table_pos = [base_x + 15, base_x + 45, base_x + 75]
    mini_table_y = base_y + 95 

    for idx, stack in enumerate(stacks):
        tx = mini_table_pos[idx]
        for i, b in enumerate(stack):
            ty = mini_table_y - i*28
            draw_3d_block(screen, COLORS[b], tx, ty, 22, 22, b, font=MINI_FONT, radius=4)

def draw():
    screen.fill(WHITE)
    title_txt = TITLE_FONT.render("PLANNING", True, BLACK)
    screen.blit(title_txt, title_txt.get_rect(center=(WIDTH // 2, 35)))
    
    draw_text = lambda t, x, y, f=DESC_FONT, c=BLACK: screen.blit(f.render(t, True, c), (x, y))

    # draw_text(f"Step: {step_index}/{len(plan)} (N = next)", 15, 10, FONT)
    # draw_text(f"Mode: {'PICK' if holding is None else 'PLACE'}", WIDTH - 160, 10, FONT)
    pygame.draw.line(screen, BLACK, (15, 65), (WIDTH-15, 65), 2)

    draw_mini_state(initial_state, 20, 85, "INITIAL")
    draw_mini_state(goal_state_fixed, WIDTH - 130, 85, "GOAL")

    stacks = get_stacks(state)
    for idx, stack in enumerate(stacks):
        x = table_positions[idx]
        for i, b in enumerate(stack):
            if b != holding: draw_3d_block(screen, COLORS[b], x, 280 - i*70, 60, 60, b)

    pygame.draw.rect(screen, BLACK, (gripper_x, gripper_y, 60, 10))
    pygame.draw.rect(screen, BLACK, (gripper_x, gripper_y, 8, 20))
    pygame.draw.rect(screen, BLACK, (gripper_x + 52, gripper_y, 8, 20))
    if holding: draw_3d_block(screen, COLORS[holding], gripper_x, gripper_y+20, 60, 60, holding)

    pygame.draw.line(screen, BLACK, (15, 360), (WIDTH-15, 360), 2)
    center_line_x = WIDTH // 2 - 20
    pygame.draw.line(screen, BLACK, (center_line_x, 360), (center_line_x, HEIGHT), 2)

    arm, on_table, on, clear = get_description()
    draw_text("KONDISI BALOK:", 20, 370, DESC_TITLE_FONT)
    y_base = 400 
    draw_text(arm, 20, y_base)
    draw_text(", ".join(on_table), 20, y_base + 25)
    draw_text(", ".join(on), 20, y_base + 50)
    draw_text(", ".join(clear), 20, y_base + 75)

    right_x = center_line_x + 20
    if step_index < len(plan):
        b, t = plan[step_index]
        if holding is None:
            loc = state[b]
            if loc == "table": op, p, a, d = f"PICKUP({b})", f"P: ON-TABLE({b})^CLEAR({b})^ARM-EMPTY", f"A: HOLD({b})", f"D: ON-TABLE({b})^ARM-EMPTY"
            else: op, p, a, d = f"UNSTACK({b},{loc})", f"P: ON({b},{loc})^CLEAR({b})^ARM-EMPTY", f"A: HOLD({b})^CLEAR({loc})", f"D: ON({b},{loc})^ARM-EMPTY"
        else:
            if current_target == "table": op, p, a, d = f"PUTDOWN({holding})", f"P: HOLD({holding})", f"A: ON-TABLE({holding})^ARM-EMPTY", f"D: HOLD({holding})"
            else: op, p, a, d = f"STACK({holding},{t})", f"P: CLEAR({t})^HOLD({holding})", f"A: ON({holding},{t})^ARM-EMPTY", f"D: HOLD({holding})^CLEAR({t})"
        
        draw_text(f"OPERATOR: {op}", right_x, 370, DESC_TITLE_FONT, RED_TEXT)
        draw_text(p, right_x, y_base); draw_text(a, right_x, y_base + 25); draw_text(d, right_x, y_base + 50)
    else:
        draw_text("GOAL REACHED", right_x, 370, DESC_TITLE_FONT, GREEN_TEXT)
        draw_text("Semua balok sudah berada", right_x, y_base)
        draw_text("pada posisi akhir.", right_x, y_base + 25)
    pygame.display.update()

def move_to(x,y):
    global gripper_x, gripper_y
    moving = True
    while moving:
        moving = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
        if abs(gripper_x-x)>5: gripper_x += 5 if gripper_x<x else -5; moving=True
        else: gripper_x = x
        if abs(gripper_y-y)>5: gripper_y += 5 if gripper_y<y else -5; moving=True
        else: gripper_y = y
        draw(); pygame.time.delay(10)

# MAIN LOOP
while True:
    draw()
    for event in pygame.event.get():
        if event.type == pygame.QUIT: pygame.quit(); sys.exit()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_n:
            if holding is None:
                if step_index < len(plan):
                    b, t = plan[step_index]
                    stacks = get_stacks(state)
                    for idx, stack in enumerate(stacks):
                        if b in stack: x, y = table_positions[idx], 280 - stack.index(b)*70
                    move_to(x, y-20); holding, current_target = b, t; move_to(x, RESTING_Y) 
            else:
                stacks = get_stacks(state)
                if current_target == "table": tx, ty = table_positions[0], 280
                else:
                    for idx, stack in enumerate(stacks):
                        if current_target in stack: tx, ty = table_positions[idx], 280 - stack.index(current_target)*70 - 70
                move_to(tx, ty); state[holding], holding = current_target, None; move_to(tx, RESTING_Y); step_index += 1
    pygame.time.delay(10)