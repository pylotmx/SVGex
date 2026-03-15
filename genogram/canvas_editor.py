"""
SVGex - Editor de canvas interactivo para genogramas.
"""
import tkinter as tk
from .models import Persona, Relacion, Genograma
from .symbols import dibujar_persona, dibujar_relacion, SYMBOL_SIZE, COLORS


class CanvasEditor:
    """Editor visual de genogramas sobre tkinter Canvas."""

    def __init__(self, parent_frame, genograma: Genograma = None):
        self.genograma = genograma or Genograma()
        self.selected_id = None
        self.drag_data = None
        self.zoom_level = 1.0
        self.pan_offset = [0, 0]
        self.modo = "seleccionar"  # seleccionar, agregar_m, agregar_f, agregar_o, relacion
        self.relacion_origen = None
        self.canvas_items = {}
        self.on_selection_change = None
        self.on_status_change = None

        # Canvas
        self.canvas = tk.Canvas(
            parent_frame,
            bg="#0f0f23",
            highlightthickness=0,
            cursor="arrow"
        )
        self.canvas.pack(fill="both", expand=True)

        # Grid pattern
        self._dibujar_grid()

        # Bindings
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Double-Button-1>", self._on_double_click)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.canvas.bind("<MouseWheel>", self._on_scroll)
        self.canvas.bind("<Configure>", lambda e: self._dibujar_grid())

        # Middle mouse button pan
        self.canvas.bind("<Button-2>", self._on_pan_start)
        self.canvas.bind("<B2-Motion>", self._on_pan_move)

    def _dibujar_grid(self):
        """Dibuja un grid de fondo."""
        self.canvas.delete("grid")
        w = self.canvas.winfo_width() or 800
        h = self.canvas.winfo_height() or 600
        step = int(40 * self.zoom_level)
        if step < 10:
            step = 10

        for x in range(0, w + step, step):
            self.canvas.create_line(x, 0, x, h, fill="#1a1a3e", tags="grid")
        for y in range(0, h + step, step):
            self.canvas.create_line(0, y, w, y, fill="#1a1a3e", tags="grid")
        self.canvas.tag_lower("grid")

    def redibujar(self):
        """Redibuja todo el genograma."""
        self.canvas.delete("persona")
        self.canvas.delete("nombre")
        self.canvas.delete("info")
        self.canvas.delete("relacion")
        self.canvas_items.clear()

        # Draw relations first
        for rel in self.genograma.relaciones.values():
            items = dibujar_relacion(self.canvas, rel, self.genograma.personas)
            self.canvas_items[rel.id] = items

        # Draw persons
        for p in self.genograma.personas.values():
            is_selected = (p.id == self.selected_id)
            items = dibujar_persona(self.canvas, p, selected=is_selected)
            self.canvas_items[p.id] = items

        self._dibujar_grid()

    def _find_persona_at(self, x, y) -> str | None:
        """Encuentra la persona en las coordenadas dadas."""
        hs = SYMBOL_SIZE // 2 + 5
        for pid, p in self.genograma.personas.items():
            if abs(x - p.x) <= hs and abs(y - p.y) <= hs:
                return pid
        return None

    def _on_click(self, event):
        """Maneja clic izquierdo."""
        x, y = self.canvas.canvasx(event.x), self.canvas.canvasy(event.y)
        pid = self._find_persona_at(x, y)

        if self.modo == "seleccionar":
            self.selected_id = pid
            if pid:
                self.drag_data = {'pid': pid, 'start_x': x, 'start_y': y}
            self.redibujar()
            if self.on_selection_change:
                self.on_selection_change(pid)

        elif self.modo in ("agregar_m", "agregar_f", "agregar_o"):
            sexo_map = {"agregar_m": "M", "agregar_f": "F", "agregar_o": "O"}
            persona = Persona(sexo=sexo_map[self.modo], x=x, y=y, nombre="")
            self.genograma.agregar_persona(persona)
            self.selected_id = persona.id
            self.redibujar()
            self.modo = "seleccionar"
            if self.on_status_change:
                self.on_status_change("Persona agregada. Doble clic para editar.")
            if self.on_selection_change:
                self.on_selection_change(persona.id)

        elif self.modo == "relacion":
            if pid:
                if self.relacion_origen is None:
                    self.relacion_origen = pid
                    if self.on_status_change:
                        self.on_status_change("Seleccione la segunda persona...")
                else:
                    if pid != self.relacion_origen:
                        # Will be handled by the toolbar/tab callback
                        if hasattr(self, 'on_crear_relacion') and self.on_crear_relacion:
                            self.on_crear_relacion(self.relacion_origen, pid)
                    self.relacion_origen = None
                    self.modo = "seleccionar"

    def _on_double_click(self, event):
        """Maneja doble clic para editar."""
        x, y = self.canvas.canvasx(event.x), self.canvas.canvasy(event.y)
        pid = self._find_persona_at(x, y)
        if pid and hasattr(self, 'on_editar_persona') and self.on_editar_persona:
            self.on_editar_persona(pid)

    def _on_drag(self, event):
        """Maneja arrastrar persona."""
        if self.drag_data and self.modo == "seleccionar":
            pid = self.drag_data['pid']
            x, y = self.canvas.canvasx(event.x), self.canvas.canvasy(event.y)
            if pid in self.genograma.personas:
                p = self.genograma.personas[pid]
                p.x = x
                p.y = y
                self.redibujar()

    def _on_release(self, event):
        """Maneja soltar botón."""
        if self.drag_data:
            pid = self.drag_data['pid']
            if pid in self.genograma.personas:
                self.genograma._guardar_estado()
            self.drag_data = None

    def _on_right_click(self, event):
        """Menú contextual en clic derecho."""
        x, y = self.canvas.canvasx(event.x), self.canvas.canvasy(event.y)
        pid = self._find_persona_at(x, y)

        menu = tk.Menu(self.canvas, tearoff=0, bg="#16213e", fg="white",
                       activebackground="#00E5FF", activeforeground="#1a1a2e",
                       font=("Segoe UI", 10))

        if pid:
            p = self.genograma.personas[pid]
            menu.add_command(label=f"✏️ Editar: {p.nombre or p.id}",
                           command=lambda: self._editar_desde_menu(pid))
            menu.add_command(label="🗑️ Eliminar persona",
                           command=lambda: self._eliminar_persona(pid))
            menu.add_separator()

        menu.add_command(label="♂ Agregar Masculino",
                        command=lambda: self._agregar_rapido(x, y, "M"))
        menu.add_command(label="♀ Agregar Femenino",
                        command=lambda: self._agregar_rapido(x, y, "F"))
        menu.add_command(label="◇ Agregar Otro",
                        command=lambda: self._agregar_rapido(x, y, "O"))

        menu.tk_popup(event.x_root, event.y_root)

    def _agregar_rapido(self, x, y, sexo):
        """Agrega persona rápidamente en posición."""
        persona = Persona(sexo=sexo, x=x, y=y)
        self.genograma.agregar_persona(persona)
        self.selected_id = persona.id
        self.redibujar()
        if self.on_selection_change:
            self.on_selection_change(persona.id)

    def _editar_desde_menu(self, pid):
        if hasattr(self, 'on_editar_persona') and self.on_editar_persona:
            self.on_editar_persona(pid)

    def _eliminar_persona(self, pid):
        self.genograma.eliminar_persona(pid)
        self.selected_id = None
        self.redibujar()
        if self.on_selection_change:
            self.on_selection_change(None)
        if self.on_status_change:
            self.on_status_change("Persona eliminada.")

    def _on_scroll(self, event):
        """Zoom con rueda del ratón."""
        if event.delta > 0:
            self.zoom_level = min(3.0, self.zoom_level * 1.1)
        else:
            self.zoom_level = max(0.3, self.zoom_level / 1.1)
        self._dibujar_grid()

    def _on_pan_start(self, event):
        """Inicio de pan con botón medio."""
        self.pan_start = (event.x, event.y)

    def _on_pan_move(self, event):
        """Pan con botón medio."""
        if hasattr(self, 'pan_start'):
            dx = event.x - self.pan_start[0]
            dy = event.y - self.pan_start[1]
            self.canvas.scan_mark(self.pan_start[0], self.pan_start[1])
            self.canvas.scan_dragto(event.x, event.y, gain=1)
            self.pan_start = (event.x, event.y)

    def set_modo(self, modo: str):
        """Cambia el modo del editor."""
        self.modo = modo
        self.relacion_origen = None
        cursor_map = {
            'seleccionar': 'arrow',
            'agregar_m': 'crosshair',
            'agregar_f': 'crosshair',
            'agregar_o': 'crosshair',
            'relacion': 'hand2'
        }
        self.canvas.config(cursor=cursor_map.get(modo, 'arrow'))
        if self.on_status_change:
            msg_map = {
                'seleccionar': 'Modo selección. Clic para seleccionar, doble clic para editar.',
                'agregar_m': 'Clic en el canvas para colocar persona masculina.',
                'agregar_f': 'Clic en el canvas para colocar persona femenina.',
                'agregar_o': 'Clic en el canvas para colocar persona (otro).',
                'relacion': 'Seleccione la primera persona para la relación...'
            }
            self.on_status_change(msg_map.get(modo, ''))

    def deshacer(self):
        if self.genograma.deshacer():
            self.selected_id = None
            self.redibujar()

    def rehacer(self):
        if self.genograma.rehacer():
            self.selected_id = None
            self.redibujar()

    def eliminar_seleccion(self):
        if self.selected_id:
            if self.selected_id in self.genograma.personas:
                self.genograma.eliminar_persona(self.selected_id)
            elif self.selected_id in self.genograma.relaciones:
                self.genograma.eliminar_relacion(self.selected_id)
            self.selected_id = None
            self.redibujar()
