# =========================================================
# styles.py – Paleta, fuentes y funciones de dibujo UI
# Differential Odyssey
# =========================================================
import pygame, math, random

# ── Dimensiones ───────────────────────────────────────────
WIDTH, HEIGHT = 1400, 800

# screen y ticks se inyectan desde main.py después de pygame.display.set_mode()
screen = None
ticks  = 0

# ── Paleta ────────────────────────────────────────────────
BLACK      = (4,   6,  14)
WHITE      = (215,235,255)
CYAN       = (0,  220,255)
CYAN_DIM   = (0,   90,130)
GREEN_NEO  = (0,  255,110)
GREEN_DIM  = (0,  110, 55)
PURPLE_NEO = (175, 75,255)
PURPLE_DIM = (85,  30,150)
YELLOW_NEO = (255,215,  0)
YELLOW_DIM = (145,115,  0)
ORANGE_NEO = (255,115,  0)
RED_NEO    = (255, 35, 55)
RED_DIM    = (120, 12, 22)
BLUE_NEO   = (40, 135,255)
GREY_MED   = (42,  52, 68)
PINK_NEO   = (255, 55,175)

# ── Fuentes ───────────────────────────────────────────────
font_title  = pygame.font.SysFont("consolas", 42, bold=True)
font_big    = pygame.font.SysFont("consolas", 30, bold=True)
font_medium = pygame.font.SysFont("consolas", 20, bold=True)
font_small  = pygame.font.SysFont("consolas", 15)
font_tiny   = pygame.font.SysFont("consolas", 12)

# ══════════════════════════════════════════════════════════
# CACHE DE PANELES
# draw_neon_panel cacheado: CERO Surface(SRCALPHA) por frame
# ══════════════════════════════════════════════════════════
_panel_bg_cache = {}

def draw_neon_panel(surface, rect, border_color, bg_alpha=200, border_width=2, radius=10):
    key = (rect.width, rect.height, bg_alpha)
    if key not in _panel_bg_cache:
        pan = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pan.fill((7, 11, 20, bg_alpha))
        _panel_bg_cache[key] = pan
    surface.blit(_panel_bg_cache[key], rect.topleft)
    pygame.draw.rect(surface, border_color, rect, border_width, border_radius=radius)

def draw_glow_rect(surface, color, rect, radius=6, glow_r=8, alpha=60):
    """Sin SRCALPHA: rect exterior oscuro + rect principal."""
    outer = pygame.Rect(rect.x-3, rect.y-3, rect.width+6, rect.height+6)
    dim   = tuple(max(0, c//4) for c in color)
    pygame.draw.rect(surface, dim, outer, border_radius=radius+3)
    pygame.draw.rect(surface, color, rect, border_radius=radius)

def draw_text_glow(surface, text, font, color, x, y, center=False):
    dim = tuple(max(0, c//5) for c in color)
    for dx, dy in [(-1,-1),(1,-1),(-1,1),(1,1),(0,-2),(0,2),(-2,0),(2,0)]:
        s = font.render(text, True, dim)
        r = s.get_rect()
        if center: r.centerx = x
        else:      r.x = x
        r.y = y+dy; r.x += dx
        surface.blit(s, r)
    surf = font.render(text, True, color)
    r2 = surf.get_rect()
    if center: r2.centerx = x
    else:      r2.x = x
    r2.y = y
    surface.blit(surf, r2)

def wrap_text(text, font, max_width):
    words = text.split(" "); lines = []; cur = ""
    for w in words:
        test = cur + w + " "
        if font.size(test)[0] < max_width:
            cur = test
        else:
            if cur: lines.append(cur.strip())
            cur = w + " "
    if cur.strip(): lines.append(cur.strip())
    return lines

# ── Gráfica matemática (sin Surface SRCALPHA) ─────────────
def _sample_curve(gt, n):
    vals = []
    for i in range(n):
        t = i / max(1, n-1)
        if   gt == "freefall": v = 4*t*(1-t)
        elif gt == "damped":   ts = t*4.5*math.pi; v = math.exp(-ts/5.5)*math.cos(ts)
        elif gt == "laplace":  ts = t*3.8*math.pi; v = math.exp(-ts/6)*math.sin(ts)
        else:                  ts = t*4.2; v = (math.exp(-ts)-math.exp(-2.1*ts))*2.3
        vals.append(v)
    return vals

_curve_cache = {}
def _get_curve(gt):
    if gt not in _curve_cache:
        N    = 200
        vals = _sample_curve(gt, N)
        out  = vals[:]
        for _ in range(2):
            s = [out[0]]
            for i in range(1, len(out)-1):
                s.append((out[i-1]+out[i]*2+out[i+1])/4)
            s.append(out[-1])
            out = s
        _curve_cache[gt] = out
    return _curve_cache[gt]

def draw_math_graph(surface, rect, gt, t_anim):
    cols   = {"freefall": GREEN_NEO, "damped": CYAN,
              "laplace":  PURPLE_NEO, "final":  RED_NEO}
    labels = {"freefall": "y(t) = v0*t - (g/2)*t^2",
              "damped":   "y = e^(-at) * cos(wt)",
              "laplace":  "Y(s) = F(s) * H(s)",
              "final":    "y = C1*e^(-t) + C2*e^(-2t)"}
    bc = cols.get(gt, CYAN)

    draw_neon_panel(surface, rect, bc, bg_alpha=240, border_width=2, radius=10)

    pl, pr, pt_, pb = 52, 20, 32, 36
    ox  = rect.x+pl; ot = rect.y+pt_; ob = rect.y+rect.height-pb
    pw  = rect.width-pl-pr; ph = ob-ot; ay = ot+ph//2

    for gy in [ot+ph//4, ay, ot+3*ph//4]:
        for gx in range(ox, ox+pw, 20):
            pygame.draw.circle(surface, (28,34,46), (gx,gy), 1)

    pygame.draw.line(surface, GREY_MED, (ox,ot-8),      (ox,ob+4),      2)
    pygame.draw.line(surface, GREY_MED, (ox-4,ay),      (ox+pw+8,ay),   2)
    pygame.draw.polygon(surface, GREY_MED, [(ox,ot-11),(ox-4,ot-2),(ox+4,ot-2)])
    pygame.draw.polygon(surface, GREY_MED, [(ox+pw+11,ay),(ox+pw+2,ay-4),(ox+pw+2,ay+4)])
    surface.blit(font_tiny.render("t", True, GREY_MED), (ox+pw+13, ay-9))
    surface.blit(font_tiny.render("y", True, GREY_MED), (ox-14,    ot-17))

    vals = _get_curve(gt)
    N    = len(vals)
    mx_v = max(abs(v) for v in vals) or 1.
    hh   = int((ph/2)*.86)
    nd   = max(2, int(t_anim*N))
    pts  = []
    for i in range(min(nd, N)):
        px_ = ox+int(i*pw/N)
        py_ = int(ay - vals[i]/mx_v*hh)
        py_ = max(ot+2, min(ob-2, py_))
        pts.append((px_, py_))

    if len(pts) < 2:
        return

    sub = pts[::6] if len(pts) > 12 else pts
    if len(sub) >= 2:
        dim_col = tuple(max(0, c//5) for c in bc)
        pygame.draw.lines(surface, dim_col, False, sub, 4)

    pygame.draw.aalines(surface, bc, False, pts)

    lp        = pts[-1]
    outer_col = tuple(max(0, c//3) for c in bc)
    pygame.draw.circle(surface, outer_col, lp, 9)
    pygame.draw.circle(surface, bc,        lp, 5)
    pygame.draw.circle(surface, WHITE,     lp, 2)

    lb = font_tiny.render(labels.get(gt, ""), True, bc)
    surface.blit(lb, (ox+pw//2-lb.get_width()//2, ob+8))
