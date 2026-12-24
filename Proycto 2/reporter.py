import html
import json
import os
import shutil
import subprocess
from models import ModeloAgentes, ErrorAnalisis

CARNET = "202300379"


def _escapar_dot(texto: str) -> str:
    return texto.replace("\\", "\\\\").replace('"', '\\"')


def generar_dot_relaciones(modelo: ModeloAgentes) -> str:
    lineas = [
        "digraph OrganizacionesAgentes {",
        '    rankdir=TB;',
        '    compound=true;',
        '    fontname="Arial";',
        '    node [shape=box, style="rounded,filled", fillcolor="#EBF5FB", color="#2E86C1", fontname="Arial"];',
        '    edge [fontname="Arial"];',
        "",
    ]

    agentes_por_org: dict[str, list] = {org.id: [] for org in modelo.organizaciones}
    for ag in modelo.agentes:
        agentes_por_org.setdefault(ag.organizacion, []).append(ag)

    for org in modelo.organizaciones:
        org_label = f"{_escapar_dot(org.nombre)}\\n({org.id})"
        lineas.append(f'    subgraph cluster_{org.id} {{')
        lineas.append(f'        label="{org_label}";')
        lineas.append('        style="rounded,filled";')
        lineas.append('        color="#1F618D";')
        lineas.append('        fillcolor="#F8F9F9";')
        for ag in agentes_por_org.get(org.id, []):
            ag_label = f"{_escapar_dot(ag.nombre)}\\n[{ag.id}]\\nRol: {_escapar_dot(ag.rol)}"
            lineas.append(f'        "{ag.id}" [label="{ag_label}"];')
        lineas.append("    }")
        lineas.append("")

    for rel in modelo.relaciones:
        if rel.tipo == "SUPERVISA":
            lineas.append(
                f'    "{rel.origen}" -> "{rel.destino}" '
                '[style=solid, color="#1B4F72", penwidth=1.8, arrowhead=normal];'
            )
        elif rel.tipo == "COMUNICA":
            # Sin etiqueta, punteada y dirigida
            lineas.append(
                f'    "{rel.origen}" -> "{rel.destino}" '
                '[style=dashed, color="#D35400", penwidth=1.5, arrowhead=open];'
            )

    lineas.extend([
        "",
        "    subgraph cluster_leyenda {",
        '        label="Leyenda";',
        '        style="rounded";',
        '        color="#7F8C8D";',
        '        node [shape=point, width=0.01, style=invis];',
        '        sup_a [label=""]; sup_b [label=""];',
        '        com_a [label=""]; com_b [label=""];',
        '        sup_a -> sup_b [label=" Supervisión (sólida)", style=solid, color="#1B4F72", penwidth=1.8];',
        '        com_a -> com_b [label=" Comunicación (punteada)", style=dashed, color="#D35400", penwidth=1.5, arrowhead=open];',
        "    }",
        "}",
    ])

    return "\n".join(lineas)


def exportar_diagrama(modelo: ModeloAgentes, carpeta_salida: str) -> tuple[str, str | None, str]:
    os.makedirs(carpeta_salida, exist_ok=True)
    ruta_dot = os.path.join(carpeta_salida, "estructura_relaciones.dot")
    ruta_png = os.path.join(carpeta_salida, "estructura_relaciones.png")

    contenido_dot = generar_dot_relaciones(modelo)
    with open(ruta_dot, "w", encoding="utf-8") as f:
        f.write(contenido_dot)

    if shutil.which("dot"):
        try:
            subprocess.run(
                ["dot", "-Tpng", ruta_dot, "-o", ruta_png],
                check=True,
                capture_output=True,
                text=True,
            )
            return ruta_dot, ruta_png, "Diagrama PNG generado con Graphviz."
        except subprocess.CalledProcessError as e:
            return ruta_dot, None, f"Se guardó el .dot, pero falló Graphviz: {e.stderr.strip()}"

    return (
        ruta_dot,
        None,
        "Se guardó el archivo .dot. Instala Graphviz en el PATH para generar automáticamente el PNG.",
    )


def _estilo_base_html(titulo: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>{html.escape(titulo)}</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 28px; color: #222; background: #f7f9fb; }}
  h1, h2 {{ color: #1B4F72; }}
  table {{ border-collapse: collapse; width: 100%; margin: 14px 0 28px; background: #fff; }}
  th, td {{ border: 1px solid #d0d7de; padding: 10px 12px; text-align: left; }}
  th {{ background: #1B4F72; color: #fff; }}
  tr:nth-child(even) {{ background: #f2f6fa; }}
  .card {{ display: inline-block; background: #fff; border: 1px solid #d0d7de; border-radius: 6px; padding: 12px 18px; margin: 6px 10px 16px 0; }}
  .card strong {{ display: block; font-size: 22px; color: #1B4F72; }}
</style>
</head>
<body>
<h1>{html.escape(titulo)}</h1>
"""


def generar_html_tareas(modelo: ModeloAgentes, ruta_salida: str) -> str:
    agentes_map = {a.id: a for a in modelo.agentes}
    orgs_map = {o.id: o for o in modelo.organizaciones}

    filas = []
    for t in modelo.tareas:
        ag = agentes_map.get(t.asignada_a)
        nombre_ag = f"{ag.nombre} ({ag.id})" if ag else t.asignada_a
        org = orgs_map.get(ag.organizacion) if ag else None
        nombre_org = f"{org.nombre} ({org.id})" if org else "—"
        filas.append(
            f"<tr>"
            f"<td>{html.escape(t.id)}</td>"
            f"<td>{html.escape(t.descripcion)}</td>"
            f"<td>{html.escape(nombre_ag)}</td>"
            f"<td>{html.escape(nombre_org)}</td>"
            f"</tr>"
        )

    cuerpo = (
        _estilo_base_html("Reporte de Asignación de Tareas")
        + "<table><thead><tr>"
        "<th>ID Tarea</th><th>Descripción</th><th>Agente Responsable</th><th>Organización</th>"
        "</tr></thead><tbody>"
        + ("\n".join(filas) if filas else "<tr><td colspan='4'>Sin tareas registradas</td></tr>")
        + "</tbody></table></body></html>"
    )

    os.makedirs(os.path.dirname(ruta_salida) or ".", exist_ok=True)
    with open(ruta_salida, "w", encoding="utf-8") as f:
        f.write(cuerpo)
    return ruta_salida


def generar_html_resumen(modelo: ModeloAgentes, ruta_salida: str) -> str:
    total_orgs = len(modelo.organizaciones)
    total_comunica = sum(1 for r in modelo.relaciones if r.tipo == "COMUNICA")

    agentes_por_org = {o.id: 0 for o in modelo.organizaciones}
    for a in modelo.agentes:
        agentes_por_org[a.organizacion] = agentes_por_org.get(a.organizacion, 0) + 1

    tareas_por_agente = {a.id: 0 for a in modelo.agentes}
    for t in modelo.tareas:
        tareas_por_agente[t.asignada_a] = tareas_por_agente.get(t.asignada_a, 0) + 1

    agentes_sin_tareas = [a for a in modelo.agentes if tareas_por_agente.get(a.id, 0) == 0]

    filas_orgs = "\n".join(
        f"<tr><td>{html.escape(o.id)}</td><td>{html.escape(o.nombre)}</td>"
        f"<td>{agentes_por_org.get(o.id, 0)}</td></tr>"
        for o in modelo.organizaciones
    )
    filas_agentes = "\n".join(
        f"<tr><td>{html.escape(a.id)}</td><td>{html.escape(a.nombre)}</td>"
        f"<td>{tareas_por_agente.get(a.id, 0)}</td></tr>"
        for a in modelo.agentes
    )
    filas_sin_tareas = "\n".join(
        f"<li>{html.escape(a.nombre)} ({html.escape(a.id)})</li>"
        for a in agentes_sin_tareas
    )

    cuerpo = (
        _estilo_base_html("Resumen General del Modelo de Agentes")
        + f'<div class="card"><span>Organizaciones</span><strong>{total_orgs}</strong></div>'
        + f'<div class="card"><span>Agentes totales</span><strong>{len(modelo.agentes)}</strong></div>'
        + f'<div class="card"><span>Relaciones de comunicación</span><strong>{total_comunica}</strong></div>'
        + "<h2>Agentes por organización</h2>"
        + "<table><thead><tr><th>ID</th><th>Nombre</th><th>Cantidad de agentes</th></tr></thead><tbody>"
        + (filas_orgs or "<tr><td colspan='3'>Sin organizaciones</td></tr>")
        + "</tbody></table>"
        + "<h2>Tareas por agente</h2>"
        + "<table><thead><tr><th>ID Agente</th><th>Nombre</th><th>Cantidad de tareas</th></tr></thead><tbody>"
        + (filas_agentes or "<tr><td colspan='3'>Sin agentes</td></tr>")
        + "</tbody></table>"
        + "<h2>Agentes sin tareas</h2>"
        + (f"<ul>{filas_sin_tareas}</ul>" if filas_sin_tareas else "<p>Todos los agentes tienen al menos una tarea.</p>")
        + "</body></html>"
    )

    os.makedirs(os.path.dirname(ruta_salida) or ".", exist_ok=True)
    with open(ruta_salida, "w", encoding="utf-8") as f:
        f.write(cuerpo)
    return ruta_salida


def exportar_errores_json(errores: list[ErrorAnalisis], carpeta_salida: str) -> str:
    os.makedirs(carpeta_salida, exist_ok=True)
    ruta_json = os.path.join(carpeta_salida, f"ERRORES_{CARNET}.json")
    data = [
        {
            "categoria": e.categoria,
            "lexema": e.lexema,
            "descripcion": e.descripcion,
            "fila": e.fila,
            "columna": e.columna,
        }
        for e in errores
    ]
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    return ruta_json