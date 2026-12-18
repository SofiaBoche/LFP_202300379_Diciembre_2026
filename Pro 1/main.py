import os
import webbrowser
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from lexer import LexerLSON
from parser_eval import ParserEvaluadorLSON
from reporter import generar_reportes


CARNET = "202300379"
NOMBRE_ESTUDIANTE = "Mónica Sofia Boche Figueroa"  
CURSO = "Lenguajes Formales y de Programación"
SECCION = "Diciembre 2026"
PDF_MANUAL_USUARIO = "Manual_de_Usuario_202300379.pdf"
PDF_MANUAL_TECNICO = "Manual_Tecnico_202300379.pdf"


class AppLSON(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"Proyecto 1 - Analizador Léxico LSON ({CARNET})")
        self.geometry("980x660")
        self.minsize(780, 520)

        self.archivo_actual = None
        self.ultimos_errores = []
        self.dir_base = os.path.dirname(os.path.abspath(__file__))

        self._crear_menu()
        self._crear_ui()

    def _crear_menu(self):
        barra = tk.Menu(self)

        menu_archivo = tk.Menu(barra, tearoff=0)
        menu_archivo.add_command(label="Abrir", command=self.abrir_archivo)
        menu_archivo.add_command(label="Guardar", command=self.guardar_archivo)
        menu_archivo.add_command(label="Guardar como", command=self.guardar_como)
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Analizar", command=self.analizar)
        menu_archivo.add_command(label="Errores", command=self.mostrar_errores)
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Salir", command=self.destroy)
        barra.add_cascade(label="Archivo", menu=menu_archivo)

        menu_ayuda = tk.Menu(barra, tearoff=0)
        menu_ayuda.add_command(
            label="Manual de Usuario",
            command=lambda: self.abrir_manual(PDF_MANUAL_USUARIO),
        )
        menu_ayuda.add_command(
            label="Manual Técnico",
            command=lambda: self.abrir_manual(PDF_MANUAL_TECNICO),
        )
        menu_ayuda.add_separator()
        menu_ayuda.add_command(label="Temas de Ayuda", command=self.mostrar_acerca_de)
        barra.add_cascade(label="Ayuda", menu=menu_ayuda)

        self.config(menu=barra)

    def _crear_ui(self):
        toolbar = ttk.Frame(self, padding=6)
        toolbar.pack(fill=tk.X)

        ttk.Button(toolbar, text="Abrir .lson", command=self.abrir_archivo).pack(
            side=tk.LEFT, padx=3
        )
        ttk.Button(toolbar, text="Guardar", command=self.guardar_archivo).pack(
            side=tk.LEFT, padx=3
        )
        ttk.Button(toolbar, text="▶ Analizar", command=self.analizar).pack(
            side=tk.LEFT, padx=8
        )
        ttk.Button(toolbar, text="Ver Errores", command=self.mostrar_errores).pack(
            side=tk.LEFT, padx=3
        )

        self.lbl_archivo = ttk.Label(toolbar, text="Archivo: (Sin título)")
        self.lbl_archivo.pack(side=tk.RIGHT, padx=6)

        panel = ttk.PanedWindow(self, orient=tk.VERTICAL)
        panel.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        frame_editor = ttk.LabelFrame(panel, text="Editor LSON", padding=4)
        self.editor = scrolledtext.ScrolledText(
            frame_editor, font=("Consolas", 11), undo=True
        )
        self.editor.pack(fill=tk.BOTH, expand=True)
        panel.add(frame_editor, weight=3)

        frame_consola = ttk.LabelFrame(panel, text="Consola de salida", padding=4)
        self.consola = scrolledtext.ScrolledText(
            frame_consola, font=("Consolas", 10), height=9, state=tk.DISABLED
        )
        self.consola.pack(fill=tk.BOTH, expand=True)
        panel.add(frame_consola, weight=1)

    def _escribir_consola(self, texto: str):
        self.consola.config(state=tk.NORMAL)
        self.consola.delete("1.0", tk.END)
        self.consola.insert(tk.END, texto)
        self.consola.config(state=tk.DISABLED)

    def abrir_archivo(self):
        ruta = filedialog.askopenfilename(
            title="Abrir archivo LSON",
            filetypes=[("Archivos LSON", "*.lson"), ("Todos los archivos", "*.*")],
        )
        if not ruta:
            return
        with open(ruta, "r", encoding="utf-8") as f:
            contenido = f.read()
        self.editor.delete("1.0", tk.END)
        self.editor.insert("1.0", contenido)
        self.archivo_actual = ruta
        self.lbl_archivo.config(text=f"Archivo: {os.path.basename(ruta)}")
        self._escribir_consola(f"Archivo cargado: {ruta}")

    def guardar_archivo(self):
        if not self.archivo_actual:
            self.guardar_como()
            return
        with open(self.archivo_actual, "w", encoding="utf-8") as f:
            f.write(self.editor.get("1.0", tk.END))
        self._escribir_consola(f"Archivo guardado: {self.archivo_actual}")

    def guardar_como(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar archivo LSON como...",
            defaultextension=".lson",
            filetypes=[("Archivos LSON", "*.lson"), ("Todos los archivos", "*.*")],
        )
        if not ruta:
            return
        self.archivo_actual = ruta
        self.lbl_archivo.config(text=f"Archivo: {os.path.basename(ruta)}")
        self.guardar_archivo()

    def analizar(self):
        codigo = self.editor.get("1.0", tk.END)
        if not codigo.strip():
            messagebox.showwarning("Editor vacío", "Escribe o abre un archivo .lson primero.")
            return

        lexer = LexerLSON(codigo)
        tokens, errores_lex = lexer.analizar()

        parser_eval = ParserEvaluadorLSON(tokens, errores_lex)
        resultados, errores_totales, estilos = parser_eval.ejecutar()
        self.ultimos_errores = errores_totales

        ruta_html, ruta_json = generar_reportes(
            tokens=tokens,
            errores=errores_totales,
            resultados=resultados,
            estilos=estilos,
            carnet=CARNET,
            directorio_salida=self.dir_base,
        )

        resumen = [
            f"Análisis completado.",
            f"Tokens reconocidos: {len(tokens)}",
            f"Operaciones procesadas: {len(resultados)}",
            f"Errores totales: {len(errores_totales)}",
            f"HTML generado: {ruta_html}",
            f"JSON generado: {ruta_json}",
        ]
        self._escribir_consola("\n".join(resumen))

        webbrowser.open(f"file://{os.path.abspath(ruta_html)}")

    def mostrar_errores(self):
        if not self.ultimos_errores:
            messagebox.showinfo("Errores", "No hay errores registrados en el último análisis.")
            return

        ventana = tk.Toplevel(self)
        ventana.title("Errores del último análisis")
        ventana.geometry("820x360")

        cols = ("No.", "Categoría", "Lexema", "Descripción", "Fila", "Columna")
        tabla = ttk.Treeview(ventana, columns=cols, show="headings")
        for c in cols:
            tabla.heading(c, text=c)
        tabla.column("No.", width=45, anchor=tk.CENTER)
        tabla.column("Categoría", width=100, anchor=tk.CENTER)
        tabla.column("Lexema", width=120)
        tabla.column("Descripción", width=390)
        tabla.column("Fila", width=55, anchor=tk.CENTER)
        tabla.column("Columna", width=65, anchor=tk.CENTER)

        for e in self.ultimos_errores:
            tabla.insert(
                "",
                tk.END,
                values=(e.numero, e.categoria, e.lexema, e.descripcion, e.fila, e.columna),
            )

        scroll = ttk.Scrollbar(ventana, orient=tk.VERTICAL, command=tabla.yview)
        tabla.configure(yscrollcommand=scroll.set)
        tabla.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def abrir_manual(self, nombre_pdf: str):
        ruta_pdf = os.path.join(self.dir_base, nombre_pdf)
        if not os.path.exists(ruta_pdf):
            messagebox.showwarning(
                "Manual no encontrado",
                f"No se encontró el archivo:\n{ruta_pdf}\n\nColoca el PDF en la carpeta Pro 1.",
            )
            return
        os.startfile(ruta_pdf) if os.name == "nt" else webbrowser.open(f"file://{ruta_pdf}")

    def mostrar_acerca_de(self):
        messagebox.showinfo(
            "Temas de Ayuda",
            f"Estudiante: {NOMBRE_ESTUDIANTE}\n"
            f"Carné: {CARNET}\n"
            f"Curso: {CURSO}\n"
            f"Período: {SECCION}\n\n"
            "Proyecto 1: Analizador Léxico en LSON",
        )


if __name__ == "__main__":
    app = AppLSON()
    app.mainloop()