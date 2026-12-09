import os
import math

estudiantes = {}
cursos = {}
notas = []

CARPETA_REPORTES = "Reportes"

def asegurar_carpeta_reportes():
    if not os.path.exists(CARPETA_REPORTES):
        os.makedirs(CARPETA_REPORTES)


def cargar_estudiantes():
    ruta = input("Ingrese la ruta de estudiantes.lfp: ").strip()
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            estudiantes.clear()
            for num, linea in enumerate(archivo, start=1):
                linea = linea.strip()
                if not linea:
                    continue
                campos = linea.split(",")
                if len(campos) != 4:
                    print(f"Línea {num} ignorada: formato inválido.")
                    continue
                carnet = campos[0].strip()
                estudiantes[carnet] = {
                    "nombre": campos[1].strip(),
                    "apellido": campos[2].strip(),
                    "semestre": int(campos[3].strip())
                }
        print(f"-> Se cargaron {len(estudiantes)} estudiantes correctamente.")
    except FileNotFoundError:
        print("Error: No se encontró el archivo. Verifique la ruta.")
    except ValueError:
        print("Error: El semestre debe ser un número entero.")

def cargar_cursos():
    ruta = input("Ingrese la ruta de cursos.lfp: ").strip()
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            cursos.clear()
            for num, linea in enumerate(archivo, start=1):
                linea = linea.strip()
                if not linea:
                    continue
                campos = linea.split(",")
                if len(campos) != 4:
                    print(f"Línea {num} ignorada: formato inválido.")
                    continue
                codigo = campos[0].strip()
                cursos[codigo] = {
                    "nombre": campos[1].strip(),
                    "creditos": int(campos[2].strip()),
                    "semestre": int(campos[3].strip())
                }
        print(f"-> Se cargaron {len(cursos)} cursos correctamente.")
    except FileNotFoundError:
        print("Error: No se encontró el archivo. Verifique la ruta.")
    except ValueError:
        print("Error: Créditos y semestre deben ser números enteros.")

def cargar_notas():
    ruta = input("Ingrese la ruta de notas.lfp: ").strip()
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            notas.clear()
            for num, linea in enumerate(archivo, start=1):
                linea = linea.strip()
                if not linea:
                    continue
                campos = linea.split(",")
                if len(campos) != 5:
                    print(f"Línea {num} ignorada: formato inválido.")
                    continue
                notas.append({
                    "carnet": campos[0].strip(),
                    "codigo_curso": campos[1].strip(),
                    "nota": float(campos[2].strip()),
                    "ciclo": campos[3].strip(),
                    "anio": int(campos[4].strip())
                })
        print(f"-> Se cargaron {len(notas)} registros de notas correctamente.")
    except FileNotFoundError:
        print("Error: No se encontró el archivo. Verifique la ruta.")
    except ValueError:
        print("Error: Nota y año deben ser valores numéricos.")


def guardar_html(nombre_archivo, titulo, encabezados, filas):
    asegurar_carpeta_reportes()
    ruta_salida = os.path.join(CARPETA_REPORTES, nombre_archivo)
    
    ths = "".join(f"<th>{h}</th>" for h in encabezados)
    trs = ""
    for fila in filas:
        tds = "".join(f"<td>{celda}</td>" for celda in fila)
        trs += f"<tr>{tds}</tr>\n"

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>{titulo}</title>
    <style>
        body {{
            font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
            margin: 50px auto;
            max-width: 950px;
            background-color: #fdf8f8;
            color: #4a3f41;
        }}
        .contenedor {{
            background-color: #ffffff;
            padding: 35px 40px;
            border-radius: 16px;
            box-shadow: 0 8px 24px rgba(190, 130, 145, 0.12);
            border: 1px solid #f5e6e8;
        }}
        h1 {{
            color: #8c4a58;
            font-weight: 500;
            font-size: 24px;
            letter-spacing: 0.5px;
            border-bottom: 1.5px solid #f2d5da;
            padding-bottom: 14px;
            margin-top: 0;
            margin-bottom: 24px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            overflow: hidden;
            border-radius: 10px;
        }}
        th, td {{
            padding: 14px 16px;
            text-align: left;
            border-bottom: 1px solid #f7ecee;
        }}
        th {{
            background-color: #f8e5e8;
            color: #7a3b48;
            font-weight: 600;
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.6px;
        }}
        tr:nth-child(even) {{
            background-color: #fffafa;
        }}
        tr:hover {{
            background-color: #fdf2f4;
            transition: background-color 0.2s ease;
        }}
    </style>
</head>
<body>
    <div class="contenedor">
        <h1>{titulo}</h1>
        <table>
            <thead><tr>{ths}</tr></thead>
            <tbody>{trs}</tbody>
        </table>
    </div>
</body>
</html>"""

    with open(ruta_salida, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"-> Reporte generado exitosamente en: {ruta_salida}")

def reporte_1_estadisticas_curso():
    if not cursos or not notas:
        print("Error: Primero debe cargar los archivos de cursos y notas (opciones 2 y 3).")
        return

    filas = []
    for codigo, info in cursos.items():
        calificaciones = [n["nota"] for n in notas if n["codigo_curso"] == codigo]
        cantidad = len(calificaciones)
        if cantidad == 0:
            continue
        
        promedio = sum(calificaciones) / cantidad
        nota_max = max(calificaciones)
        nota_min = min(calificaciones)
        
        varianza = sum((x - promedio) ** 2 for x in calificaciones) / cantidad
        desv_est = math.sqrt(varianza)
        
        ordenadas = sorted(calificaciones)
        mitad = cantidad // 2
        if cantidad % 2 == 0:
            mediana = (ordenadas[mitad - 1] + ordenadas[mitad]) / 2
        else:
            mediana = ordenadas[mitad]

        filas.append([
            info["nombre"], cantidad, f"{promedio:.2f}",
            f"{nota_max:.2f}", f"{nota_min:.2f}",
            f"{desv_est:.2f}", f"{mediana:.2f}"
        ])

    encabezados = ["Curso", "Estudiantes", "Promedio", "Nota Máxima", "Nota Mínima", "Desviación Estándar", "Mediana"]
    guardar_html("reporte1_estadisticas_curso.html", "Estadísticas Generales por Curso", encabezados, filas)

def reporte_2_rendimiento_estudiante():
    if not estudiantes or not cursos or not notas:
        print("Error: Primero debe cargar los tres archivos (opciones 1, 2 y 3).")
        return

    filas = []
    for carnet, info in estudiantes.items():
        notas_est = [n for n in notas if n["carnet"] == carnet]
        if not notas_est:
            continue
        
        promedio = sum(n["nota"] for n in notas_est) / len(notas_est)
        aprobados = [n for n in notas_est if n["nota"] >= 61]
        reprobados = [n for n in notas_est if n["nota"] < 61]
        
        cursos_aprobados_unicos = set(n["codigo_curso"] for n in aprobados)
        creditos = sum(cursos[c]["creditos"] for c in cursos_aprobados_unicos if c in cursos)

        nombre_completo = f"{info['nombre']} {info['apellido']}"
        filas.append([
            nombre_completo, carnet, f"{promedio:.2f}",
            len(aprobados), len(reprobados), creditos
        ])

    encabezados = ["Nombre Completo", "Carnet", "Promedio General", "Cursos Aprobados", "Cursos Reprobados", "Créditos Acumulados"]
    guardar_html("reporte2_rendimiento_estudiante.html", "Rendimiento por Estudiante", encabezados, filas)

def reporte_3_top_10_cursos():
    if not cursos or not notas:
        print("Error: Primero debe cargar los archivos de cursos y notas (opciones 2 y 3).")
        return

    conteo_cursos = []
    for codigo, info in cursos.items():
        registros = [n for n in notas if n["codigo_curso"] == codigo]
        cantidad = len(registros)
        if cantidad == 0:
            continue
        promedio = sum(n["nota"] for n in registros) / cantidad
        conteo_cursos.append((cantidad, codigo, info["nombre"], promedio))

    conteo_cursos.sort(key=lambda x: x[0], reverse=True)
    top_10 = conteo_cursos[:10]

    filas = []
    for puesto, (cantidad, codigo, nombre, promedio) in enumerate(top_10, start=1):
        filas.append([puesto, codigo, nombre, cantidad, f"{promedio:.2f}"])

    encabezados = ["Posición", "Código", "Nombre del Curso", "Cantidad de Estudiantes", "Promedio del Curso"]
    guardar_html("reporte3_top10_cursos.html", "Top 10 Cursos con Mayor Cantidad de Estudiantes", encabezados, filas)

def reporte_4_mayor_reprobacion():
    if not cursos or not notas:
        print("Error: Primero debe cargar los archivos de cursos y notas (opciones 2 y 3).")
        return

    datos_reprobacion = []
    for codigo, info in cursos.items():
        registros = [n for n in notas if n["codigo_curso"] == codigo]
        total = len(registros)
        if total == 0:
            continue
        reprobados = sum(1 for n in registros if n["nota"] < 61)
        porcentaje = (reprobados / total) * 100
        datos_reprobacion.append((porcentaje, codigo, info["nombre"], total, reprobados))

    datos_reprobacion.sort(key=lambda x: x[0], reverse=True)

    filas = []
    for porcentaje, codigo, nombre, total, reprobados in datos_reprobacion:
        filas.append([codigo, nombre, total, reprobados, f"{porcentaje:.2f}%"])

    encabezados = ["Código", "Nombre del Curso", "Total de Estudiantes", "Reprobados", "Porcentaje de Reprobación"]
    guardar_html("reporte4_mayor_reprobacion.html", "Cursos con Mayor Índice de Reprobación", encabezados, filas)


def menu():
    while True:
        print("\n=== SISTEMA DE ANÁLISIS ACADÉMICO ===")
        print("1. Cargar archivo de estudiantes")
        print("2. Cargar archivo de cursos")
        print("3. Cargar archivo de notas")
        print("4. Generar Reporte: Estadísticas por Curso")
        print("5. Generar Reporte: Rendimiento por Estudiante")
        print("6. Generar Reporte: Top 10 cursos con mayor cantidad de estudiantes")
        print("7. Generar Reporte: Cursos con Mayor Reprobación")
        print("8. Salir")
        
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            cargar_estudiantes()
        elif opcion == "2":
            cargar_cursos()
        elif opcion == "3":
            cargar_notas()
        elif opcion == "4":
            reporte_1_estadisticas_curso()
        elif opcion == "5":
            reporte_2_rendimiento_estudiante()
        elif opcion == "6":
            reporte_3_top_10_cursos()
        elif opcion == "7":
            reporte_4_mayor_reprobacion()
        elif opcion == "8":
            print("Saliendo del sistema...")
            break
        else:
            print("Opción inválida. Intente de nuevo.")

if __name__ == "__main__":
    menu()