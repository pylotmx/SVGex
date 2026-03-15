"""
SVGex - Simbología estándar para genogramas.
Dibuja los símbolos sobre tkinter Canvas.
"""

# Tamaños estándar
SYMBOL_SIZE = 40
HALF = SYMBOL_SIZE // 2

# Colores
COLORS = {
    'masculino': '#4A90D9',
    'femenino': '#E74C8B',
    'otro': '#9B59B6',
    'fallecido': '#7F8C8D',
    'embarazo': '#F39C12',
    'aborto': '#E74C3C',
    'seleccion': '#00E5FF',
    'matrimonio': '#2ECC71',
    'divorcio': '#E74C3C',
    'separacion': '#F39C12',
    'union_libre': '#3498DB',
    'conflicto': '#E74C3C',
    'hijo': '#95A5A6',
    'linea': '#BDC3C7',
    'texto': '#ECF0F1',
    'fondo_nombre': '#2C3E50',
}


def dibujar_masculino(canvas, x, y, size=SYMBOL_SIZE, color=None, selected=False, fallecido=False):
    """Dibuja un cuadrado (símbolo masculino)."""
    h = size // 2
    fill_color = color or COLORS['masculino']
    outline = COLORS['seleccion'] if selected else '#FFFFFF'
    width = 3 if selected else 2

    if fallecido:
        fill_color = COLORS['fallecido']

    items = []
    rect = canvas.create_rectangle(
        x - h, y - h, x + h, y + h,
        fill=fill_color, outline=outline, width=width, tags='persona'
    )
    items.append(rect)

    if fallecido:
        items.append(canvas.create_line(x - h, y - h, x + h, y + h,
                                         fill='#E74C3C', width=3, tags='persona'))
        items.append(canvas.create_line(x + h, y - h, x - h, y + h,
                                         fill='#E74C3C', width=3, tags='persona'))
    return items


def dibujar_femenino(canvas, x, y, size=SYMBOL_SIZE, color=None, selected=False, fallecido=False):
    """Dibuja un círculo (símbolo femenino)."""
    h = size // 2
    fill_color = color or COLORS['femenino']
    outline = COLORS['seleccion'] if selected else '#FFFFFF'
    width = 3 if selected else 2

    if fallecido:
        fill_color = COLORS['fallecido']

    items = []
    oval = canvas.create_oval(
        x - h, y - h, x + h, y + h,
        fill=fill_color, outline=outline, width=width, tags='persona'
    )
    items.append(oval)

    if fallecido:
        items.append(canvas.create_line(x - h, y - h, x + h, y + h,
                                         fill='#E74C3C', width=3, tags='persona'))
        items.append(canvas.create_line(x + h, y - h, x - h, y + h,
                                         fill='#E74C3C', width=3, tags='persona'))
    return items


def dibujar_otro(canvas, x, y, size=SYMBOL_SIZE, color=None, selected=False, fallecido=False):
    """Dibuja un diamante (símbolo otro/desconocido)."""
    h = size // 2
    fill_color = color or COLORS['otro']
    outline = COLORS['seleccion'] if selected else '#FFFFFF'
    width = 3 if selected else 2

    if fallecido:
        fill_color = COLORS['fallecido']

    items = []
    diamond = canvas.create_polygon(
        x, y - h,
        x + h, y,
        x, y + h,
        x - h, y,
        fill=fill_color, outline=outline, width=width, tags='persona'
    )
    items.append(diamond)

    if fallecido:
        items.append(canvas.create_line(x - h, y - h, x + h, y + h,
                                         fill='#E74C3C', width=3, tags='persona'))
        items.append(canvas.create_line(x + h, y - h, x - h, y + h,
                                         fill='#E74C3C', width=3, tags='persona'))
    return items


def dibujar_embarazo(canvas, x, y, size=SYMBOL_SIZE, color=None, selected=False):
    """Dibuja un triángulo (embarazo)."""
    h = size // 2
    fill_color = color or COLORS['embarazo']
    outline = COLORS['seleccion'] if selected else '#FFFFFF'
    width = 3 if selected else 2

    items = []
    tri = canvas.create_polygon(
        x, y - h,
        x + h, y + h,
        x - h, y + h,
        fill=fill_color, outline=outline, width=width, tags='persona'
    )
    items.append(tri)
    return items


def dibujar_aborto(canvas, x, y, size=30, color=None, selected=False):
    """Dibuja un triángulo pequeño con X (aborto)."""
    h = size // 2
    fill_color = color or COLORS['aborto']
    outline = COLORS['seleccion'] if selected else '#FFFFFF'
    width = 3 if selected else 2

    items = []
    tri = canvas.create_polygon(
        x, y - h,
        x + h, y + h,
        x - h, y + h,
        fill=fill_color, outline=outline, width=width, tags='persona'
    )
    items.append(tri)
    items.append(canvas.create_line(x - h//2, y - h//2, x + h//2, y + h//2,
                                     fill='#FFFFFF', width=2, tags='persona'))
    items.append(canvas.create_line(x + h//2, y - h//2, x - h//2, y + h//2,
                                     fill='#FFFFFF', width=2, tags='persona'))
    return items


def dibujar_nombre(canvas, x, y, nombre, size=SYMBOL_SIZE):
    """Dibuja el nombre debajo del símbolo."""
    return canvas.create_text(
        x, y + size // 2 + 15,
        text=nombre, fill=COLORS['texto'],
        font=('Segoe UI', 9, 'bold'), anchor='center', tags='nombre'
    )


def dibujar_info(canvas, x, y, info_text, size=SYMBOL_SIZE):
    """Dibuja info adicional debajo del nombre."""
    return canvas.create_text(
        x, y + size // 2 + 30,
        text=info_text, fill='#95A5A6',
        font=('Segoe UI', 7), anchor='center', tags='info'
    )


def dibujar_persona(canvas, persona, selected=False):
    """Dibuja una persona completa con símbolo, nombre e info."""
    items = []
    x, y = persona.x, persona.y
    fallecido = persona.estado == 'fallecido'
    color = persona.color if persona.color else None

    if persona.estado == 'embarazo':
        items.extend(dibujar_embarazo(canvas, x, y, color=color, selected=selected))
    elif persona.estado == 'aborto':
        items.extend(dibujar_aborto(canvas, x, y, color=color, selected=selected))
    elif persona.sexo == 'M':
        items.extend(dibujar_masculino(canvas, x, y, color=color, selected=selected, fallecido=fallecido))
    elif persona.sexo == 'F':
        items.extend(dibujar_femenino(canvas, x, y, color=color, selected=selected, fallecido=fallecido))
    else:
        items.extend(dibujar_otro(canvas, x, y, color=color, selected=selected, fallecido=fallecido))

    if persona.nombre:
        items.append(dibujar_nombre(canvas, x, y, persona.nombre))

    info_parts = []
    if persona.fecha_nacimiento:
        info_parts.append(f"n.{persona.fecha_nacimiento}")
    if persona.fecha_defuncion:
        info_parts.append(f"†{persona.fecha_defuncion}")
    if info_parts:
        items.append(dibujar_info(canvas, x, y, " | ".join(info_parts)))

    return items


# ── Líneas de relación ──

def dibujar_relacion(canvas, rel, personas):
    """Dibuja la línea de relación entre dos personas."""
    pa = personas.get(rel.persona_a_id)
    pb = personas.get(rel.persona_b_id)
    if not pa or not pb:
        return []

    items = []
    x1, y1 = pa.x, pa.y
    x2, y2 = pb.x, pb.y

    if rel.tipo == 'matrimonio':
        items.append(canvas.create_line(x1, y1, x2, y2,
                                         fill=COLORS['matrimonio'], width=2, tags='relacion'))
    elif rel.tipo == 'union_libre':
        items.append(canvas.create_line(x1, y1, x2, y2,
                                         fill=COLORS['union_libre'], width=2, dash=(6, 4), tags='relacion'))
    elif rel.tipo == 'divorcio':
        items.append(canvas.create_line(x1, y1, x2, y2,
                                         fill=COLORS['divorcio'], width=2, tags='relacion'))
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        items.append(canvas.create_line(mx - 8, my - 8, mx + 8, my + 8,
                                         fill=COLORS['divorcio'], width=3, tags='relacion'))
        items.append(canvas.create_line(mx + 8, my - 8, mx - 8, my + 8,
                                         fill=COLORS['divorcio'], width=3, tags='relacion'))
    elif rel.tipo == 'separacion':
        items.append(canvas.create_line(x1, y1, x2, y2,
                                         fill=COLORS['separacion'], width=2, tags='relacion'))
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        items.append(canvas.create_line(mx - 6, my - 8, mx + 6, my + 8,
                                         fill=COLORS['separacion'], width=3, tags='relacion'))
    elif rel.tipo == 'conflicto':
        # Zigzag line
        items.append(canvas.create_line(x1, y1, x2, y2,
                                         fill=COLORS['conflicto'], width=2, dash=(3, 3), tags='relacion'))
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        items.append(canvas.create_text(mx, my - 12, text="⚡",
                                         font=('Segoe UI', 10), fill=COLORS['conflicto'], tags='relacion'))
    elif rel.tipo == 'hijo':
        # Parent connects down, then horizontal to child
        mid_y = min(y1, y2) + abs(y2 - y1) / 2
        # Parent going down
        items.append(canvas.create_line(x1, y1 + HALF, x1, mid_y,
                                         fill=COLORS['hijo'], width=2, tags='relacion'))
        # Horizontal
        items.append(canvas.create_line(x1, mid_y, x2, mid_y,
                                         fill=COLORS['hijo'], width=2, tags='relacion'))
        # Down to child
        items.append(canvas.create_line(x2, mid_y, x2, y2 - HALF,
                                         fill=COLORS['hijo'], width=2, tags='relacion'))

    return items
