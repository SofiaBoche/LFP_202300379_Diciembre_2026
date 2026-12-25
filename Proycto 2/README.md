# Proyecto 2 — Lenguaje para Equipos de Agentes de IA (.agent)

**Curso:** Lenguajes Formales y de Programación  
**Facultad de Ingeniería — Universidad de San Carlos de Guatemala**  
**Carné:** 202300379  

Aplicación de escritorio en Python con interfaz gráfica en **Tkinter** que analiza archivos `.agent` mediante un **Autómata Finito Determinista (AFD)** y un **Analizador Sintáctico Descendente Recursivo (GLC)** implementados manualmente (sin usar `re` ni `json.load()`), valida la consistencia del modelo y genera reportes gráficos y tabulares.

## Requisitos
- **Python 3.10+** (incluye `tkinter` por defecto en Windows).
- **Graphviz** (opcional, recomendado): instalado y agregado al `PATH` del sistema para exportar automáticamente el diagrama `estructura_relaciones.png`. Si no está instalado, igual se genera `estructura_relaciones.dot`.

## Estructura del proyecto
```text
Proycto 2/
├── main.py          # Punto de entrada de la aplicación
├── gui.py           # Interfaz gráfica en Tkinter
├── models.py        # Estructuras de datos (Token, Error, Organizacion, Agente, Relacion, Tarea)
├── lexer.py         # Analizador léxico manual (AFD)
├── parser.py        # Analizador sintáctico manual (GLC)
├── validator.py     # Validaciones semánticas y de consistencia
├── reporter.py      # Exportación de reportes HTML, Graphviz (.dot/.png) y JSON de errores
├── pruebas/         # Archivos .agent válidos e inválidos de prueba
├── reportes_salida/ # Carpeta generada automáticamente al exportar reportes
└── docs/            # Manual técnico y manual de usuario en PDF