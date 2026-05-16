# =========================================================
# main.py – Differential Odyssey v9  (FREEZE-FREE)
#
# Estructura de archivos:
#   styles.py  → paleta, fuentes, utilidades de dibujo UI
#   nivel1.py  → Nivel 1: Caida Libre       (fondo ciudad)
#   nivel2.py  → Nivel 2: Cauchy-Euler      (fondo industrial)
#   nivel3.py  → Nivel 3: Laplace           (fondo cyber)
#   nivel4.py  → Nivel 4: Integracion Final (fondo laboratorio)
#   main.py    → loop principal, jugador, enemigos, HUD, UI
# =========================================================
import pygame, random, math, sys
pygame.init()

# ── Pantalla y reloj ──────────────────────────────────────
from styles import WIDTH, HEIGHT
FPS    = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Differential Odyssey v9")
clock  = pygame.time.Clock()

# Inyectar screen en styles ANTES de importar el resto
import styles as _styles
_styles.screen = screen

# ── Importar estilos y niveles ────────────────────────────
from styles import (
    BLACK, WHITE, CYAN, CYAN_DIM, GREEN_NEO, GREEN_DIM,
    PURPLE_NEO, YELLOW_NEO, YELLOW_DIM, ORANGE_NEO,
    RED_NEO, RED_DIM, BLUE_NEO, GREY_MED,
    font_title, font_big, font_medium, font_small, font_tiny,
    draw_neon_panel, draw_glow_rect, draw_text_glow,
    wrap_text, draw_math_graph,
)
import nivel1, nivel2, nivel3, nivel4
from nivel4 import build_lab_skies

# ── Estado global ─────────────────────────────────────────
STATE         = "intro"
current_level = 1
MAX_LEVELS    = 4
ticks         = 0

ui = {"anim": 0, "graph_anim": 0.0, "graph_done": False,
      "q": None, "selected": 0, "answered": False, "correct": False}

# ── Shake / Glitch ────────────────────────────────────────
shake_frames    = 0
shake_intensity = 6
shake_offset    = (0, 0)
glitch_frames   = 0

def trigger_shake(f=16, i=6):
    global shake_frames, shake_intensity
    shake_frames = f; shake_intensity = i

def trigger_glitch(f=6):
    global glitch_frames
    glitch_frames = f

def update_shake():
    global shake_frames, shake_offset
    if shake_frames > 0:
        s = int(shake_intensity * shake_frames / 16)
        shake_offset = (random.randint(-s,s), random.randint(-s,s))
        shake_frames -= 1
    else:
        shake_offset = (0, 0)

def apply_glitch():
    global glitch_frames
    if glitch_frames > 0:
        sy  = random.randint(0, HEIGHT-30)
        sh  = min(random.randint(4,24), HEIGHT-sy)
        reg = screen.subsurface(pygame.Rect(0,sy,WIDTH,sh)).copy()
        screen.blit(reg, (random.randint(-8,8), sy))
        glitch_frames -= 1

# ── Partículas ────────────────────────────────────────────
particles    = []
MAX_PARTICLES = 120

def spawn_particles(x, y, color=None, count=10, speed=5):
    color = color or CYAN
    room  = MAX_PARTICLES - len(particles)
    count = min(count, room)
    for _ in range(count):
        a   = random.uniform(0, math.pi*2)
        spd = random.uniform(1, speed)
        particles.append({'x':x,'y':y,
                          'vx':math.cos(a)*spd,'vy':math.sin(a)*spd,
                          'life':random.uniform(.5,1.),
                          'size':random.uniform(2,4),
                          'color':color})

def update_draw_particles():
    for p in particles[:]:
        p['x'] += p['vx']; p['y'] += p['vy']
        p['vy'] += .09;    p['life'] -= .022
        if p['life'] <= 0:
            particles.remove(p); continue
        sz = max(1, int(p['size']*p['life']))
        pygame.draw.circle(screen,
            tuple(int(c*p['life']) for c in p['color']),
            (int(p['x']), int(p['y'])), sz)

# ── Carga de niveles ──────────────────────────────────────
_nivel_modules = {1: nivel1, 2: nivel2, 3: nivel3, 4: nivel4}

levels = {lv: mod.get_level_data() for lv, mod in _nivel_modules.items()}

MOVING_BASE = {
    1: nivel1.MOVING_BASE,
    2: nivel2.MOVING_BASE,
    3: nivel3.MOVING_BASE,
    4: nivel4.MOVING_BASE,
}

APPS = {lv: levels[lv]["apps"] for lv in levels}

# ── Fondo ─────────────────────────────────────────────────
def draw_background():
    if STATE == "victory":
        screen.fill((0, 0, 0))
        return
    mod = _nivel_modules.get(current_level)
    if mod is not None:
        mod.draw_bg(screen, ticks)
    else:
        screen.fill((0, 0, 0))

# ── Jugador ───────────────────────────────────────────────
class Player:
    def __init__(self):
        self.radius = 14; self.lives = 5
        self.invincible = 0; self.trail = []
        self.reset()

    def reset(self):
        self.x, self.y = 100.0, 640.0
        self.vx, self.vy = 0.0, 0.0
        self.on_ground = False
        self.invincible = 100
        self.trail = []

    def rect(self):
        return pygame.Rect(int(self.x)-self.radius, int(self.y)-self.radius,
                           self.radius*2, self.radius*2)

    def update_trail(self):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 18: self.trail.pop(0)

    def draw(self):
        for i, (tx, ty) in enumerate(self.trail[-14:]):
            a  = (i+1)/14; sz = max(1, int(self.radius*a*.5))
            pygame.draw.circle(screen, (0,int(150*a),int(255*a)), (int(tx),int(ty)), sz)
        fl = 1.0 if self.invincible%6 < 4 else 0.3
        glow_c = (0, int(40*fl), int(70*fl))
        pygame.draw.circle(screen, glow_c, (int(self.x),int(self.y)), self.radius+6)
        col = (int(18*fl), int(155*fl), int(245*fl))
        pygame.draw.circle(screen, col,  (int(self.x),int(self.y)), self.radius)
        pygame.draw.circle(screen, CYAN, (int(self.x),int(self.y)), self.radius, 2)
        pygame.draw.circle(screen, WHITE,(int(self.x)-4,int(self.y)-4), 3)

player = Player()

# ── Enemigos ──────────────────────────────────────────────
class Enemy:
    def __init__(self, x, y, w, h, speed, color=None, patrol=None):
        self.rect   = pygame.Rect(x, y, w, h)
        self.speed  = speed; self.direction = 1
        self.color  = color or ORANGE_NEO
        self.patrol = patrol
        self.anim_t = 0

    def update(self):
        self.rect.x += self.speed * self.direction
        lo, hi = self.patrol if self.patrol else (0, WIDTH)
        if self.rect.left < lo or self.rect.right > hi:
            self.direction *= -1
        self.anim_t += 1

    def draw(self):
        pulse = .65+.35*math.sin(ticks*.05)
        col   = tuple(int(c*pulse) for c in self.color)
        draw_glow_rect(screen, col, self.rect, radius=5, glow_r=6, alpha=50)
        cx, cy = self.rect.centerx, self.rect.centery
        rot    = math.sin(self.anim_t*.04)*.4
        for ang in [rot, rot+math.pi/2]:
            dx = int(math.cos(ang)*8); dy = int(math.sin(ang)*8)
            pygame.draw.line(screen, WHITE, (cx-dx,cy-dy), (cx+dx,cy+dy), 2)

# ── Láser temporizado ─────────────────────────────────────
class LaserTimer:
    def __init__(self, rect, on_t, off_t, phase=0, color=None, horizontal=False):
        self.rect       = rect
        self.on_t       = on_t; self.off_t = off_t
        self.phase      = phase
        self.color      = color or CYAN
        self.horizontal = horizontal

    def is_active(self):
        return (ticks+self.phase) % (self.on_t+self.off_t) < self.on_t

    def draw(self):
        active = self.is_active()
        if active:
            pulse = .6+.4*math.sin(ticks*.08)
            col   = tuple(int(c*pulse) for c in self.color)
            gr    = pygame.Rect(self.rect.x-4, self.rect.y-4,
                                self.rect.width+8, self.rect.height+8)
            dim   = tuple(c//4 for c in col)
            pygame.draw.rect(screen, dim, gr)
            pygame.draw.rect(screen, col, self.rect)
            inner = pygame.Rect(self.rect.x+2, self.rect.y+2,
                                max(1,self.rect.width-4), max(1,self.rect.height-4))
            pygame.draw.rect(screen, WHITE, inner)
        else:
            pygame.draw.rect(screen, tuple(c//8 for c in self.color), self.rect)
            cycle = self.on_t + self.off_t
            pos   = (ticks+self.phase) % cycle
            if pos > self.on_t + self.off_t*0.6:
                wa = int(30*math.sin((pos-self.on_t)*math.pi/self.off_t*5))
                if wa > 0:
                    pygame.draw.rect(screen,
                        tuple(min(255,c//3) for c in self.color), self.rect, 2)

# ── Fábricas de objetos de nivel ──────────────────────────
def make_moving(lv):
    return [pygame.Rect(x,y,w,h) for x,y,w,h in MOVING_BASE[lv]]

def make_lasers(lv):
    if lv == 1: return []
    if lv == 2:
        return [LaserTimer(pygame.Rect(692,340,8,390), 80,70, 0, RED_NEO),
                LaserTimer(pygame.Rect(978,210,8,520), 70,85,40, RED_NEO)]
    if lv == 3:
        return [LaserTimer(pygame.Rect(468,448,8,282), 55,80, 0, CYAN),
                LaserTimer(pygame.Rect(715,145,8,415), 50,75,28, CYAN),
                LaserTimer(pygame.Rect(1092,255,8,475),45,85,62, PURPLE_NEO),
                LaserTimer(pygame.Rect(252,548,188,8), 60,70,18, PURPLE_NEO, horizontal=True)]
    if lv == 4:
        return [LaserTimer(pygame.Rect(498,338,8,288), 55,75, 0, RED_NEO),
                LaserTimer(pygame.Rect(835,272,8,368), 50,70,20, ORANGE_NEO),
                LaserTimer(pygame.Rect(1008,168,8,328),48,72,38, RED_NEO),
                LaserTimer(pygame.Rect(348,478,222,8), 58,68,44, PURPLE_NEO, horizontal=True),
                LaserTimer(pygame.Rect(918,502,195,8), 52,72,30, CYAN,       horizontal=True)]
    return []

def make_enemies(lv):
    if lv == 1: return [Enemy(560,688,38,38,2.5,ORANGE_NEO,(430,870))]
    if lv == 2: return [Enemy(245,688,38,38,3.5,PURPLE_NEO,(95,450)),
                        Enemy(910,448,38,38,2.8,PURPLE_NEO,(820,1085))]
    if lv == 3: return [Enemy(165,688,38,38,4.0,CYAN,    (72,358)),
                        Enemy(882,380,38,38,3.6,CYAN,    (790,1075)),
                        Enemy(1215,688,38,38,5.0,BLUE_NEO,(1058,1375))]
    if lv == 4: return [Enemy(352,688,38,38,4.5,RED_NEO,   (208,558)),
                        Enemy(835,688,38,38,5.5,ORANGE_NEO,(598,870)),
                        Enemy(1068,368,38,38,5.0,RED_NEO,  (918,1272))]
    return []

# ── Estado de nivel ───────────────────────────────────────
_level_state = {}

def get_level_state(lv=None):
    if lv is None: lv = current_level
    if lv not in _level_state:
        _level_state[lv] = {
            "moving":  make_moving(lv),
            "lasers":  make_lasers(lv),
            "enemies": make_enemies(lv),
        }
    return _level_state[lv]

def reset_level_state(lv=None):
    if lv is None: lv = current_level
    _level_state.pop(lv, None)

def shuffle_question(q):
    ct   = q["options"][q["correct"]]
    opts = q["options"][:]
    random.shuffle(opts)
    return {"text":q["text"],"options":opts,
            "correct":opts.index(ct),"explanation":q["explanation"]}

# ── Física ────────────────────────────────────────────────
def get_gravity():
    return levels[current_level]["gravity"]

def move_player():
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]  or keys[pygame.K_a]: player.vx -= .62
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]: player.vx += .62
    if ((keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w])
            and player.on_ground):
        player.vy = -13.5; player.on_ground = False
        spawn_particles(player.x, player.y+player.radius, CYAN, count=7, speed=3)
    player.vy += get_gravity(); player.vx *= .90
    if current_level == 3:
        player.vx += math.cos(ticks/200)*.04
    player.x += player.vx; player.y += player.vy
    player.x  = max(player.radius, min(WIDTH-player.radius, player.x))

def do_collisions():
    player.on_ground = False
    r  = player.rect(); st = get_level_state()
    for plat in levels[current_level]["platforms"] + st["moving"]:
        if r.colliderect(plat):
            if player.vy >= 0 and player.y < plat.centery:
                player.y = plat.top-player.radius; player.vy = 0; player.on_ground = True
            elif player.vy < 0:
                player.y = plat.bottom+player.radius; player.vy = 0

def update_platforms():
    st   = get_level_state(); base = MOVING_BASE[current_level]
    for i, plat in enumerate(st["moving"]):
        bx, by, bw, bh = base[i]
        plat.x = bx + int(math.sin(ticks/58+i*1.5)*88)

def update_enemies():
    for e in get_level_state()["enemies"]: e.update()

# ── Dibujo de plataformas, spikes, meta ───────────────────
def draw_platform(rect, color=GREEN_NEO, moving=False):
    body = tuple(max(0, c//4) for c in color)
    pygame.draw.rect(screen, body,  rect, border_radius=4)
    pygame.draw.rect(screen, color, pygame.Rect(rect.x,rect.y,rect.width,4), border_radius=3)
    pygame.draw.rect(screen, color, rect, 2, border_radius=4)
    if moving:
        a_trail = int(30+20*math.sin(ticks*.06))
        tc = tuple(int(c*a_trail/50) for c in color)
        pygame.draw.rect(screen, tc, (rect.x, rect.y+rect.height, rect.width, 3))

def draw_spike(rect):
    n = max(1, rect.width//20)
    w = rect.width // n
    for i in range(n):
        bx  = rect.x+i*w
        pts = [(bx+w//2,rect.y),(bx+2,rect.y+rect.height),(bx+w-2,rect.y+rect.height)]
        pygame.draw.polygon(screen, RED_NEO, pts)
        pygame.draw.polygon(screen, (220,80,80), pts, 1)

def draw_goal(rect):
    pulse    = .55+.45*math.sin(ticks*.048)
    col      = tuple(int(c*pulse) for c in YELLOW_NEO)
    gsz      = 10
    outer    = pygame.Rect(rect.x-gsz, rect.y-gsz, rect.width+gsz*2, rect.height+gsz*2)
    glow_col = tuple(int(c*pulse*0.15) for c in YELLOW_NEO)
    pygame.draw.rect(screen, glow_col, outer, border_radius=18)
    pygame.draw.rect(screen, (26,20,0), rect, border_radius=8)
    pygame.draw.rect(screen, col,       rect, 3, border_radius=8)
    cx, cy = rect.centerx, rect.centery
    r_out  = min(rect.width,rect.height)//2-7
    r_in   = r_out//2
    star   = []
    for k in range(10):
        ang   = k*math.pi/5 - math.pi/2 + ticks*.022
        r_cur = r_out if k%2==0 else r_in
        star.append((cx+int(math.cos(ang)*r_cur), cy+int(math.sin(ang)*r_cur)))
    if len(star) >= 3:
        pygame.draw.polygon(screen, col,   star)
        pygame.draw.polygon(screen, WHITE, star, 1)

# ── HUD ───────────────────────────────────────────────────
def draw_hud():
    lv        = levels[current_level]
    tip_lines = wrap_text("TIP: "+lv["tip"], font_tiny, 418)
    panel_h   = 88+len(tip_lines)*14
    p = pygame.Rect(12,10,445,panel_h)
    draw_neon_panel(screen, p, CYAN, bg_alpha=195, border_width=2, radius=8)
    screen.blit(font_tiny.render(f"-- NIVEL {current_level}/{MAX_LEVELS} --",True,CYAN_DIM),(22,15))
    draw_text_glow(screen, lv["title"], font_big, CYAN, 22, 33)
    screen.blit(font_medium.render(lv["equation"],True,GREEN_NEO),(22,68))
    ty = 88
    for tl in tip_lines:
        screen.blit(font_tiny.render(tl,True,YELLOW_NEO),(22,ty)); ty+=14
    vp = pygame.Rect(WIDTH-200,10,185,48)
    draw_neon_panel(screen, vp, RED_NEO, bg_alpha=195, border_width=2, radius=8)
    draw_text_glow(screen, f"VIDAS: {player.lives}", font_medium, RED_NEO, WIDTH-190, 20)
    gx   = levels[current_level]["goal"].centerx
    prog = min(1., max(0., player.x/max(1,gx)))
    bp   = pygame.Rect(475,10,502,30)
    draw_neon_panel(screen, bp, GREY_MED, bg_alpha=160, border_width=1, radius=6)
    bar  = pygame.Rect(479,14,max(0,int(492*prog)),22)
    if bar.width > 0: draw_glow_rect(screen, GREEN_NEO, bar, radius=4, glow_r=3, alpha=50)
    screen.blit(font_tiny.render("PROGRESO",True,GREY_MED),(482,17))
    st = get_level_state()
    if st["lasers"]:
        ac = sum(1 for l in st["lasers"] if l.is_active())
        lc = RED_NEO if ac > 0 else GREEN_NEO
        screen.blit(font_tiny.render(f"LASER: {ac} ACTIVO{'S' if ac!=1 else ''}",True,lc),
                    (WIDTH-200,45))

# ── Dibujar nivel ─────────────────────────────────────────
def draw_level():
    lv = levels[current_level]; st = get_level_state()
    for plat  in lv["platforms"]: draw_platform(plat, lv["plat_color"])
    for plat  in st["moving"]:    draw_platform(plat, PURPLE_NEO, moving=True)
    for spike in lv["spikes"]:    draw_spike(spike)
    for laser in st["lasers"]:    laser.draw()
    for enemy in st["enemies"]:   enemy.draw()
    draw_goal(lv["goal"])
    gx, gy = lv["goal"].centerx, lv["goal"].centery
    if not (0 <= gx <= WIDTH and 0 <= gy <= HEIGHT):
        arx   = max(65, min(WIDTH-65, gx)); ary = max(65, min(HEIGHT-65, gy))
        pulse = .65+.35*math.sin(ticks*.06)
        col   = tuple(int(c*pulse) for c in YELLOW_NEO)
        pygame.draw.circle(screen, col, (arx,ary), 10, 3)
        screen.blit(font_small.render("META ->",True,col),(arx+14,ary-8))

# ── Cambio de estado ──────────────────────────────────────
def set_state(new_state):
    global STATE
    STATE = new_state
    ui["anim"] = 0; ui["graph_anim"] = 0.; ui["graph_done"] = False
    if new_state == "question":
        ui["q"]        = shuffle_question(levels[current_level]["question"])
        ui["selected"] = 0; ui["answered"] = False; ui["correct"] = False
    if new_state == "completion": trigger_shake(20,8);  trigger_glitch(6)
    if new_state == "gameover":   trigger_shake(28,10); trigger_glitch(8)
    if new_state == "victory":    trigger_shake(25,7)

# ── Pantallas ─────────────────────────────────────────────
def draw_intro():
    lv = levels[current_level]; a = ui["anim"]
    panel = pygame.Rect(145,65,WIDTH-290,628)
    draw_neon_panel(screen, panel, CYAN, bg_alpha=238, border_width=3, radius=14)
    screen.blit(font_tiny.render(f"-- NIVEL {current_level}/{MAX_LEVELS} --",True,CYAN_DIM),
                (WIDTH//2-font_tiny.size(f"-- NIVEL {current_level}/{MAX_LEVELS} --")[0]//2,84))
    draw_text_glow(screen, lv["title"], font_title, CYAN, WIDTH//2, 112, center=True)
    eq = font_big.render(lv["equation"],True,GREEN_NEO)
    screen.blit(eq,(WIDTH//2-eq.get_width()//2,168))
    pygame.draw.line(screen,CYAN_DIM,(195,215),(WIDTH-195,215),1)
    y = 230
    for ln in wrap_text(lv["explanation"], font_small, 870):
        s = font_small.render(ln,True,WHITE); screen.blit(s,(WIDTH//2-s.get_width()//2,y)); y+=28
    pygame.draw.line(screen,CYAN_DIM,(195,y+6),(WIDTH-195,y+6),1); y+=22
    ob = font_medium.render("OBJETIVO:",True,GREEN_NEO)
    screen.blit(ob,(WIDTH//2-ob.get_width()//2,y)); y+=34
    for ln in wrap_text(lv["objective"], font_small, 820):
        s = font_small.render(ln,True,WHITE); screen.blit(s,(WIDTH//2-s.get_width()//2,y)); y+=26
    y += 10
    tc      = YELLOW_NEO if (a//18)%2==0 else YELLOW_DIM
    tip_w   = WIDTH-290-60
    tip_lines = wrap_text("TIP: "+lv["tip"], font_small, tip_w)
    for tl in tip_lines:
        if y+22 < 585:
            ts = font_small.render(tl,True,tc)
            screen.blit(ts,(WIDTH//2-ts.get_width()//2,y)); y+=22
    cp = pygame.Rect(205,595,WIDTH-410,60)
    draw_neon_panel(screen, cp, GREEN_NEO, bg_alpha=195, border_width=2, radius=8)
    cs = font_medium.render("[ ENTER ] COMENZAR   [< >] MOVER   [SPACE] SALTAR",True,GREEN_NEO)
    screen.blit(cs,(WIDTH//2-cs.get_width()//2,614))

def draw_completion():
    lv = levels[current_level]; a = ui["anim"]
    ui["graph_anim"] = min(1., ui["graph_anim"]+.005)
    if ui["graph_anim"] >= 1.: ui["graph_done"] = True
    panel = pygame.Rect(52,38,WIDTH-104,HEIGHT-72)
    draw_neon_panel(screen, panel, GREEN_NEO, bg_alpha=240, border_width=3, radius=14)
    tc = GREEN_NEO if (a//12)%2==0 else (0,185,88)
    draw_text_glow(screen,"NIVEL COMPLETADO",font_title,tc,WIDTH//2,58,center=True)
    eq = font_medium.render(lv["equation"],True,CYAN)
    screen.blit(eq,(WIDTH//2-eq.get_width()//2,108))
    pygame.draw.line(screen,GREEN_DIM,(92,144),(WIDTH-92,144),1)
    exp_p = pygame.Rect(72,158,640,330)
    draw_neon_panel(screen, exp_p, CYAN, bg_alpha=215, border_width=2, radius=8)
    ey = 174
    wh = font_medium.render("POR QUE ES IMPORTANTE",True,GREEN_NEO)
    screen.blit(wh,(90,ey)); ey+=40
    for ln in wrap_text(lv["explanation"],font_small,575):
        s = font_small.render(ln,True,WHITE); screen.blit(s,(90,ey)); ey+=27
    ey+=8
    ap = font_medium.render("APLICACIONES:",True,CYAN); screen.blit(ap,(90,ey)); ey+=32
    for app_ in APPS[current_level]:
        s = font_small.render("- "+app_,True,WHITE); screen.blit(s,(100,ey)); ey+=26
    draw_math_graph(screen, pygame.Rect(736,155,WIDTH-796,335), lv["graph_type"], ui["graph_anim"])
    pygame.draw.line(screen,GREEN_DIM,(92,505),(WIDTH-92,505),1)
    if current_level < MAX_LEVELS:
        nx = font_small.render(f"Siguiente: {levels[current_level+1]['title']}",True,YELLOW_NEO)
        screen.blit(nx,(WIDTH//2-nx.get_width()//2,515))
    cc = (GREEN_NEO if (a//15)%2==0 else GREEN_DIM) if ui["graph_done"] else GREY_MED
    cs = font_medium.render("[ ENTER ] CONTINUAR" if ui["graph_done"] else "Generando grafica...",True,cc)
    screen.blit(cs,(WIDTH//2-cs.get_width()//2,HEIGHT-72))

def draw_question():
    lv = levels[current_level]; q = ui["q"]; a = ui["anim"]
    panel = pygame.Rect(92,52,WIDTH-184,HEIGHT-88)
    draw_neon_panel(screen,panel,CYAN,bg_alpha=240,border_width=3,radius=12)
    hdr = font_medium.render("-- PREGUNTA DE COMPRENSION --",True,CYAN_DIM)
    screen.blit(hdr,(WIDTH//2-hdr.get_width()//2,68))
    eq = font_medium.render(lv["equation"],True,GREEN_NEO)
    screen.blit(eq,(WIDTH//2-eq.get_width()//2,96))
    pygame.draw.line(screen,CYAN_DIM,(142,132),(WIDTH-142,132),1); y=150
    for ln in wrap_text(q["text"],font_big,1050):
        ts = font_big.render(ln,True,WHITE); screen.blit(ts,(WIDTH//2-ts.get_width()//2,y)); y+=44
    pygame.draw.line(screen,CYAN_DIM,(142,y+4),(WIDTH-142,y+4),1); y+=24
    for i, opt in enumerate(q["options"]):
        opt_r = pygame.Rect(188,y,WIDTH-376,56)
        if not ui["answered"]:
            bc  = CYAN if i==ui["selected"] else GREY_MED
            bga = 220  if i==ui["selected"] else 145
        else:
            if   i==q["correct"]:                         bc,bga = GREEN_NEO,220
            elif i==ui["selected"] and not ui["correct"]: bc,bga = RED_NEO,  220
            else:                                          bc,bga = GREY_MED, 130
        draw_neon_panel(screen,opt_r,bc,bg_alpha=bga,border_width=2,radius=8)
        screen.blit(font_medium.render(f"[{['A','B','C'][i]}]",True,bc),(200,y+15))
        screen.blit(font_medium.render(opt,True,WHITE),(262,y+15)); y+=70
    if not ui["answered"]:
        ic  = GREEN_NEO if (a//14)%2==0 else GREEN_DIM
        ins = font_small.render("Arriba/Abajo seleccionar  |  ENTER confirmar",True,ic)
        screen.blit(ins,(WIDTH//2-ins.get_width()//2,y+16))
    else:
        rc = GREEN_NEO if ui["correct"] else RED_NEO
        screen.blit(font_big.render("CORRECTO" if ui["correct"] else "INCORRECTO",True,rc),
                    (WIDTH//2-font_big.size("CORRECTO")[0]//2,y+10))
        ey2 = y+55
        for ln in wrap_text(q["explanation"],font_small,920):
            es = font_small.render(ln,True,YELLOW_NEO)
            screen.blit(es,(WIDTH//2-es.get_width()//2,ey2)); ey2+=26
        cc = CYAN if (a//15)%2==0 else CYAN_DIM
        screen.blit(font_small.render("[ ENTER ] CONTINUAR",True,cc),
                    (WIDTH//2-font_small.size("[ ENTER ] CONTINUAR")[0]//2,HEIGHT-66))

def draw_gameover():
    a = ui["anim"]
    screen.fill((6,2,2))
    panel = pygame.Rect(245,218,918,270)
    draw_neon_panel(screen,panel,RED_NEO,bg_alpha=240,border_width=3,radius=12)
    draw_text_glow(screen,"GAME OVER",font_title,
                   RED_NEO if (a//10)%2==0 else RED_DIM, WIDTH//2,246,center=True)
    sub = font_medium.render("Perdiste todas las vidas.",True,WHITE)
    screen.blit(sub,(WIDTH//2-sub.get_width()//2,332))
    rc = GREEN_NEO if (a//15)%2==0 else GREEN_DIM
    screen.blit(font_medium.render("[ R ] REINICIAR   |   [ ESC ] SALIR",True,rc),
                (WIDTH//2-font_medium.size("[ R ] REINICIAR   |   [ ESC ] SALIR")[0]//2,405))

def draw_victory():
    a = ui["anim"]; ui["graph_anim"] = min(1., ui["graph_anim"]+.004)
    screen.fill((2,12,5))
    if a%4==0:
        spawn_particles(random.randint(80,WIDTH-80),random.randint(80,HEIGHT-80),
                        random.choice([GREEN_NEO,CYAN,YELLOW_NEO,PURPLE_NEO]),count=3,speed=4)
    panel = pygame.Rect(68,40,WIDTH-136,HEIGHT-80)
    draw_neon_panel(screen,panel,GREEN_NEO,bg_alpha=230,border_width=3,radius=14)
    vc = GREEN_NEO if (a//10)%2==0 else (0,188,88)
    draw_text_glow(screen,"TODOS LOS NIVELES COMPLETADOS",font_title,vc,WIDTH//2,62,center=True)
    sub = font_medium.render("Has integrado Caida Libre, Cauchy-Euler, Laplace e Integracion Final.",True,WHITE)
    screen.blit(sub,(WIDTH//2-sub.get_width()//2,114))
    pygame.draw.line(screen,GREEN_DIM,(108,153),(WIDTH-108,153),1)
    concepts=[("1. CAIDA LIBRE","y''=-g","Gravedad constante."),
              ("2. CAUCHY-EULER","x^2y''+xy'-y=0","Coef. variables."),
              ("3. LAPLACE","L{f(t)}","Dominio algebraico."),
              ("4. INTEGRACION","y''+3y'+2y=0","Sobreamortiguado.")]
    cw = (WIDTH-200)//4
    for i,(nm,eq,desc) in enumerate(concepts):
        cx_ = 100+i*cw+cw//2; cp = pygame.Rect(100+i*cw,170,cw-14,170)
        cols_ = [GREEN_NEO,PURPLE_NEO,CYAN,RED_NEO]
        draw_neon_panel(screen,cp,cols_[i],bg_alpha=210,border_width=2,radius=8)
        screen.blit(font_small.render(nm,True,cols_[i]),(cx_-font_small.size(nm)[0]//2,180))
        screen.blit(font_tiny.render(eq,True,WHITE),(cx_-font_tiny.size(eq)[0]//2,208))
        screen.blit(font_tiny.render(desc,True,(165,192,192)),(cx_-font_tiny.size(desc)[0]//2,228))
    draw_math_graph(screen,pygame.Rect(185,360,WIDTH-370,200),"final",ui["graph_anim"])
    pygame.draw.line(screen,GREEN_DIM,(108,575),(WIDTH-108,575),1)
    ec = WHITE if (a//20)%2==0 else GREY_MED
    screen.blit(font_small.render("[ ESC ] SALIR",True,ec),
                (WIDTH//2-font_small.size("[ ESC ] SALIR")[0]//2,595))

# ── Avance tras pregunta ──────────────────────────────────
def advance_after_question():
    global current_level
    reset_level_state(current_level)
    current_level += 1
    if current_level > MAX_LEVELS:
        set_state("victory")
    else:
        reset_level_state(); player.reset(); set_state("intro")

# ── Eventos ───────────────────────────────────────────────
def handle_event(event):
    global STATE, current_level
    if event.type == pygame.QUIT: pygame.quit(); sys.exit()
    if event.type != pygame.KEYDOWN: return
    k = event.key
    if   STATE == "intro":
        if k == pygame.K_RETURN: set_state("playing")
    elif STATE == "completion":
        if k == pygame.K_RETURN and ui["graph_done"]: set_state("question")
    elif STATE == "question":
        q = ui["q"]
        if not ui["answered"]:
            if   k == pygame.K_UP:     ui["selected"] = (ui["selected"]-1)%len(q["options"])
            elif k == pygame.K_DOWN:   ui["selected"] = (ui["selected"]+1)%len(q["options"])
            elif k == pygame.K_RETURN:
                ui["answered"] = True
                ui["correct"]  = (ui["selected"] == q["correct"])
                if ui["correct"]:
                    spawn_particles(WIDTH//2,HEIGHT//2,GREEN_NEO,count=25,speed=7)
                else:
                    trigger_shake(12,5); trigger_glitch(5)
        else:
            if k == pygame.K_RETURN:
                if ui["correct"]: advance_after_question()
                else: reset_level_state(); player.reset(); set_state("playing")
    elif STATE == "gameover":
        if   k == pygame.K_r:
            current_level = 1; _level_state.clear()
            player.lives = 5; player.reset(); set_state("intro")
        elif k == pygame.K_ESCAPE: pygame.quit(); sys.exit()
    elif STATE in ("victory","playing"):
        if k == pygame.K_ESCAPE: pygame.quit(); sys.exit()

# ══════════════════════════════════════════════════════════
# PRE-CARGA
# ══════════════════════════════════════════════════════════
print("Precargando assets... (puede tomar 2-3 segundos)")
build_lab_skies()
print("Listo. Iniciando juego...")

# ── Loop principal ────────────────────────────────────────
set_state("intro")
running = True

while running:
    clock.tick(FPS)
    ticks      += 1
    ui["anim"] += 1

    for event in pygame.event.get():
        handle_event(event)

    if STATE == "playing":
        update_platforms(); update_enemies()
        move_player(); player.update_trail(); do_collisions()

        if player.invincible > 0:
            player.invincible -= 1
        else:
            r  = player.rect(); st = get_level_state(); hit = False
            for s in levels[current_level]["spikes"]:
                if r.colliderect(s): hit = True; break
            if not hit:
                for laser in st["lasers"]:
                    if laser.is_active() and r.colliderect(laser.rect): hit = True; break
            if not hit:
                for e in st["enemies"]:
                    if r.colliderect(e.rect): hit = True; break
            if not hit and player.y > HEIGHT+80: hit = True
            if hit:
                player.lives -= 1
                spawn_particles(player.x,player.y,RED_NEO,count=18,speed=6)
                trigger_shake(14,6); trigger_glitch(4); player.reset()
                if player.lives <= 0: set_state("gameover")

        if player.rect().colliderect(levels[current_level]["goal"]):
            set_state("completion")

    # ── Render ────────────────────────────────────────────
    draw_background()

    if   STATE == "playing":
        draw_level(); update_draw_particles(); player.draw(); draw_hud()
    elif STATE == "intro":
        draw_intro()
    elif STATE == "completion":
        draw_level(); update_draw_particles(); draw_completion(); apply_glitch()
    elif STATE == "question":
        draw_question(); update_draw_particles(); apply_glitch()
    elif STATE == "gameover":
        draw_gameover(); update_draw_particles(); apply_glitch()
    elif STATE == "victory":
        draw_victory(); update_draw_particles(); apply_glitch()

    update_shake()
    if shake_offset != (0,0):
        fc = screen.copy(); screen.fill(BLACK); screen.blit(fc, shake_offset)

    pygame.display.update()

pygame.quit()
