# =========================================================
# nivel4.py – Nivel 4: INTEGRACION FINAL
# Fondo: laboratorio apocalíptico con equipos de control
# =========================================================
import pygame, math, random
from styles import (
    WIDTH, HEIGHT,
    RED_NEO, ORANGE_NEO, WHITE,
)

_rng4 = random.Random(123)

L4_EQUIP = [
    {'bx':  i*240+_rng4.randint(0,40),
     'tp':  _rng4.choice(['tank','console','rack']),
     'bh':  175+_rng4.randint(0,155),
     'bw':  75+_rng4.randint(0,55)}
    for i in range(8)
]

# ── Pre-renderizado de cielos (8 variantes de parpadeo) ───
_sky_lab_variants = {}

def build_lab_skies():
    """Debe llamarse UNA sola vez antes del loop principal."""
    for step in range(8):
        flicker = 0.82 + 0.18 * (step / 7.0)
        tr = int(35*flicker); br = int(60*flicker)
        surf  = pygame.Surface((WIDTH, HEIGHT))
        stops = [(0,(tr,3,3)),(.5,(br,7,7)),(1,(max(0,tr//2),3,3))]
        for y in range(HEIGHT):
            t = y / HEIGHT
            for i in range(len(stops)-1):
                f0, c0 = stops[i]; f1, c1 = stops[i+1]
                if f0 <= t <= f1:
                    s2  = (t-f0)/(f1-f0+.0001)
                    col = tuple(int(c0[j]*(1-s2)+c1[j]*s2) for j in range(3))
                    pygame.draw.line(surf, col, (0,y),(WIDTH,y))
                    break
        _sky_lab_variants[step] = surf

def _draw_sky_lab(screen_ref, flicker):
    """Elige la variante pre-renderizada más cercana al flicker actual."""
    step = max(0, min(7, int((flicker-0.64)/0.36*7.99)))
    screen_ref.blit(_sky_lab_variants[step], (0,0))

# ── Dibujo del fondo de laboratorio ───────────────────────
def draw_bg(screen_ref, ticks_ref):
    flicker = .82 + .18*math.sin(ticks_ref*.11)*math.cos(ticks_ref*.06)
    _draw_sky_lab(screen_ref, flicker)

    off = int(ticks_ref*.035) % (8*240+80)
    for eq in L4_EQUIP:
        bx = (eq['bx']-off) % (8*240+120) - 120
        bh = eq['bh']; bw = eq['bw']; tp = eq['tp']

        if tp == 'tank':
            pygame.draw.rect(screen_ref, (20,4,4),  (bx, HEIGHT-bh, bw, bh))
            pygame.draw.rect(screen_ref, (42,9,9),  (bx, HEIGHT-bh, bw, 5))
            fl_a = int(14+9*math.sin(ticks_ref*.04+bx*.009))
            pygame.draw.rect(screen_ref,
                (min(255,20+fl_a*2),4,4),
                (bx+4, HEIGHT-bh+10, bw-8, bh-20))

        elif tp == 'console':
            for j in range(3):
                mx   = bx+j*38
                pygame.draw.rect(screen_ref, (16,4,4), (mx, HEIGHT-145, 32, 115))
                sc_a = int(20+12*math.sin(ticks_ref*.07+j*1.4))
                pygame.draw.rect(screen_ref,
                    (min(255,sc_a*4), sc_a, 0),
                    (mx+2, HEIGHT-142, 28, 46))

        else:  # rack
            pygame.draw.rect(screen_ref, (16,4,4),  (bx, HEIGHT-bh, 62, bh))
            for ri in range(0, min(bh-8, 175), 20):
                rc = (220,25,25) if (bx+ri)%5 != 0 else (220,100,0)
                pygame.draw.rect(screen_ref, rc,
                                 (bx+6, HEIGHT-bh+ri+4, 7, 7))

    # Relámpagos ocasionales
    if ticks_ref % 18 < 2:
        sx  = random.randint(80, WIDTH-80)
        sy  = random.randint(40, HEIGHT//2)
        pts = [(sx, sy)]
        for _ in range(5):
            pts.append((pts[-1][0]+random.randint(-25,25),
                        pts[-1][1]+random.randint(7,24)))
        pygame.draw.lines(screen_ref, (200,60,60), False, pts, 1)

# ── Definición del nivel ───────────────────────────────────
def get_level_data():
    return {
        "title":      "INTEGRACION FINAL",
        "equation":   "y'' + 3y' + 2y = 0",
        "objective":  "Asciende usando plataformas moviles, evadiendo lasers y enemigos combinados.",
        "explanation":"y = C1*e^(-t) + C2*e^(-2t). Sistema sobreamortiguado: dos raices reales r=-1 y r=-2. No oscila.",
        "tip":        "Observa el laser ANTES de saltar a la plataforma movil. Sube de izquierda a derecha.",
        "gravity":    .44,
        "plat_color": RED_NEO,
        "platforms":  [
            pygame.Rect(0,730,1400,70),
            pygame.Rect(82,632,158,18),  pygame.Rect(352,562,142,18),
            pygame.Rect(608,488,142,18), pygame.Rect(878,412,142,18),
            pygame.Rect(1118,332,158,18),pygame.Rect(928,248,142,18),
            pygame.Rect(1172,168,162,18),
        ],
        "spikes": [
            pygame.Rect(228,712,112,18),
            pygame.Rect(462,712,112,18),
            pygame.Rect(762,712,105,18),
            pygame.Rect(1052,712,92,18),
        ],
        "goal":    pygame.Rect(1292,90,52,78),
        "question": {
            "text":    "y'' + 3y' + 2y = 0 : que tipo de sistema es?",
            "options": [
                "Subamortiguado: oscila y decrece",
                "Sobreamortiguado: raices reales r=-1 y r=-2",
                "Criticamente amortiguado: raiz doble",
            ],
            "correct": 1,
            "explanation": "Discriminante > 0: r=-1 y r=-2. Reales y distintas = sobreamortiguado. No oscila.",
        },
        "graph_type": "final",
        "apps": ["Sistemas mecanicos.", "Ingenieria de control.", "EDOs termodinamica."],
    }

# Plataformas móviles base (x, y, w, h)
MOVING_BASE = [
    (228, 582, 130, 18),
    (742, 448, 130, 18),
    (1055, 278, 130, 18),
]
