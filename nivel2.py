# =========================================================
# nivel2.py – Nivel 2: CAUCHY - EULER
# Fondo: complejo industrial con tuberías y tanques
# =========================================================
import pygame, math, random
from styles import (
    WIDTH, HEIGHT,
    ORANGE_NEO, RED_NEO, YELLOW_NEO, WHITE,
    PURPLE_NEO,
)

_rng2 = random.Random(77)

L2_PIPES = [
    {'bx':  i*155,
     'pw':  14+_rng2.randint(0,10),
     'col': _rng2.choice([ORANGE_NEO, RED_NEO, YELLOW_NEO])}
    for i in range(13)
]

L2_TANKS = [
    {'bx':  i*340+_rng2.randint(0,60),
     'bw':  80+_rng2.randint(0,40),
     'bh':  155+_rng2.randint(0,100),
     'col': _rng2.choice([ORANGE_NEO, RED_NEO, YELLOW_NEO])}
    for i in range(6)
]

# ── Gradiente de cielo cacheado (compartido, pero guardado localmente) ─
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

# ── Dibujo del fondo industrial ───────────────────────────
def draw_bg(screen_ref, ticks_ref):
    _draw_sky_cached(screen_ref, 2,
        [(0,(24,8,4)),(.35,(42,14,6)),(.75,(55,20,9)),(1,(30,10,5))])

    # Tuberías verticales
    off1 = int(ticks_ref*.03) % (13*155)
    for p in L2_PIPES:
        bx = (p['bx']-off1) % (13*155+60) - 60
        pygame.draw.rect(screen_ref, (18,8,5), (bx, 0, p['pw'], HEIGHT))
        for ri in range(0, HEIGHT, 120):
            pygame.draw.rect(screen_ref, (32,14,8),
                             (bx-4, ri+25, p['pw']+8, 14), border_radius=2)

    # Tanques
    off2 = int(ticks_ref*.15) % (6*340+80)
    for t in L2_TANKS:
        bx = (t['bx']-off2) % (6*340+120) - 120
        bh = t['bh']; bw = t['bw']
        pygame.draw.rect(screen_ref, (20,9,5),  (bx, HEIGHT-bh, bw, bh))
        pygame.draw.rect(screen_ref, (35,16,9), (bx, HEIGHT-bh, bw, 5))
        cx_ = bx+bw//2; cy_ = HEIGHT-bh-12
        pygame.draw.circle(screen_ref, (45,22,12), (cx_,cy_), 10)
        pygame.draw.circle(screen_ref, t['col'],   (cx_,cy_), 10, 2)
        ang = math.sin(ticks_ref*.025+bx*.018)*.9
        pygame.draw.line(screen_ref, WHITE, (cx_,cy_),
            (cx_+int(math.cos(ang-.5)*7), cy_+int(math.sin(ang-.5)*7)), 2)

    # Estructura de soporte diagonal
    for i in range(0, WIDTH, 80):
        pygame.draw.line(screen_ref, (28,12,7), (i,0),    (i+40,80), 1)
        pygame.draw.line(screen_ref, (28,12,7), (i+80,0), (i+40,80), 1)
    # Vapor eliminado: era 35 blits SRCALPHA por frame

# ── Definición del nivel ───────────────────────────────────
def get_level_data():
    return {
        "title":     "CAUCHY - EULER",
        "equation":  "x^2 y'' + x y' - y = 0",
        "objective": "Usa las plataformas moviles para cruzar el abismo central y llegar a la meta.",
        "explanation":"Cauchy-Euler tiene coeficientes que varian con x. Las plataformas moviles simulan esa dinamica: posicion cambia en el tiempo.",
        "tip":       "Observa el ritmo de cada plataforma antes de saltar. Son independientes.",
        "gravity":   .36,
        "plat_color": PURPLE_NEO,
        "platforms": [
            pygame.Rect(0,730,1400,70),
            pygame.Rect(62,628,158,18),  pygame.Rect(62,498,135,18),
            pygame.Rect(1012,488,155,18),pygame.Rect(1225,575,162,18),
        ],
        "spikes": [
            pygame.Rect(392,712,145,18),
            pygame.Rect(822,712,145,18),
        ],
        "goal":    pygame.Rect(1302,505,52,70),
        "question": {
            "text":    "Como se transforma la ec. de Cauchy-Euler para resolverla?",
            "options": ["Separando variables", "Sustituyendo x = e^t",
                        "Transformada de Fourier"],
            "correct": 1,
            "explanation": "x=e^t convierte los coeficientes variables en constantes, haciendo la ED manejable.",
        },
        "graph_type": "damped",
        "apps": ["Vibraciones en discos.", "Elasticidad en ejes.", "Analisis estructural."],
    }

# Plataformas móviles base (x, y, w, h)
MOVING_BASE = [
    (465, 488, 160, 18),
    (775, 548, 160, 18),
]
