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
            print("-> Reporte 1 pendiente...")
        elif opcion == "5":
            print("-> Reporte 2 pendiente...")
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