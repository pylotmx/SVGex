"""
SVGex - Diálogos modales para el editor de genogramas.
"""
import customtkinter as ctk
from .models import Persona, Relacion


class DialogoPersona(ctk.CTkToplevel):
    """Diálogo para agregar/editar una persona."""

    def __init__(self, parent, persona: Persona = None, title="Agregar Persona"):
        super().__init__(parent)
        self.title(title)
        self.geometry("420x620")
        self.resizable(False, False)
        self.configure(fg_color="#1a1a2e")
        self.resultado = None
        self.grab_set()

        self.persona = persona or Persona()

        # ── Header ──
        header = ctk.CTkLabel(self, text="👤 " + title, font=("Segoe UI", 18, "bold"),
                               text_color="#00E5FF")
        header.pack(pady=(15, 10))

        # ── Form Frame ──
        form = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=12)
        form.pack(fill="x", padx=20, pady=5)

        # Nombre
        ctk.CTkLabel(form, text="Nombre:", text_color="#BDC3C7",
                     font=("Segoe UI", 12)).pack(anchor="w", padx=15, pady=(10, 0))
        self.entry_nombre = ctk.CTkEntry(form, placeholder_text="Nombre completo",
                                          fg_color="#0f3460", border_color="#00E5FF",
                                          text_color="white", width=350)
        self.entry_nombre.pack(padx=15, pady=(3, 5))
        self.entry_nombre.insert(0, self.persona.nombre)

        # Sexo
        ctk.CTkLabel(form, text="Sexo:", text_color="#BDC3C7",
                     font=("Segoe UI", 12)).pack(anchor="w", padx=15, pady=(5, 0))
        self.var_sexo = ctk.StringVar(value=self.persona.sexo)
        sexo_frame = ctk.CTkFrame(form, fg_color="transparent")
        sexo_frame.pack(fill="x", padx=15, pady=(3, 5))
        for text, val in [("♂ Masculino", "M"), ("♀ Femenino", "F"), ("◇ Otro", "O")]:
            ctk.CTkRadioButton(sexo_frame, text=text, variable=self.var_sexo, value=val,
                               fg_color="#00E5FF", hover_color="#0f3460",
                               text_color="white").pack(side="left", padx=8)

        # Estado
        ctk.CTkLabel(form, text="Estado:", text_color="#BDC3C7",
                     font=("Segoe UI", 12)).pack(anchor="w", padx=15, pady=(5, 0))
        self.combo_estado = ctk.CTkComboBox(form,
            values=["vivo", "fallecido", "embarazo", "aborto"],
            fg_color="#0f3460", border_color="#00E5FF", button_color="#00E5FF",
            dropdown_fg_color="#16213e", text_color="white", width=350)
        self.combo_estado.pack(padx=15, pady=(3, 5))
        self.combo_estado.set(self.persona.estado)

        # Fechas
        fechas_frame = ctk.CTkFrame(form, fg_color="transparent")
        fechas_frame.pack(fill="x", padx=15, pady=(5, 5))

        f_left = ctk.CTkFrame(fechas_frame, fg_color="transparent")
        f_left.pack(side="left", expand=True, fill="x", padx=(0, 5))
        ctk.CTkLabel(f_left, text="Nacimiento:", text_color="#BDC3C7",
                     font=("Segoe UI", 11)).pack(anchor="w")
        self.entry_nac = ctk.CTkEntry(f_left, placeholder_text="YYYY-MM-DD",
                                       fg_color="#0f3460", border_color="#00E5FF",
                                       text_color="white")
        self.entry_nac.pack(fill="x")
        self.entry_nac.insert(0, self.persona.fecha_nacimiento)

        f_right = ctk.CTkFrame(fechas_frame, fg_color="transparent")
        f_right.pack(side="left", expand=True, fill="x", padx=(5, 0))
        ctk.CTkLabel(f_right, text="Defunción:", text_color="#BDC3C7",
                     font=("Segoe UI", 11)).pack(anchor="w")
        self.entry_def = ctk.CTkEntry(f_right, placeholder_text="YYYY-MM-DD",
                                       fg_color="#0f3460", border_color="#00E5FF",
                                       text_color="white")
        self.entry_def.pack(fill="x")
        self.entry_def.insert(0, self.persona.fecha_defuncion)

        # Condiciones médicas
        ctk.CTkLabel(form, text="Condiciones médicas:", text_color="#BDC3C7",
                     font=("Segoe UI", 12)).pack(anchor="w", padx=15, pady=(5, 0))
        self.entry_cond = ctk.CTkEntry(form, placeholder_text="Ej: diabetes, hipertensión...",
                                        fg_color="#0f3460", border_color="#00E5FF",
                                        text_color="white", width=350)
        self.entry_cond.pack(padx=15, pady=(3, 5))
        self.entry_cond.insert(0, self.persona.condiciones)

        # Notas
        ctk.CTkLabel(form, text="Notas:", text_color="#BDC3C7",
                     font=("Segoe UI", 12)).pack(anchor="w", padx=15, pady=(5, 0))
        self.text_notas = ctk.CTkTextbox(form, fg_color="#0f3460", border_color="#00E5FF",
                                          text_color="white", height=60, width=350)
        self.text_notas.pack(padx=15, pady=(3, 10))
        self.text_notas.insert("1.0", self.persona.notas)

        # ── Buttons ──
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=15)

        ctk.CTkButton(btn_frame, text="✓ Guardar", fg_color="#00E5FF",
                      hover_color="#00B8D4", text_color="#1a1a2e",
                      font=("Segoe UI", 13, "bold"), height=38,
                      command=self._guardar).pack(side="left", expand=True, fill="x", padx=(0, 5))

        ctk.CTkButton(btn_frame, text="✕ Cancelar", fg_color="#E74C3C",
                      hover_color="#C0392B", text_color="white",
                      font=("Segoe UI", 13, "bold"), height=38,
                      command=self.destroy).pack(side="left", expand=True, fill="x", padx=(5, 0))

        self.entry_nombre.focus_set()
        self.bind('<Return>', lambda e: self._guardar())
        self.bind('<Escape>', lambda e: self.destroy())

    def _guardar(self):
        self.persona.nombre = self.entry_nombre.get().strip()
        self.persona.sexo = self.var_sexo.get()
        self.persona.estado = self.combo_estado.get()
        self.persona.fecha_nacimiento = self.entry_nac.get().strip()
        self.persona.fecha_defuncion = self.entry_def.get().strip()
        self.persona.condiciones = self.entry_cond.get().strip()
        self.persona.notas = self.text_notas.get("1.0", "end-1c").strip()
        self.resultado = self.persona
        self.destroy()


class DialogoRelacion(ctk.CTkToplevel):
    """Diálogo para agregar/editar una relación."""

    TIPOS = {
        "💍 Matrimonio": "matrimonio",
        "💔 Divorcio": "divorcio",
        "⚠ Separación": "separacion",
        "🤝 Unión libre": "union_libre",
        "⚡ Conflicto": "conflicto",
        "👶 Padre/Madre → Hijo/a": "hijo",
    }

    def __init__(self, parent, personas: dict, relacion: Relacion = None, title="Agregar Relación"):
        super().__init__(parent)
        self.title(title)
        self.geometry("420x380")
        self.resizable(False, False)
        self.configure(fg_color="#1a1a2e")
        self.resultado = None
        self.grab_set()

        self.relacion = relacion or Relacion()
        self.personas_dict = personas
        nombres = {pid: p.nombre or f"({p.sexo}) {pid}" for pid, p in personas.items()}

        header = ctk.CTkLabel(self, text="🔗 " + title, font=("Segoe UI", 18, "bold"),
                               text_color="#00E5FF")
        header.pack(pady=(15, 10))

        form = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=12)
        form.pack(fill="x", padx=20, pady=5)

        # Tipo
        ctk.CTkLabel(form, text="Tipo de relación:", text_color="#BDC3C7",
                     font=("Segoe UI", 12)).pack(anchor="w", padx=15, pady=(10, 0))
        tipo_labels = list(self.TIPOS.keys())
        current_label = tipo_labels[0]
        for label, val in self.TIPOS.items():
            if val == self.relacion.tipo:
                current_label = label
                break
        self.combo_tipo = ctk.CTkComboBox(form, values=tipo_labels,
                                           fg_color="#0f3460", border_color="#00E5FF",
                                           button_color="#00E5FF",
                                           dropdown_fg_color="#16213e",
                                           text_color="white", width=350)
        self.combo_tipo.pack(padx=15, pady=(3, 5))
        self.combo_tipo.set(current_label)

        # Persona A
        persona_names = list(nombres.values())
        persona_ids = list(nombres.keys())
        self.pid_map = dict(zip(persona_names, persona_ids))

        ctk.CTkLabel(form, text="Persona A:", text_color="#BDC3C7",
                     font=("Segoe UI", 12)).pack(anchor="w", padx=15, pady=(5, 0))
        self.combo_a = ctk.CTkComboBox(form, values=persona_names,
                                        fg_color="#0f3460", border_color="#00E5FF",
                                        button_color="#00E5FF",
                                        dropdown_fg_color="#16213e",
                                        text_color="white", width=350)
        self.combo_a.pack(padx=15, pady=(3, 5))
        if self.relacion.persona_a_id in nombres:
            self.combo_a.set(nombres[self.relacion.persona_a_id])

        # Persona B
        ctk.CTkLabel(form, text="Persona B:", text_color="#BDC3C7",
                     font=("Segoe UI", 12)).pack(anchor="w", padx=15, pady=(5, 0))
        self.combo_b = ctk.CTkComboBox(form, values=persona_names,
                                        fg_color="#0f3460", border_color="#00E5FF",
                                        button_color="#00E5FF",
                                        dropdown_fg_color="#16213e",
                                        text_color="white", width=350)
        self.combo_b.pack(padx=15, pady=(3, 10))
        if self.relacion.persona_b_id in nombres:
            self.combo_b.set(nombres[self.relacion.persona_b_id])

        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=15)

        ctk.CTkButton(btn_frame, text="✓ Guardar", fg_color="#00E5FF",
                      hover_color="#00B8D4", text_color="#1a1a2e",
                      font=("Segoe UI", 13, "bold"), height=38,
                      command=self._guardar).pack(side="left", expand=True, fill="x", padx=(0, 5))

        ctk.CTkButton(btn_frame, text="✕ Cancelar", fg_color="#E74C3C",
                      hover_color="#C0392B", text_color="white",
                      font=("Segoe UI", 13, "bold"), height=38,
                      command=self.destroy).pack(side="left", expand=True, fill="x", padx=(5, 0))

        self.bind('<Return>', lambda e: self._guardar())
        self.bind('<Escape>', lambda e: self.destroy())

    def _guardar(self):
        tipo_label = self.combo_tipo.get()
        self.relacion.tipo = self.TIPOS.get(tipo_label, "matrimonio")

        name_a = self.combo_a.get()
        name_b = self.combo_b.get()
        self.relacion.persona_a_id = self.pid_map.get(name_a, "")
        self.relacion.persona_b_id = self.pid_map.get(name_b, "")

        if not self.relacion.persona_a_id or not self.relacion.persona_b_id:
            return
        if self.relacion.persona_a_id == self.relacion.persona_b_id:
            return

        self.resultado = self.relacion
        self.destroy()


class DialogoPropiedades(ctk.CTkToplevel):
    """Diálogo para propiedades del genograma."""

    def __init__(self, parent, titulo="", autor=""):
        super().__init__(parent)
        self.title("Propiedades del Genograma")
        self.geometry("400x250")
        self.resizable(False, False)
        self.configure(fg_color="#1a1a2e")
        self.resultado = None
        self.grab_set()

        header = ctk.CTkLabel(self, text="📋 Propiedades", font=("Segoe UI", 18, "bold"),
                               text_color="#00E5FF")
        header.pack(pady=(15, 10))

        form = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=12)
        form.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(form, text="Título:", text_color="#BDC3C7",
                     font=("Segoe UI", 12)).pack(anchor="w", padx=15, pady=(10, 0))
        self.entry_titulo = ctk.CTkEntry(form, placeholder_text="Título del genograma",
                                          fg_color="#0f3460", border_color="#00E5FF",
                                          text_color="white", width=340)
        self.entry_titulo.pack(padx=15, pady=(3, 5))
        self.entry_titulo.insert(0, titulo)

        ctk.CTkLabel(form, text="Autor:", text_color="#BDC3C7",
                     font=("Segoe UI", 12)).pack(anchor="w", padx=15, pady=(5, 0))
        self.entry_autor = ctk.CTkEntry(form, placeholder_text="Nombre del autor",
                                         fg_color="#0f3460", border_color="#00E5FF",
                                         text_color="white", width=340)
        self.entry_autor.pack(padx=15, pady=(3, 10))
        self.entry_autor.insert(0, autor)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=15)

        ctk.CTkButton(btn_frame, text="✓ Guardar", fg_color="#00E5FF",
                      hover_color="#00B8D4", text_color="#1a1a2e",
                      font=("Segoe UI", 13, "bold"), height=38,
                      command=self._guardar).pack(side="left", expand=True, fill="x", padx=(0, 5))

        ctk.CTkButton(btn_frame, text="✕ Cancelar", fg_color="#E74C3C",
                      hover_color="#C0392B", text_color="white",
                      font=("Segoe UI", 13, "bold"), height=38,
                      command=self.destroy).pack(side="left", expand=True, fill="x", padx=(5, 0))

    def _guardar(self):
        self.resultado = {
            'titulo': self.entry_titulo.get().strip(),
            'autor': self.entry_autor.get().strip()
        }
        self.destroy()
