# Referencia — Tema de marca (Películas Útiles, MCMR12.1)

> Material de referencia para la skill `aspnet-enterprise-dev`. Define el tema visual
> corporativo que toda solución debe aplicar en `wwwroot/css/site.css`. Tomado del
> sistema ya implementado en MesWeb.

## Regla base

- **Nunca** colores hardcodeados en vistas o CSS de feature. Usar siempre las variables
  CSS de `:root`.
- Tema **claro corporativo**. Tipografía **Montserrat** (cargar desde Google Fonts o local).
- Bordes redondeados vía `--radius`; sombras vía `--shadow`.

## Variables `:root` (copiar a `site.css`)

```css
:root {
    /* Colores institucionales */
    --azul: #0053A2;          /* PANTONE 2728 C — principal */
    --azul-dark: #00407e;
    --azul-soft: #e7f0f9;
    --verde: #4B863B;         /* PANTONE 363 EC — secundario / positivo */
    --verde-dark: #3c6e2f;

    /* Paleta del símbolo (acentos secundarios) */
    --amarillo: #ffc400;      /* PANTONE 109 EC  */
    --naranja:  #f26a21;      /* PANTONE 1505 EC */
    --rojo:     #d9531e;      /* PANTONE 173 EC  */
    --purpura:  #8e258d;      /* PANTONE 255 EC  */
    --violeta:  #5b2d8e;      /* PANTONE 268 EC  */

    /* Superficies (tema claro) */
    --bg: #eef2f6;
    --bg-panel: #ffffff;
    --bg-panel-2: #f4f7fa;
    --line: #d7dee7;
    --line-soft: #e8edf2;

    /* Tinta */
    --ink: #16202e;
    --ink-dim: #5c6b7d;

    /* Estados */
    --accent: var(--azul);
    --ok: var(--verde);
    --ok-soft: #ecf4e8;
    --danger: #c8341e;
    --danger-soft: #fbeceb;

    --sans: "Montserrat", system-ui, -apple-system, "Segoe UI", sans-serif;
    --radius: 10px;
    --shadow: 0 2px 4px rgba(16, 32, 46, .04), 0 8px 24px rgba(16, 32, 46, .06);
}
```

## Convenciones de uso por estado

| Intención | Variable | Uso típico |
| --- | --- | --- |
| Acción principal / acentos | `--azul` / `--azul-dark` (hover) | botones primarios, títulos, bordes superiores |
| Éxito / estado positivo | `--verde` / `--ok-soft` | confirmaciones, badges "OK", validación correcta |
| Error / peligro | `--danger` / `--danger-soft` | alertas de error, validación fallida, borrar |
| Texto secundario | `--ink-dim` | labels, hints, metadatos |
| Fondo de página / panel | `--bg` / `--bg-panel` | layout general / tarjetas |

## Patrones de componente ya definidos en MesWeb

Reutilizar estas clases (no reinventarlas) para mantener consistencia:

- **`.topbar` / `.brand`** — barra superior con logo (`Logotipo.png`), nombre de sistema y borde inferior azul.
- **`.panel` / `.panel-title`** — tarjetas con sombra y título en mayúsculas; `.panel-status` añade borde izquierdo azul.
- **`.field` / `.field-label` / `.field-input`** — formularios verticales; estados `.is-ok` / `.is-err` para validación inline.
- **`.btn` + `.btn-primary` / `.btn-danger` / `.btn-ghost` / `.btn-block`** — botones en mayúsculas con `letter-spacing`.
- **`.alert` + `.alert-ok` / `.alert-err`** — mensajes con borde izquierdo de color.
- **`.footer`** — pie azul con eslogan *"Keep Working Together"* (`.footer-tag`).

> Si una solución usa Bootstrap 5 puro, sobrescribir las variables de Bootstrap
> (`--bs-primary`, etc.) con los colores institucionales para no romper la identidad.

## Activos

- **Imagotipo:** `wwwroot/Logotipo.png` (altura ~42px en topbar).
- **Eslogan:** "Keep Working Together".
