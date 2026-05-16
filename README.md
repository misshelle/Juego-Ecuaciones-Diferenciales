# Differential Odyssey v9 — Estructura de Archivos

## Cómo ejecutar
```
pip install pygame
python main.py
```

## Archivos

| Archivo      | Descripción |
|-------------|-------------|
| `main.py`   | Loop principal, jugador, enemigos, láseres, HUD, pantallas (intro, question, gameover, victory) |
| `styles.py` | Paleta de colores, fuentes, funciones de dibujo UI (`draw_neon_panel`, `draw_glow_rect`, `draw_text_glow`, `wrap_text`, `draw_math_graph`) |
| `nivel1.py` | **Caída Libre** — fondo ciudad neón con lluvia y paralaje de edificios |
| `nivel2.py` | **Cauchy-Euler** — fondo industrial con tuberías y tanques |
| `nivel3.py` | **Transformada de Laplace** — fondo cibernético con cuadrícula, elipses y símbolos flotantes |
| `nivel4.py` | **Integración Final** — fondo laboratorio apocalíptico con equipos y relámpagos |

## Arquitectura

```
main.py
 ├── styles.py         ← colores, fuentes, draw helpers
 ├── nivel1.py         ← bg city  + get_level_data() + MOVING_BASE
 ├── nivel2.py         ← bg industrial + ...
 ├── nivel3.py         ← bg cyber + ...
 └── nivel4.py         ← bg lab   + build_lab_skies() + ...
```

Cada módulo de nivel exporta:
- `draw_bg(screen, ticks)` — dibuja el fondo animado
- `get_level_data()` — retorna el dict con plataformas, spikes, meta, pregunta, etc.
- `MOVING_BASE` — lista de tuplas `(x, y, w, h)` para plataformas móviles

## Controles
- `← →` / `A D` — moverse
- `SPACE` / `↑` / `W` — saltar
- `↑ ↓` — seleccionar respuesta
- `ENTER` — confirmar / avanzar
- `ESC` — salir
- `R` (en Game Over) — reiniciar
