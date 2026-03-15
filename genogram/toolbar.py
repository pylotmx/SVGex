"""
SVGex - Barra de herramientas para editor de genogramas.
"""
import customtkinter as ctk


class Toolbar(ctk.CTkFrame):
    """Barra de herramientas lateral para el editor de genogramas."""

    def __init__(self, parent, editor=None, **kwargs):
        super().__init__(parent, fg_color="#16213e", corner_radius=0, width=200, **kwargs)
        self.pack_propagate(False)
        self.editor = editor
        self.callbacks = {}

        # ── Header ──
        header = ctk.CTkLabel(self, text="🛠 Herramientas",
                               font=("Segoe UI", 14, "bold"),
                               text_color="#00E5FF")
        header.pack(pady=(12, 8), padx=10)

        sep = ctk.CTkFrame(self, fg_color="#00E5FF", height=1)
        sep.pack(fill="x", padx=15, pady=(0, 8))

        # ── Agregar Personas ──
        ctk.CTkLabel(self, text="AGREGAR PERSONA",
                     font=("Segoe UI", 10, "bold"),
                     text_color="#7F8C8D").pack(anchor="w", padx=15, pady=(5, 3))

        self._add_btn("♂  Masculino", "#4A90D9", lambda: self._set_modo("agregar_m"))
        self._add_btn("♀  Femenino", "#E74C8B", lambda: self._set_modo("agregar_f"))
        self._add_btn("◇  Otro", "#9B59B6", lambda: self._set_modo("agregar_o"))

        sep2 = ctk.CTkFrame(self, fg_color="#2C3E50", height=1)
        sep2.pack(fill="x", padx=15, pady=8)

        # ── Relaciones ──
        ctk.CTkLabel(self, text="RELACIONES",
                     font=("Segoe UI", 10, "bold"),
                     text_color="#7F8C8D").pack(anchor="w", padx=15, pady=(0, 3))

        self._add_btn("🔗  Agregar Relación", "#2ECC71", lambda: self._set_modo("relacion"))

        sep3 = ctk.CTkFrame(self, fg_color="#2C3E50", height=1)
        sep3.pack(fill="x", padx=15, pady=8)

        # ── Edición ──
        ctk.CTkLabel(self, text="EDICIÓN",
                     font=("Segoe UI", 10, "bold"),
                     text_color="#7F8C8D").pack(anchor="w", padx=15, pady=(0, 3))

        self._add_btn("🖱  Seleccionar", "#3498DB", lambda: self._set_modo("seleccionar"))
        self._add_btn("🗑  Eliminar Selección", "#E74C3C", self._eliminar)
        self._add_btn("↩  Deshacer", "#F39C12", self._deshacer)
        self._add_btn("↪  Rehacer", "#F39C12", self._rehacer)

        sep4 = ctk.CTkFrame(self, fg_color="#2C3E50", height=1)
        sep4.pack(fill="x", padx=15, pady=8)

        # ── Archivo ──
        ctk.CTkLabel(self, text="ARCHIVO",
                     font=("Segoe UI", 10, "bold"),
                     text_color="#7F8C8D").pack(anchor="w", padx=15, pady=(0, 3))

        self._add_btn("📋  Propiedades", "#1ABC9C", self._propiedades)
        self._add_btn("🧹  Limpiar Todo", "#E74C3C", self._limpiar)

        sep5 = ctk.CTkFrame(self, fg_color="#2C3E50", height=1)
        sep5.pack(fill="x", padx=15, pady=8)

        # ── Exportar ──
        ctk.CTkLabel(self, text="EXPORTAR",
                     font=("Segoe UI", 10, "bold"),
                     text_color="#7F8C8D").pack(anchor="w", padx=15, pady=(0, 3))

        self._add_btn("💾  Guardar JSON", "#27AE60", lambda: self._callback("exportar_json"))
        self._add_btn("📷  Exportar PNG", "#2980B9", lambda: self._callback("exportar_png"))
        self._add_btn("📄  Exportar SVG", "#8E44AD", lambda: self._callback("exportar_svg"))
        self._add_btn("📑  Exportar PDF", "#C0392B", lambda: self._callback("exportar_pdf"))

        sep6 = ctk.CTkFrame(self, fg_color="#2C3E50", height=1)
        sep6.pack(fill="x", padx=15, pady=8)

        # ── Importar ──
        ctk.CTkLabel(self, text="IMPORTAR",
                     font=("Segoe UI", 10, "bold"),
                     text_color="#7F8C8D").pack(anchor="w", padx=15, pady=(0, 3))

        self._add_btn("📂  Cargar JSON", "#16A085", lambda: self._callback("importar_json"))

    def _add_btn(self, text, color, command):
        """Agrega un botón a la toolbar."""
        btn = ctk.CTkButton(
            self, text=text, fg_color=color,
            hover_color=self._lighten(color),
            text_color="white", font=("Segoe UI", 11, "bold"),
            height=32, anchor="w",
            corner_radius=8,
            command=command
        )
        btn.pack(fill="x", padx=10, pady=2)
        return btn

    @staticmethod
    def _lighten(hex_color, factor=0.2):
        """Aclara un color hex."""
        hex_color = hex_color.lstrip('#')
        r, g, b = int(hex_color[:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        r = min(255, int(r + (255 - r) * factor))
        g = min(255, int(g + (255 - g) * factor))
        b = min(255, int(b + (255 - b) * factor))
        return f"#{r:02x}{g:02x}{b:02x}"

    def _set_modo(self, modo):
        if self.editor:
            self.editor.set_modo(modo)

    def _eliminar(self):
        if self.editor:
            self.editor.eliminar_seleccion()

    def _deshacer(self):
        if self.editor:
            self.editor.deshacer()

    def _rehacer(self):
        if self.editor:
            self.editor.rehacer()

    def _propiedades(self):
        self._callback("propiedades")

    def _limpiar(self):
        self._callback("limpiar")

    def _callback(self, name):
        if name in self.callbacks:
            self.callbacks[name]()

    def set_callback(self, name, func):
        self.callbacks[name] = func
