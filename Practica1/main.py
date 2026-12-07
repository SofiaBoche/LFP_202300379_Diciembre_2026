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
                    "codigo_curso": campos[0].strip(),
                    "carnet": campos[1].strip(),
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
        body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 40px; background-color: #f4f6f9; }}
        h1 {{ color: #1a365d; border-bottom: 2px solid #2b6cb0; padding-bottom: 10px; }}
        table {{ width: 100%; border-collapse: collapse; background: white; box-shadow: 0 2px 6px rgba(0,0,0,0.1); }}
        th, td {{ border: 1px solid #cbd5e0; padding: 12px; text-align: left; }}
        th {{ background-color: #2b6cb0; color: white; }}
        tr:nth-child(even) {{ background-color: #f7fafc; }}
    </style>
</head>
<body>
    <h1>{titulo}</h1>
    <table>
        <thead><tr>{ths}</tr></thead>
        <tbody>{trs}</tbody>
    </table>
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
            print("-> Reporte 3 pendiente...")
        elif opcion == "7":
            print("-> Reporte 4 pendiente...")
        elif opcion == "8":
            print("Saliendo del sistema...")
            break
        else:
            print("Opción inválida. Intente de nuevo.")

if __name__ == "__main__":
    menu()