# =========================================================
# nivel1.py – Nivel 1: CAIDA LIBRE
# Fondo: ciudad neón con lluvia y edificios en paralaje
# =========================================================
import pygame, math, random
import styles
from styles import (
    WIDTH, HEIGHT,
    CYAN, BLUE_NEO, PURPLE_NEO, PINK_NEO,
    RED_NEO, ORANGE_NEO, YELLOW_NEO,
    GREEN_NEO,
)

# ── Datos estáticos del nivel ──────────────────────────────
_rng = random.Random(42)

L1_FAR = [
    {'bx':  i*200,
     'bw':  80+_rng.randint(0,55),
     'bh':  220+_rng.randint(0,250),
     'wins':[(8+_rng.randint(0,48), 14+j*24)
             for j in range(10) if _rng.random() < .42]}
    for i in range(10)
]

L1_MID = [
    {'bx':  i*310+_rng.randint(0,60),
     'bw':  95+_rng.randint(0,35),
     'bh':  120+_rng.randint(0,90),
     'sc':  _rng.choice([CYAN, BLUE_NEO, PURPLE_NEO, PINK_NEO])}
    for i in range(7)
]

L1_NEAR = [
    {'bx':  i*180+_rng.randint(0,40),
     'bw':  22+_rng.randint(0,18),
     'bh':  55+_rng.randint(0,45),
     'sc':  _rng.choice([RED_NEO, ORANGE_NEO, YELLOW_NEO])}
    for i in range(11)
]

rain = [
    [_rng.randint(0, WIDTH), _rng.randint(0, HEIGHT), _rng.uniform(.3, 1.)]
    for _ in range(120)
]

# ── Cache de lluvia ───────────────────────────────────────
_rain_surf_cache = {}

def _get_rain_surf(alpha):
    a = int(alpha)
    if a not in _rain_surf_cache:
        s = pygame.Surface((1, 12))
        s.set_alpha(a)
        s.fill((50, 155, 215))
        _rain_surf_cache[a] = s
    return _rain_surf_cache[a]

# ── Gradiente de cielo cacheado ───────────────────────────
_sky_cache = {}

def _draw_sky_cached(screen_ref, level_id, stops):
    if level_id not in _sky_cache:
        surf = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            t = y / HEIGHT
            for i in range(len(stops)-1):
                f0, c0 = stops[i]; f1, c1 = stops[i+1]
                if f0 <= t <= f1:
                    s   = (t-f0)/(f1-f0+.0001)
                    col = tuple(int(c0[j]*(1-s)+c1[j]*s) for j in range(3))
                    pygame.draw.line(surf, col, (0,y),(WIDTH,y))
                    break
        _sky_cache[level_id] = surf
    screen_ref.blit(_sky_cache[level_id], (0,0))

# ── Dibujo del fondo de ciudad ────────────────────────────
def draw_bg(screen_ref, ticks_ref):
    _draw_sky_cached(screen_ref, 1, [(0,(3,5,26)),(.45,(8,16,55)),(1,(14,28,75))])

    # Edificios lejanos
    off1 = int(ticks_ref*.04) % (10*200)
    for b in L1_FAR:
        bx = (b['bx']-off1) % (10*200+200) - 200
        pygame.draw.rect(screen_ref, (5,10,34),
                         (bx, HEIGHT-b['bh'], b['bw'], b['bh']))
        for wx, wy_off in b['wins']:
            wy = HEIGHT-b['bh']+wy_off+5
            if 0 < wy < HEIGHT-12:
                wa = int(35+25*math.sin(ticks_ref*.007+bx*.018+wy*.009))
                pygame.draw.rect(screen_ref,
                    (0, min(255,wa*2), min(255,wa*3)),
                    (bx+wx, wy, 6, 8))

    # Edificios medios
    off2 = int(ticks_ref*.16) % (7*310+100)
    for b in L1_MID:
        bx = (b['bx']-off2) % (7*310+200) - 200
        pygame.draw.rect(screen_ref, (8,15,48),
                         (bx, HEIGHT-b['bh'], b['bw'], b['bh']))
        pulse = int(100+60*math.sin(ticks_ref*.04+bx*.025))
        sc = b['sc']
        pygame.draw.rect(screen_ref,
            tuple(int(c*pulse/160) for c in sc),
            (bx+2, HEIGHT-b['bh']-3, b['bw']-4, 4))

    # Señales cercanas
    off3 = int(ticks_ref*.55) % (11*180+100)
    for b in L1_NEAR:
        bx = (b['bx']-off3) % (11*180+200) - 200
        pygame.draw.rect(screen_ref, (6,8,22),
                         (bx, HEIGHT-b['bh'], b['bw'], b['bh']))

    # Lluvia
    for d in rain:
        d[0] -= 1.5; d[1] += 14
        if d[1] > HEIGHT:
            d[0] = _rng.randint(0, WIDTH)
            d[1] = _rng.randint(-30, 0)
        screen_ref.blit(_get_rain_surf(int(d[2]*80)), (int(d[0]), int(d[1])))

# ── Definición del nivel ───────────────────────────────────
def get_level_data():
    return {
        "title":      "CAIDA LIBRE",
        "equation":   "y'' = -g",
        "objective":  "Sube la escalera de plataformas hasta la meta en la esquina superior derecha.",
        "explanation":"En caida libre la aceleracion es constante. La altura maxima depende de la velocidad inicial: usa bien cada salto.",
        "tip":        "La escalera sube a la derecha. Hay un giro a la izquierda a mitad de camino.",
        "gravity":    .52,
        "plat_color": GREEN_NEO,
        "platforms":  [
            pygame.Rect(0,730,1400,70),
            pygame.Rect(55,640,165,18),    pygame.Rect(265,570,155,18),
            pygame.Rect(475,500,155,18),   pygame.Rect(685,430,155,18),
            pygame.Rect(505,352,155,18),   pygame.Rect(720,278,155,18),
            pygame.Rect(950,210,165,18),   pygame.Rect(1175,138,170,18),
        ],
        "spikes": [
            pygame.Rect(188,712,72,18),
            pygame.Rect(610,712,78,18),
            pygame.Rect(872,712,82,18),
        ],
        "goal":       pygame.Rect(1295,62,52,76),
        "question": {
            "text":    "Cual es la unidad SI de la aceleracion gravitacional?",
            "options": ["kg/m", "m/s^2", "N/kg^2"],
            "correct": 1,
            "explanation": "g aprox 9.8 m/s^2. Aceleracion = cambio de velocidad / tiempo.",
        },
        "graph_type": "freefall",
        "apps": ["Fisica de proyectiles.", "Diseno de rampas.", "Modelos de impacto."],
    }

# Plataformas móviles para este nivel (ninguna)
MOVING_BASE = []
