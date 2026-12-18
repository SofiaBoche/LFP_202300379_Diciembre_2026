import html
import json
import os
from typing import Dict, List, Tuple
from lexer import Token, ErrorReporte
from parser_eval import NodoArbol, ResultadoOperacion


MAPA_COLORES = {
    "amarillo": "#FFE66D",
    "rojo": "#C62828",
    "azul": "#1565C0",
    "verde": "#2E7D32",
    "blanco": "#FFFFFF",
    "negro": "#111827",
    "naranja": "#FB8C00",
    "morado": "#6A1B9A",
    "gris": "#CBD5E1",
    "celeste": "#4FC3F7",
    "rosado": "#F48FB1",
}


def _resolver_color(nombre: str, defecto: str) -> str:
    clave = nombre.strip().lower()
    if clave.startswith("#") and len(clave) in (4, 7):
        return clave
    return MAPA_COLORES.get(clave, defecto)


def _formatear_num(val: float) -> str:
    if val == int(val):
        return str(int(val))
    return f"{val:.4f}".rstrip("0").rstrip(".")


def _medir_ancho_hojas(nodo: NodoArbol) -> int:
    if not nodo.hijos:
        return 1
    return sum(_medir_ancho_hojas(h) for h in nodo.hijos)


def _profundidad(nodo: NodoArbol) -> int:
    if not nodo.hijos:
        return 1
    return 1 + max(_profundidad(h) for h in nodo.hijos)


def _asignar_posiciones(
    nodo: NodoArbol,
    x_inicio: float,
    nivel: int,
    ancho_celda: float,
    alto_nivel: float,
    nodos_pos: List[Tuple[NodoArbol, float, float]],
    aristas: List[Tuple[float, float, float, float]],
):
    ancho_sub = _medir_ancho_hojas(nodo) * ancho_celda
    cx = x_inicio + ancho_sub / 2.0
    cy = 70.0 + nivel * alto_nivel
    nodos_pos.append((nodo, cx, cy))

    cursor_x = x_inicio
    for hijo in nodo.hijos:
        h_ancho = _medir_ancho_hojas(hijo) * ancho_celda
        h_cx = cursor_x + h_ancho / 2.0
        h_cy = 70.0 + (nivel + 1) * alto_nivel
        aristas.append((cx, cy, h_cx, h_cy))
        _asignar_posiciones(
            hijo, cursor_x, nivel + 1, ancho_celda, alto_nivel, nodos_pos, aristas
        )
        cursor_x += h_ancho


def _render_arbol_svg(arbol: NodoArbol, estilos: Dict[str, str]) -> str:
    ancho_celda = 150.0
    alto_nivel = 120.0
    hojas = max(_medir_ancho_hojas(arbol), 1)
    prof = max(_profundidad(arbol), 1)

    svg_w = max(int(hojas * ancho_celda + 80), 360)
    svg_h = max(int(prof * alto_nivel + 40), 220)

    nodos_pos: List[Tuple[NodoArbol, float, float]] = []
    aristas: List[Tuple[float, float, float, float]] = []
    _asignar_posiciones(arbol, 40.0, 0, ancho_celda, alto_nivel, nodos_pos, aristas)

    color_fondo = _resolver_color(estilos.get("Color-Fondo-Nodo", "Amarillo"), "#FFE66D")
    color_fuente = _resolver_color(estilos.get("Color-Fuente-Nodo", "Rojo"), "#C62828")
    forma = estilos.get("Forma-Nodo", "Circulo").strip().lower()

    partes = [
        f'<svg width="{svg_w}" height="{svg_h}" viewBox="0 0 {svg_w} {svg_h}" '
        'xmlns="http://www.w3.org/2000/svg" style="background:#fff;border:1px solid #cbd5e1;border-radius:10px;">'
    ]

    for x1, y1, x2, y2 in aristas:
        partes.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            'stroke="#475569" stroke-width="2" />'
        )

    for nodo, cx, cy in nodos_pos:
        lineas = nodo.etiqueta.split("\n")
        if forma in ("circulo", "círculo", "ellipse", "elipse"):
            rx = 52 if not nodo.es_hoja else 34
            ry = 36 if not nodo.es_hoja else 26
            partes.append(
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx}" ry="{ry}" '
                f'fill="{color_fondo}" stroke="#334155" stroke-width="2" />'
            )
        elif forma in ("rectangulo", "rectángulo", "cuadrado"):
            rw = 116 if not nodo.es_hoja else 76
            rh = 54 if not nodo.es_hoja else 40
            partes.append(
                f'<rect x="{cx - rw/2:.1f}" y="{cy - rh/2:.1f}" width="{rw}" height="{rh}" rx="8" '
                f'fill="{color_fondo}" stroke="#334155" stroke-width="2" />'
            )
        else:

            rx = 52 if not nodo.es_hoja else 34
            ry = 36 if not nodo.es_hoja else 26
            partes.append(
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx}" ry="{ry}" '
                f'fill="{color_fondo}" stroke="#334155" stroke-width="2" />'
            )

        if len(lineas) == 1:
            txt = html.escape(lineas[0])
            partes.append(
                f'<text x="{cx:.1f}" y="{cy + 5:.1f}" text-anchor="middle" '
                f'fill="{color_fuente}" font-family="Segoe UI, sans-serif" '
                f'font-size="13" font-weight="bold">{txt}</text>'
            )
        else:
            t1 = html.escape(lineas[0])
            t2 = html.escape(lineas[1])
            partes.append(
                f'<text x="{cx:.1f}" y="{cy - 4:.1f}" text-anchor="middle" '
                f'fill="{color_fuente}" font-family="Segoe UI, sans-serif" '
                f'font-size="11" font-weight="bold">{t1}</text>'
            )
            partes.append(
                f'<text x="{cx:.1f}" y="{cy + 14:.1f}" text-anchor="middle" '
                f'fill="{color_fuente}" font-family="Segoe UI, sans-serif" '
                f'font-size="13" font-weight="bold">{t2}</text>'
            )

    partes.append("</svg>")
    return "\n".join(partes)


def generar_reportes(
    tokens: List[Token],
    errores: List[ErrorReporte],
    resultados: List[ResultadoOperacion],
    estilos: Dict[str, str],
    carnet: str = "202300379",
    directorio_salida: str = ".",
) -> Tuple[str, str]:
    ruta_html = os.path.join(directorio_salida, f"RESULTADOS_{carnet}.html")
    ruta_json = os.path.join(directorio_salida, f"ERRORES_{carnet}.json")

    datos_json = {
        "errores": [
            {
                "numero": e.numero,
                "categoria": e.categoria,
                "lexema": e.lexema,
                "descripcion": e.descripcion,
                "fila": e.fila,
                "columna": e.columna,
            }
            for e in errores
        ]
    }
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(datos_json, f, indent=4, ensure_ascii=False)

    filas_lexemas = "\n".join(
        f"<tr><td>{t.numero}</td><td><code>{html.escape(t.lexema)}</code></td>"
        f"<td>{html.escape(t.tipo)}</td><td>{t.fila}</td><td>{t.columna}</td></tr>"
        for t in tokens
    ) or '<tr><td colspan="5" style="text-align:center;">Sin lexemas</td></tr>'

    filas_errores = "\n".join(
        f"<tr><td>{e.numero}</td><td><span class='badge err'>{html.escape(e.categoria)}</span></td>"
        f"<td><code>{html.escape(e.lexema)}</code></td><td>{html.escape(e.descripcion)}</td>"
        f"<td>{e.fila}</td><td>{e.columna}</td></tr>"
        for e in errores
    ) or '<tr><td colspan="6" style="text-align:center;">Sin errores detectados</td></tr>'

    filas_ops = "\n".join(
        f"<tr><td>{r.numero}</td><td>{html.escape(r.operacion)}</td>"
        f"<td>{html.escape(r.operandos_texto)}</td>"
        f"<td>{('—' if r.resultado is None else _formatear_num(r.resultado))}</td>"
        f"<td><span class='badge {'ok' if r.estado == 'Correcta' else 'err'}'>{html.escape(r.estado)}</span></td></tr>"
        for r in resultados
    ) or '<tr><td colspan="5" style="text-align:center;">Sin operaciones procesadas</td></tr>'

    titulo_arboles = html.escape(estilos.get("Texto", "Resultado de operaciones"))
    bloque_arboles = []
    for r in resultados:
        if r.arbol is not None:
            svg = _render_arbol_svg(r.arbol, estilos)
            bloque_arboles.append(
                f"<div class='card-arbol'><h4>Operación #{r.numero}: {html.escape(r.operacion)} = "
                f"{_formatear_num(r.resultado)}</h4>{svg}</div>"
            )
    html_arboles = "\n".join(bloque_arboles) or "<p>No hay operaciones válidas para graficar.</p>"

    documento = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>RESULTADOS_{carnet} - Analizador LSON</title>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 28px; background: #f8fafc; color: #0f172a; }}
  h1 {{ color: #1e293b; border-bottom: 3px solid #2563eb; padding-bottom: 8px; }}
  h2 {{ color: #1e40af; margin-top: 28px; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; box-shadow: 0 1px 3px rgba(0,0,0,.08); margin-top: 10px; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 8px 12px; text-align: left; font-size: 14px; }}
  th {{ background: #1e3a8a; color: #fff; }}
  tr:nth-child(even) {{ background: #f1f5f9; }}
  code {{ background: #e2e8f0; padding: 2px 5px; border-radius: 4px; }}
  .badge {{ padding: 3px 8px; border-radius: 12px; font-size: 12px; font-weight: 600; }}
  .ok {{ background: #dcfce7; color: #166534; }}
  .err {{ background: #fee2e2; color: #991b1b; }}
  .grid-arboles {{ display: flex; flex-wrap: wrap; gap: 18px; margin-top: 12px; }}
  .card-arbol {{ background: #fff; padding: 14px; border: 1px solid #cbd5e1; border-radius: 10px; overflow-x: auto; }}
  .card-arbol h4 {{ margin: 0 0 10px 0; color: #0f172a; }}
</style>
</head>
<body>
  <h1>Reportes LSON — Carné {carnet}</h1>

  <h2>Tabla 01: Lexemas</h2>
  <table>
    <thead><tr><th>No.</th><th>Lexema</th><th>Tipo de Token</th><th>Fila</th><th>Columna</th></tr></thead>
    <tbody>{filas_lexemas}</tbody>
  </table>

  <h2>Tabla 02: Errores</h2>
  <table>
    <thead><tr><th>No.</th><th>Categoría</th><th>Lexema</th><th>Descripción</th><th>Fila</th><th>Columna</th></tr></thead>
    <tbody>{filas_errores}</tbody>
  </table>

  <h2>Tabla 03: Operaciones</h2>
  <table>
    <thead><tr><th>No.</th><th>Operación</th><th>Operandos</th><th>Resultado</th><th>Estado</th></tr></thead>
    <tbody>{filas_ops}</tbody>
  </table>

  <h2>{titulo_arboles}</h2>
  <div class="grid-arboles">
    {html_arboles}
  </div>
</body>
</html>
"""
    with open(ruta_html, "w", encoding="utf-8") as f:
        f.write(documento)

    return ruta_html, ruta_json