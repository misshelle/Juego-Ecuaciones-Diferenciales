# =========================================================
# nivel3.py – Nivel 3: TRANSFORMADA DE LAPLACE
# Fondo: espacio cibernético con elipses y símbolos flotantes
# =========================================================
import pygame, math, random
from styles import (
    WIDTH, HEIGHT,
    CYAN, PURPLE_NEO, BLUE_NEO, WHITE,
    GREY_MED, font_tiny,
)

_rng3 = random.Random(99)

L3_CIRC = [
    {'x':   float(_rng3.randint(0, WIDTH)),
     'y':   float(_rng3.randint(0, HEIGHT)),
     'rx':  _rng3.randint(18, 75),
     'ry':  _rng3.randint(5, 24),
     'a':   _rng3.uniform(.08, .35),
     'col': _rng3.choice([CYAN, PURPLE_NEO, BLUE_NEO])}
    for _ in range(16)
]

SYMS     = ["integral","d/dt","e^-s","L{}","s^2","y''","lambda","H(s)","omega"]
_rng_sym = random.Random(42)
sym_list = [
    {'x':   float(_rng_sym.randint(0, WIDTH)),
     'y':   float(_rng_sym.randint(0, HEIGHT)),
     'vy':  _rng_sym.uniform(-.5, -.1),
     'sym': _rng_sym.choice(SYMS),
     'a':   _rng_sym.uniform(.1, .5)}
    for _ in range(22)
]

_sym_renders = {}
def _get_sym(sym, brightness):
    # Garantizar que brightness es int en [0, 255]
    brightness = max(0, min(255, int(brightness)))
    key = (sym, brightness)
    if key not in _sym_renders:
        col = (0, brightness, max(0, brightness//2))
        _sym_renders[key] = font_tiny.render(sym, True, col)
    return _sym_renders[key]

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
                    col = tuple(max(0, min(255, int(c0[j]*(1-s)+c1[j]*s))) for j in range(3))
                    pygame.draw.line(surf, col, (0, y), (WIDTH, y))
                    break
        _sky_cache[level_id] = surf
    screen_ref.blit(_sky_cache[level_id], (0,0))

# ── Dibujo del fondo cibernético ──────────────────────────
def draw_bg(screen_ref, ticks_ref):
    _draw_sky_cached(screen_ref, 3, [(0,(2,3,36)),(.4,(4,8,65)),(1,(8,14,88))])

    # Cuadrícula de perspectiva
    vpx, vpy = WIDTH//2, HEIGHT//3
    tw = ticks_ref * .018
    for i in range(0, WIDTH, 70):
        al = max(0, min(255, int(12+6*math.sin(tw+i*.025))))
        col = (0, al, max(0, min(255, al//2+2)))
        pygame.draw.line(screen_ref, col, (i, HEIGHT), (vpx, vpy))
    for j in range(8):
        yg  = vpy+int((HEIGHT-vpy)*(j+1)/9)
        tr  = (yg-vpy)/(HEIGHT-vpy)
        wg  = int(WIDTH*tr)
        al  = max(0, min(255, int(12*tr+3*math.sin(tw*1.3+j))))
        if wg > 2:
            col = (0, al, max(0, min(255, al//2)))
            pygame.draw.line(screen_ref, col,
                             (vpx-wg//2, yg), (vpx+wg//2, yg))

    # Elipses orbitales
    for ci in L3_CIRC:
        ci['x'] += math.sin(ticks_ref*.012+ci['rx']*.04)*.4
        ci['y'] += math.cos(ticks_ref*.010+ci['ry']*.06)*.3
        if ci['x'] > WIDTH+80:  ci['x'] = -80.0
        if ci['x'] < -80:       ci['x'] = float(WIDTH+80)
        if ci['y'] > HEIGHT+50: ci['y'] = -50.0
        if ci['y'] < -50:       ci['y'] = float(HEIGHT+50)
        a_v = ci['a']*(0.5+0.5*math.sin(ticks_ref*.03+ci['x']*.01))
        if a_v > 0.04:
            col = tuple(int(max(0, min(255, c*a_v))) for c in ci['col'])
            try:
                pygame.draw.ellipse(screen_ref, col,
                    pygame.Rect(int(ci['x'])-ci['rx'], int(ci['y'])-ci['ry'],
                                ci['rx']*2, ci['ry']*2), 1)
            except Exception as e:
                # Silenciar errores de dibujo fuera de pantalla
                pass

    # Símbolos flotantes
    for s in sym_list:
        s['y'] += s['vy']
        if s['y'] < -20:
            s['y'] = float(HEIGHT+10)
            s['x'] = float(_rng3.randint(0, WIDTH))
        br = max(0, min(255, int(18+10*math.sin(ticks_ref*.03+s['x']*.02))))
        screen_ref.blit(_get_sym(s['sym'], br), (int(s['x']), int(s['y'])))

    # Matriz binaria (cada 3 frames)
    if ticks_ref % 3 == 0:
        for xi in range(0, WIDTH, 32):
            char = ['0','1','|'][(xi//32+ticks_ref//30) % 3]
            br   = max(0, min(255, int(10+6*math.sin(ticks_ref*.015+xi*.09))))
            surf = _get_sym(char, br)
            for yi in range(0, HEIGHT, 32):
                if (xi+yi) % 64 == 0:
                    screen_ref.blit(surf, (xi, yi))

# ── Definición del nivel ───────────────────────────────────
def get_level_data():
    return {
        "title":      "TRANSFORMADA DE LAPLACE",
        "equation":   "L{f(t)} = int e^(-st) f(t) dt",
        "objective":  "Sincroniza con los pulsos de laser y asciende hasta la meta central-alta.",
        "explanation":"La Transformada de Laplace convierte EDOs en algebra del dominio s. Los lasers son puertas con periodo exacto.",
        "tip":        "Espera EN la plataforma. Cada laser se apaga: esa es tu ventana segura.",
        "gravity":    .30,
        "plat_color": BLUE_NEO,
        "platforms":  [
            pygame.Rect(0,730,1400,70),
            pygame.Rect(62,648,162,18),  pygame.Rect(285,575,142,18),
            pygame.Rect(545,508,142,18), pygame.Rect(778,430,142,18),
            pygame.Rect(1018,358,142,18),pygame.Rect(825,282,148,18),
            pygame.Rect(622,212,158,18),
        ],
        "spikes": [
            pygame.Rect(198,712,112,18),
            pygame.Rect(652,712,112,18),
            pygame.Rect(1112,712,112,18),
        ],
        "goal":    pygame.Rect(650,138,52,74),
        "question": {
            "text":    "Que ventaja clave da la Transformada de Laplace?",
            "options": [
                "Aumenta la gravedad del sistema",
                "Convierte derivadas en multiplicaciones por s",
                "Elimina automaticamente las condiciones iniciales",
            ],
            "correct": 1,
            "explanation": "L{y'} = s*Y(s) - y(0). Derivar se convierte en multiplicar por s: algebra pura.",
        },
        "graph_type": "laplace",
        "apps": ["Control de sistemas.", "Procesamiento de senales.", "Circuitos RLC."],
    }

# Plataformas móviles base (x, y, w, h)
MOVING_BASE = [
    (358, 522, 140, 18),
    (858, 385, 140, 18),
]
