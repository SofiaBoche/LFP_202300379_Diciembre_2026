import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import webbrowser

from lexer import AnalizadorLexico
from parser import AnalizadorSintactico
from validator import validar_modelo
from reporter import (
    exportar_diagrama,
    generar_html_tareas,
    generar_html_resumen,
    exportar_errores_json,
)


class AplicacionAgentes(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Proyecto 2 LFP - Analizador de Equipos de Agentes (.agent)")
        self.geometry("1080x700")
        self.minsize(900, 580)

        self.ruta_actual: str | None = None
        self.tokens = []
        self.errores = []
        self.modelo = None

        self._construir_barra_superior()
        self._construir_paneles()

        self.barra_estado = tk.Label(
            self, text="Listo. Abre o escribe un archivo .agent para comenzar.",
            anchor="w", relief="sunken", padx=8
        )
        self.barra_estado.pack(fill="x", side="bottom")

    def _construir_barra_superior(self):
        barra = tk.Frame(self, bg="#1B4F72", pady=6, padx=8)
        barra.pack(fill="x")

        botones = [
            ("Abrir .agent", self.abrir_archivo),
            ("Guardar", self.guardar_archivo),
            ("Guardar como", self.guardar_como),
            ("Analizar", self.analizar),
            ("Exportar reportes", self.exportar_reportes),
        ]
        for texto, cmd in botones:
            btn = tk.Button(
                barra, text=texto, command=cmd,
                bg="#2E86C1", fg="white", relief="flat",
                padx=12, pady=5, font=("Arial", 10, "bold"), cursor="hand2"
            )
            btn.pack(side="left", padx=4)

    def _construir_paneles(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)

        tab_editor = tk.Frame(self.notebook)
        self.notebook.add(tab_editor, text="Editor .agent")

        scroll_y = tk.Scrollbar(tab_editor)
        scroll_y.pack(side="right", fill="y")
        self.editor = tk.Text(
            tab_editor, wrap="none", font=("Consolas", 11),
            undo=True, yscrollcommand=scroll_y.set
        )
        self.editor.pack(fill="both", expand=True)
        scroll_y.config(command=self.editor.yview)

        tab_tokens = tk.Frame(self.notebook)
        self.notebook.add(tab_tokens, text="Tokens")
        self.tabla_tokens = self._crear_tabla(
            tab_tokens,
            [("tipo", "Tipo", 180), ("lexema", "Lexema", 360), ("fila", "Fila", 80), ("columna", "Columna", 80)],
        )

        tab_errores = tk.Frame(self.notebook)
        self.notebook.add(tab_errores, text="Errores")
        self.tabla_errores = self._crear_tabla(
            tab_errores,
            [
                ("categoria", "Categoría", 120),
                ("lexema", "Lexema", 150),
                ("descripcion", "Descripción", 500),
                ("fila", "Fila", 70),
                ("columna", "Columna", 70),
            ],
        )

        tab_tareas = tk.Frame(self.notebook)
        self.notebook.add(tab_tareas, text="Asignación de Tareas")
        self.tabla_tareas = self._crear_tabla(
            tab_tareas,
            [
                ("id", "ID Tarea", 160),
                ("descripcion", "Descripción", 380),
                ("agente", "Agente Responsable", 200),
                ("organizacion", "Organización", 200),
            ],
        )

        tab_resumen = tk.Frame(self.notebook)
        self.notebook.add(tab_resumen, text="Resumen General")
        self.texto_resumen = tk.Text(tab_resumen, font=("Consolas", 11), state="disabled", padx=12, pady=12)
        self.texto_resumen.pack(fill="both", expand=True)

    def _crear_tabla(self, parent, columnas):
        frame = tk.Frame(parent)
        frame.pack(fill="both", expand=True)
        ids = [c[0] for c in columnas]
        tree = ttk.Treeview(frame, columns=ids, show="headings")
        for col_id, titulo, ancho in columnas:
            tree.heading(col_id, text=titulo)
            tree.column(col_id, width=ancho, anchor="w")

        scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True)
        return tree

    def _limpiar_tabla(self, tree):
        for item in tree.get_children():
            tree.delete(item)

    def abrir_archivo(self):
        ruta = filedialog.askopenfilename(
            title="Abrir archivo .agent",
            filetypes=[("Archivos agent", "*.agent"), ("Todos los archivos", "*.*")],
        )
        if not ruta:
            return
        with open(ruta, "r", encoding="utf-8") as f:
            contenido = f.read()
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", contenido)
        self.ruta_actual = ruta
        self.barra_estado.config(text=f"Archivo abierto: {ruta}")
        self.notebook.select(0)

    def guardar_archivo(self):
        if not self.ruta_actual:
            self.guardar_como()
            return
        contenido = self.editor.get("1.0", "end-1c")
        with open(self.ruta_actual, "w", encoding="utf-8") as f:
            f.write(contenido)
        self.barra_estado.config(text=f"Archivo guardado: {self.ruta_actual}")

    def guardar_como(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar archivo .agent",
            defaultextension=".agent",
            filetypes=[("Archivos agent", "*.agent"), ("Todos los archivos", "*.*")],
        )
        if not ruta:
            return
        self.ruta_actual = ruta
        self.guardar_archivo()

    def analizar(self):
        contenido = self.editor.get("1.0", "end-1c")
        if not contenido.strip():
            messagebox.showwarning("Editor vacío", "Escribe o abre un archivo .agent antes de analizar.")
            return

        lex = AnalizadorLexico(contenido)
        self.tokens, err_lex = lex.analizar()

        syn = AnalizadorSintactico(self.tokens)
        self.modelo, err_syn = syn.analizar()

        err_sem = validar_modelo(self.modelo)

        self.errores = err_lex + err_syn + err_sem

        self._limpiar_tabla(self.tabla_tokens)
        for tok in self.tokens:
            if tok.tipo != "EOF":
                self.tabla_tokens.insert("", "end", values=(tok.tipo, tok.lexema, tok.fila, tok.columna))

        self._limpiar_tabla(self.tabla_errores)
        for err in self.errores:
            self.tabla_errores.insert(
                "", "end", values=(err.categoria, err.lexema, err.descripcion, err.fila, err.columna)
            )

        self._limpiar_tabla(self.tabla_tareas)
        self._escribir_resumen("")

        if self.errores:
            self.modelo = None
            self.barra_estado.config(
                text=f"Análisis finalizado con {len(self.errores)} error(es). No se generan reportes finales."
            )
            self.notebook.select(2)  # pestaña Errores
            messagebox.showerror(
                "Errores encontrados",
                f"Se encontraron {len(self.errores)} error(es). Revisa la pestaña 'Errores'.",
            )
            return

        agentes_map = {a.id: a for a in self.modelo.agentes}
        orgs_map = {o.id: o for o in self.modelo.organizaciones}
        for t in self.modelo.tareas:
            ag = agentes_map.get(t.asignada_a)
            nombre_ag = f"{ag.nombre} ({ag.id})" if ag else t.asignada_a
            org = orgs_map.get(ag.organizacion) if ag else None
            nombre_org = f"{org.nombre} ({org.id})" if org else "—"
            self.tabla_tareas.insert("", "end", values=(t.id, t.descripcion, nombre_ag, nombre_org))

        self._escribir_resumen(self._construir_texto_resumen(self.modelo))
        self.barra_estado.config(
            text=f"Análisis exitoso: {len(self.tokens) - 1} tokens, 0 errores."
        )
        self.notebook.select(4) 
        messagebox.showinfo("Análisis exitoso", "El archivo .agent es válido. Ya puedes consultar o exportar los reportes.")

    def _construir_texto_resumen(self, modelo) -> str:
        total_orgs = len(modelo.organizaciones)
        total_comunica = sum(1 for r in modelo.relaciones if r.tipo == "COMUNICA")
        agentes_por_org = {o.id: 0 for o in modelo.organizaciones}
        for a in modelo.agentes:
            agentes_por_org[a.organizacion] = agentes_por_org.get(a.organizacion, 0) + 1
        tareas_por_agente = {a.id: 0 for a in modelo.agentes}
        for t in modelo.tareas:
            tareas_por_agente[t.asignada_a] = tareas_por_agente.get(t.asignada_a, 0) + 1
        sin_tareas = [a for a in modelo.agentes if tareas_por_agente.get(a.id, 0) == 0]

        lineas = [
            f"Cantidad de organizaciones: {total_orgs}",
            f"Cantidad total de agentes: {len(modelo.agentes)}",
            f"Total de relaciones de comunicación: {total_comunica}",
            "",
            "--- Agentes por organización ---",
        ]
        for o in modelo.organizaciones:
            lineas.append(f"  - {o.nombre} ({o.id}): {agentes_por_org.get(o.id, 0)} agente(s)")

        lineas.append("")
        lineas.append("--- Tareas por agente ---")
        for a in modelo.agentes:
            lineas.append(f"  - {a.nombre} ({a.id}): {tareas_por_agente.get(a.id, 0)} tarea(s)")

        lineas.append("")
        lineas.append("--- Agentes sin tareas ---")
        if sin_tareas:
            for a in sin_tareas:
                lineas.append(f"  - {a.nombre} ({a.id})")
        else:
            lineas.append("  Todos los agentes tienen al menos una tarea asignada.")

        return "\n".join(lineas)

    def _escribir_resumen(self, texto: str):
        self.texto_resumen.config(state="normal")
        self.texto_resumen.delete("1.0", "end")
        self.texto_resumen.insert("1.0", texto)
        self.texto_resumen.config(state="disabled")

    def exportar_reportes(self):
        carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reportes_salida")

        if self.errores:
            ruta_json = exportar_errores_json(self.errores, carpeta)
            self.barra_estado.config(text=f"Errores exportados a: {ruta_json}")
            messagebox.showinfo(
                "Errores exportados",
                f"Como el archivo contiene errores, solo se exportó:\n{ruta_json}",
            )
            return

        if not self.modelo:
            messagebox.showwarning("Sin datos", "Primero analiza un archivo .agent válido.")
            return

        ruta_dot, ruta_png, msg_diag = exportar_diagrama(self.modelo, carpeta)
        ruta_tareas = generar_html_tareas(self.modelo, os.path.join(carpeta, "reporte_tareas.html"))
        ruta_resumen = generar_html_resumen(self.modelo, os.path.join(carpeta, "reporte_resumen.html"))

        webbrowser.open(f"file://{os.path.abspath(ruta_tareas)}")
        webbrowser.open(f"file://{os.path.abspath(ruta_resumen)}")

        self.barra_estado.config(text=f"Reportes exportados en: {carpeta}")
        messagebox.showinfo(
            "Reportes exportados",
            f"Se generaron los reportes en:\n{carpeta}\n\n"
            f"- {os.path.basename(ruta_tareas)}\n"
            f"- {os.path.basename(ruta_resumen)}\n"
            f"- {os.path.basename(ruta_dot)}"
            + (f"\n- {os.path.basename(ruta_png)}" if ruta_png else "")
            + f"\n\n{msg_diag}",
        )