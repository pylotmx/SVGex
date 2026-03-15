"""
SVGex - Pestaña del editor de genogramas.
"""
import os
import customtkinter as ctk
from tkinter import filedialog, messagebox
from genogram.models import Persona, Relacion, Genograma
from genogram.canvas_editor import CanvasEditor
from genogram.toolbar import Toolbar
from genogram.dialogs import DialogoPersona, DialogoRelacion, DialogoPropiedades
from genogram.io_manager import IOManager


class GenogramTab(ctk.CTkFrame):
    """Pestaña de editor de genogramas."""

    def __init__(self, parent, status_callback=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.status_callback = status_callback
        self.genograma = Genograma()

        self._build_ui()
        self._setup_callbacks()

    def _build_ui(self):
        # ── Main layout: toolbar | canvas | properties ──
        main = ctk.CTkFrame(self, fg_color="#1a1a2e", corner_radius=0)
        main.pack(fill="both", expand=True)

        # Toolbar (left)
        self.toolbar = Toolbar(main)
        self.toolbar.pack(side="left", fill="y")

        # Canvas area (center)
        canvas_frame = ctk.CTkFrame(main, fg_color="#0f0f23", corner_radius=0)
        canvas_frame.pack(side="left", fill="both", expand=True)

        # Title bar above canvas
        title_bar = ctk.CTkFrame(canvas_frame, fg_color="#16213e", height=40, corner_radius=0)
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)

        self.lbl_title = ctk.CTkLabel(title_bar, text="📊 Genograma sin título",
                                       font=("Segoe UI", 13, "bold"),
                                       text_color="#00E5FF")
        self.lbl_title.pack(side="left", padx=15)

        self.lbl_count = ctk.CTkLabel(title_bar, text="0 personas | 0 relaciones",
                                       font=("Segoe UI", 10),
                                       text_color="#7F8C8D")
        self.lbl_count.pack(side="right", padx=15)

        # Canvas editor
        self.editor = CanvasEditor(canvas_frame, self.genograma)

        # Properties panel (right)
        self.props_panel = ctk.CTkFrame(main, fg_color="#16213e", width=220, corner_radius=0)
        self.props_panel.pack(side="right", fill="y")
        self.props_panel.pack_propagate(False)

        ctk.CTkLabel(self.props_panel, text="📌 Propiedades",
                     font=("Segoe UI", 13, "bold"),
                     text_color="#00E5FF").pack(pady=(12, 8), padx=10)

        sep = ctk.CTkFrame(self.props_panel, fg_color="#00E5FF", height=1)
        sep.pack(fill="x", padx=15, pady=(0, 10))

        self.prop_info = ctk.CTkLabel(self.props_panel,
                                       text="Seleccione una persona\npara ver sus propiedades",
                                       font=("Segoe UI", 10),
                                       text_color="#7F8C8D",
                                       justify="center")
        self.prop_info.pack(padx=10, pady=5)

        self.prop_details = ctk.CTkTextbox(self.props_panel, fg_color="#0f3460",
                                            text_color="#ECF0F1", font=("Segoe UI", 10),
                                            height=300, state="disabled")
        self.prop_details.pack(fill="x", padx=10, pady=5)

        # Edit button for selected person
        self.btn_edit = ctk.CTkButton(self.props_panel, text="✏️  Editar Persona",
                                       fg_color="#00E5FF", hover_color="#00B8D4",
                                       text_color="#1a1a2e", font=("Segoe UI", 11, "bold"),
                                       height=34, state="disabled",
                                       command=self._editar_seleccion)
        self.btn_edit.pack(fill="x", padx=10, pady=(5, 3))

        self.btn_del = ctk.CTkButton(self.props_panel, text="🗑️  Eliminar",
                                      fg_color="#E74C3C", hover_color="#C0392B",
                                      text_color="white", font=("Segoe UI", 11, "bold"),
                                      height=34, state="disabled",
                                      command=self._eliminar_seleccion)
        self.btn_del.pack(fill="x", padx=10, pady=(0, 10))

        # Legend
        sep2 = ctk.CTkFrame(self.props_panel, fg_color="#2C3E50", height=1)
        sep2.pack(fill="x", padx=15, pady=(10, 5))

        ctk.CTkLabel(self.props_panel, text="LEYENDA",
                     font=("Segoe UI", 10, "bold"),
                     text_color="#7F8C8D").pack(anchor="w", padx=15, pady=(5, 3))

        legends = [
            ("■ Masculino", "#4A90D9"),
            ("● Femenino", "#E74C8B"),
            ("◆ Otro", "#9B59B6"),
            ("▲ Embarazo", "#F39C12"),
            ("✕ Fallecido", "#7F8C8D"),
            ("— Matrimonio", "#2ECC71"),
            ("- - Unión libre", "#3498DB"),
            ("✕ Divorcio", "#E74C3C"),
            ("⚡ Conflicto", "#E74C3C"),
        ]
        for text, color in legends:
            row = ctk.CTkFrame(self.props_panel, fg_color="transparent")
            row.pack(fill="x", padx=15, pady=1)
            ctk.CTkLabel(row, text="●", text_color=color,
                         font=("Segoe UI", 8)).pack(side="left", padx=(0, 5))
            ctk.CTkLabel(row, text=text, text_color="#BDC3C7",
                         font=("Segoe UI", 9)).pack(side="left")

    def _setup_callbacks(self):
        """Configura todos los callbacks."""
        self.toolbar.editor = self.editor

        # Editor callbacks
        self.editor.on_selection_change = self._on_selection_change
        self.editor.on_status_change = self._on_status_change
        self.editor.on_editar_persona = self._editar_persona
        self.editor.on_crear_relacion = self._crear_relacion_directa

        # Toolbar callbacks
        self.toolbar.set_callback("propiedades", self._propiedades)
        self.toolbar.set_callback("limpiar", self._limpiar)
        self.toolbar.set_callback("exportar_json", self._exportar_json)
        self.toolbar.set_callback("exportar_png", self._exportar_png)
        self.toolbar.set_callback("exportar_svg", self._exportar_svg)
        self.toolbar.set_callback("exportar_pdf", self._exportar_pdf)
        self.toolbar.set_callback("importar_json", self._importar_json)

    def _actualizar_conteo(self):
        np = len(self.genograma.personas)
        nr = len(self.genograma.relaciones)
        self.lbl_count.configure(text=f"{np} personas | {nr} relaciones")
        self.lbl_title.configure(text=f"📊 {self.genograma.titulo}")

    def _on_selection_change(self, pid):
        """Callback cuando cambia la selección."""
        if pid and pid in self.genograma.personas:
            p = self.genograma.personas[pid]
            self.prop_info.configure(text=f"Persona seleccionada:")

            info_lines = [
                f"Nombre: {p.nombre or '(sin nombre)'}",
                f"Sexo: {'Masculino' if p.sexo == 'M' else 'Femenino' if p.sexo == 'F' else 'Otro'}",
                f"Estado: {p.estado}",
            ]
            if p.fecha_nacimiento:
                info_lines.append(f"Nacimiento: {p.fecha_nacimiento}")
            if p.fecha_defuncion:
                info_lines.append(f"Defunción: {p.fecha_defuncion}")
            if p.condiciones:
                info_lines.append(f"Condiciones: {p.condiciones}")
            if p.notas:
                info_lines.append(f"Notas: {p.notas}")

            self.prop_details.configure(state="normal")
            self.prop_details.delete("1.0", "end")
            self.prop_details.insert("1.0", "\n".join(info_lines))
            self.prop_details.configure(state="disabled")

            self.btn_edit.configure(state="normal")
            self.btn_del.configure(state="normal")
        else:
            self.prop_info.configure(text="Seleccione una persona\npara ver sus propiedades")
            self.prop_details.configure(state="normal")
            self.prop_details.delete("1.0", "end")
            self.prop_details.configure(state="disabled")
            self.btn_edit.configure(state="disabled")
            self.btn_del.configure(state="disabled")

        self._actualizar_conteo()

    def _on_status_change(self, msg):
        if self.status_callback:
            self.status_callback(msg)

    def _editar_persona(self, pid):
        """Edita una persona existente."""
        if pid not in self.genograma.personas:
            return
        persona = self.genograma.personas[pid]
        dialog = DialogoPersona(self, persona=persona, title="Editar Persona")
        self.wait_window(dialog)
        if dialog.resultado:
            self.genograma.editar_persona(pid,
                                           nombre=dialog.resultado.nombre,
                                           sexo=dialog.resultado.sexo,
                                           estado=dialog.resultado.estado,
                                           fecha_nacimiento=dialog.resultado.fecha_nacimiento,
                                           fecha_defuncion=dialog.resultado.fecha_defuncion,
                                           condiciones=dialog.resultado.condiciones,
                                           notas=dialog.resultado.notas)
            self.editor.redibujar()
            self._on_selection_change(pid)

    def _editar_seleccion(self):
        if self.editor.selected_id:
            self._editar_persona(self.editor.selected_id)

    def _eliminar_seleccion(self):
        if self.editor.selected_id:
            self.editor.eliminar_seleccion()
            self._on_selection_change(None)

    def _crear_relacion_directa(self, pid_a, pid_b):
        """Crea relación cuando se seleccionan dos personas en modo relación."""
        dialog = DialogoRelacion(self, personas=self.genograma.personas, title="Nueva Relación")
        # Pre-set the persons
        dialog.combo_a.set(
            self.genograma.personas[pid_a].nombre or f"({self.genograma.personas[pid_a].sexo}) {pid_a}")
        dialog.combo_b.set(
            self.genograma.personas[pid_b].nombre or f"({self.genograma.personas[pid_b].sexo}) {pid_b}")
        self.wait_window(dialog)
        if dialog.resultado:
            self.genograma.agregar_relacion(dialog.resultado)
            self.editor.redibujar()
            self._actualizar_conteo()

    def _propiedades(self):
        dialog = DialogoPropiedades(self, titulo=self.genograma.titulo, autor=self.genograma.autor)
        self.wait_window(dialog)
        if dialog.resultado:
            self.genograma.titulo = dialog.resultado['titulo']
            self.genograma.autor = dialog.resultado['autor']
            self._actualizar_conteo()

    def _limpiar(self):
        if messagebox.askyesno("Confirmar", "¿Desea limpiar todo el genograma?\nEsta acción se puede deshacer."):
            self.genograma.limpiar()
            self.editor.selected_id = None
            self.editor.redibujar()
            self._on_selection_change(None)
            self._actualizar_conteo()

    def _exportar_json(self):
        path = filedialog.asksaveasfilename(
            title="Guardar genograma como JSON",
            defaultextension=".json",
            filetypes=[("Archivos JSON", "*.json")]
        )
        if path:
            try:
                IOManager.exportar_json(self.genograma, path)
                messagebox.showinfo("Éxito", f"Genograma guardado en:\n{path}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar:\n{e}")

    def _exportar_png(self):
        if not self.genograma.personas:
            messagebox.showwarning("Aviso", "El genograma está vacío.")
            return
        path = filedialog.asksaveasfilename(
            title="Exportar como PNG",
            defaultextension=".png",
            filetypes=[("Imágenes PNG", "*.png")]
        )
        if path:
            try:
                IOManager.exportar_png(self.genograma, path)
                messagebox.showinfo("Éxito", f"Imagen exportada:\n{path}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo exportar:\n{e}")

    def _exportar_svg(self):
        if not self.genograma.personas:
            messagebox.showwarning("Aviso", "El genograma está vacío.")
            return
        path = filedialog.asksaveasfilename(
            title="Exportar como SVG",
            defaultextension=".svg",
            filetypes=[("Archivos SVG", "*.svg")]
        )
        if path:
            try:
                IOManager.exportar_svg(self.genograma, path)
                messagebox.showinfo("Éxito", f"SVG exportado:\n{path}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo exportar:\n{e}")

    def _exportar_pdf(self):
        if not self.genograma.personas:
            messagebox.showwarning("Aviso", "El genograma está vacío.")
            return
        path = filedialog.asksaveasfilename(
            title="Exportar como PDF",
            defaultextension=".pdf",
            filetypes=[("Documentos PDF", "*.pdf")]
        )
        if path:
            try:
                IOManager.exportar_pdf(self.genograma, path)
                messagebox.showinfo("Éxito", f"PDF exportado:\n{path}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo exportar:\n{e}")

    def _importar_json(self):
        path = filedialog.askopenfilename(
            title="Cargar genograma desde JSON",
            filetypes=[("Archivos JSON", "*.json")]
        )
        if path:
            try:
                self.genograma = IOManager.importar_json(path)
                self.editor.genograma = self.genograma
                self.editor.selected_id = None
                self.editor.redibujar()
                self._on_selection_change(None)
                self._actualizar_conteo()
                messagebox.showinfo("Éxito", f"Genograma cargado desde:\n{path}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar:\n{e}")
