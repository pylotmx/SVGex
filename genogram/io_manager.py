"""
SVGex - Exportación e importación de genogramas.
"""
import os
import json
import io
from .models import Genograma
from .symbols import SYMBOL_SIZE, COLORS


class IOManager:
    """Gestiona import/export de genogramas."""

    @staticmethod
    def exportar_json(genograma: Genograma, filepath: str) -> str:
        """Exporta genograma a JSON."""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(genograma.to_json())
        return filepath

    @staticmethod
    def importar_json(filepath: str) -> Genograma:
        """Importa genograma desde JSON."""
        with open(filepath, 'r', encoding='utf-8') as f:
            return Genograma.from_json(f.read())

    @staticmethod
    def exportar_svg(genograma: Genograma, filepath: str) -> str:
        """Exporta genograma a SVG."""
        import svgwrite

        if not genograma.personas:
            raise ValueError("El genograma está vacío")

        # Calculate bounds
        min_x = min(p.x for p in genograma.personas.values()) - 80
        min_y = min(p.y for p in genograma.personas.values()) - 80
        max_x = max(p.x for p in genograma.personas.values()) + 80
        max_y = max(p.y for p in genograma.personas.values()) + 120

        w = max(max_x - min_x, 400)
        h = max(max_y - min_y, 300)

        dwg = svgwrite.Drawing(filepath, size=(f"{w}px", f"{h}px"),
                                viewBox=f"{min_x} {min_y} {w} {h}")

        # Background
        dwg.add(dwg.rect(insert=(min_x, min_y), size=(w, h), fill="#1a1a2e"))

        # Title
        dwg.add(dwg.text(genograma.titulo, insert=(min_x + 20, min_y + 30),
                         fill="#00E5FF", font_size="18px", font_family="Segoe UI",
                         font_weight="bold"))

        # Draw relations first (behind persons)
        for rel in genograma.relaciones.values():
            pa = genograma.personas.get(rel.persona_a_id)
            pb = genograma.personas.get(rel.persona_b_id)
            if not pa or not pb:
                continue

            color = COLORS.get(rel.tipo, COLORS['linea'])
            dash = "6,4" if rel.tipo in ('union_libre', 'conflicto') else None

            if rel.tipo == 'hijo':
                mid_y = min(pa.y, pb.y) + abs(pb.y - pa.y) / 2
                dwg.add(dwg.line((pa.x, pa.y + SYMBOL_SIZE//2), (pa.x, mid_y),
                                  stroke=COLORS['hijo'], stroke_width=2))
                dwg.add(dwg.line((pa.x, mid_y), (pb.x, mid_y),
                                  stroke=COLORS['hijo'], stroke_width=2))
                dwg.add(dwg.line((pb.x, mid_y), (pb.x, pb.y - SYMBOL_SIZE//2),
                                  stroke=COLORS['hijo'], stroke_width=2))
            else:
                line_kwargs = {'stroke': color, 'stroke_width': 2}
                if dash:
                    line_kwargs['stroke_dasharray'] = dash
                dwg.add(dwg.line((pa.x, pa.y), (pb.x, pb.y), **line_kwargs))

                if rel.tipo == 'divorcio':
                    mx, my = (pa.x + pb.x) / 2, (pa.y + pb.y) / 2
                    dwg.add(dwg.line((mx - 8, my - 8), (mx + 8, my + 8),
                                      stroke=color, stroke_width=3))
                    dwg.add(dwg.line((mx + 8, my - 8), (mx - 8, my + 8),
                                      stroke=color, stroke_width=3))

        # Draw persons
        hs = SYMBOL_SIZE // 2
        for p in genograma.personas.values():
            fill = p.color if p.color else (
                COLORS['masculino'] if p.sexo == 'M' else
                COLORS['femenino'] if p.sexo == 'F' else COLORS['otro']
            )
            if p.estado == 'fallecido':
                fill = COLORS['fallecido']

            if p.estado == 'embarazo':
                points = [(p.x, p.y - hs), (p.x + hs, p.y + hs), (p.x - hs, p.y + hs)]
                dwg.add(dwg.polygon(points, fill=COLORS['embarazo'], stroke="white", stroke_width=2))
            elif p.estado == 'aborto':
                points = [(p.x, p.y - hs), (p.x + hs, p.y + hs), (p.x - hs, p.y + hs)]
                dwg.add(dwg.polygon(points, fill=COLORS['aborto'], stroke="white", stroke_width=2))
            elif p.sexo == 'M':
                dwg.add(dwg.rect(insert=(p.x - hs, p.y - hs), size=(SYMBOL_SIZE, SYMBOL_SIZE),
                                  fill=fill, stroke="white", stroke_width=2))
            elif p.sexo == 'F':
                dwg.add(dwg.circle(center=(p.x, p.y), r=hs,
                                    fill=fill, stroke="white", stroke_width=2))
            else:
                points = [(p.x, p.y - hs), (p.x + hs, p.y), (p.x, p.y + hs), (p.x - hs, p.y)]
                dwg.add(dwg.polygon(points, fill=fill, stroke="white", stroke_width=2))

            if p.estado == 'fallecido':
                dwg.add(dwg.line((p.x - hs, p.y - hs), (p.x + hs, p.y + hs),
                                  stroke="#E74C3C", stroke_width=3))
                dwg.add(dwg.line((p.x + hs, p.y - hs), (p.x - hs, p.y + hs),
                                  stroke="#E74C3C", stroke_width=3))

            if p.nombre:
                dwg.add(dwg.text(p.nombre, insert=(p.x, p.y + hs + 16),
                                  fill="#ECF0F1", font_size="10px", font_family="Segoe UI",
                                  font_weight="bold", text_anchor="middle"))

        dwg.save()
        return filepath

    @staticmethod
    def exportar_png(genograma: Genograma, filepath: str, dpi: int = 150) -> str:
        """Exporta genograma a PNG (via SVG temporal)."""
        import tempfile
        temp_svg = filepath + ".tmp.svg"
        try:
            IOManager.exportar_svg(genograma, temp_svg)
            try:
                import cairosvg
                cairosvg.svg2png(url=temp_svg, write_to=filepath, dpi=dpi)
            except (ImportError, OSError):
                from svglib.svglib import svg2rlg
                from reportlab.graphics import renderPM
                drawing = svg2rlg(temp_svg)
                if drawing:
                    renderPM.drawToFile(drawing, filepath, fmt="PNG", dpi=dpi)
        finally:
            if os.path.exists(temp_svg):
                os.remove(temp_svg)
        return filepath

    @staticmethod
    def exportar_pdf(genograma: Genograma, filepath: str) -> str:
        """Exporta genograma a PDF (via SVG temporal)."""
        import tempfile
        temp_svg = filepath + ".tmp.svg"
        try:
            IOManager.exportar_svg(genograma, temp_svg)
            try:
                import cairosvg
                cairosvg.svg2pdf(url=temp_svg, write_to=filepath)
            except (ImportError, OSError):
                from svglib.svglib import svg2rlg
                from reportlab.graphics import renderPDF
                drawing = svg2rlg(temp_svg)
                if drawing:
                    renderPDF.drawToFile(drawing, filepath)
        finally:
            if os.path.exists(temp_svg):
                os.remove(temp_svg)
        return filepath
