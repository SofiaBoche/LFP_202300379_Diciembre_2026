# Proyecto 1 — Analizador Léxico LSON

Aplicación de escritorio en Python con interfaz gráfica (Tkinter) para analizar archivos `.lson` mediante un **Autómata Finito Determinista (AFD)** implementado manualmente (sin expresiones regulares ni `json.load`). Valida la estructura del lenguaje, evalúa operaciones matemáticas (incluyendo expresiones anidadas) y genera reportes automáticos en HTML y JSON.

**Estudiante:** Mónica Sofia Boche Figueroa 
**Carné:** 202300379  
**Curso:** Lenguajes Formales y de Programación — USAC (Diciembre 2026)

## Requisitos

* Python 3.x
* Librería estándar `tkinter` (incluida en la instalación estándar de Python en Windows)

## Estructura del proyecto

```text
Pro 1/
├── main.py                              # Interfaz gráfica (Tkinter) y menú principal
├── lexer.py                             # Analizador léxico (AFD manual) y reporte de tokens/errores léxicos
├── parser_eval.py                       # Validación de estructura y evaluación de operaciones
├── reporter.py                          # Generación de HTML (tablas + árboles SVG) y JSON de errores
├── README.md                            # Instrucciones de uso y descripción del proyecto
├── Manual_Tecnico_202300379.pdf         # Documentación técnica y AFD (método del árbol)
├── Manual_de_Usuario_202300379.pdf      # Guía paso a paso para el usuario final
├── RESULTADOS_202300379.html            # Último reporte HTML generado
├── ERRORES_202300379.json               # Último reporte JSON de errores generado
└── pruebas/
    ├── valido_completo.lson             # Prueba válida con operaciones y estilos
    ├── errores_lexicos_y_estructura.lson # Prueba con errores léxicos y de estructura
    └── errores_matematicos.lson         # Prueba con errores matemáticos
```

## Cómo ejecutar

1. Abre una terminal dentro de la carpeta `Pro 1`:
   ```cmd
   cd "Pro 1"
   ```
2. Ejecuta la aplicación:
   ```cmd
   python main.py
   ```
   *(También puedes abrir `main.py` en VS Code y presionar el botón **Play (`▷`)**.)*

## Uso básico

1. Haz clic en **Abrir .lson** para cargar un archivo `.lson` (de `pruebas/` o cualquier otra carpeta).
2. Edita el contenido si lo deseas y usa **Guardar** para conservar cambios.
3. Presiona **▶ Analizar** para ejecutar el análisis léxico, estructural y matemático.
4. El programa generará y abrirá automáticamente **`RESULTADOS_202300379.html`** con las 3 tablas (resultados, errores y resumen) y los árboles SVG de cada operación, además de actualizar **`ERRORES_202300379.json`**.
5. Usa **Ver Errores** para inspeccionar los errores del último análisis directamente desde la ventana.

## Operaciones soportadas

* **Binarias:** `SUMA`, `RESTA`, `MULTIPLICACION`, `DIVISION`, `POTENCIA`, `RAIZ`, `MOD`
* **Unarias:** `INVERSO`, `SENO`, `COSENO`, `TANGENTE` (funciones trigonométricas en grados)

## Restricciones cumplidas

* No utiliza expresiones regulares (`re`).
* No utiliza `json.load` para leer ni parsear archivos `.lson`.
* Acepta cualquier archivo `.lson` válido o inválido de forma dinámica.