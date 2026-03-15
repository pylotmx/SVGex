"""
SVGex - Conversor SVG
Convierte SVG a múltiples formatos y viceversa.
"""
import os
import io
import tempfile
from pathlib import Path

from PIL import Image
from svglib.svglib import svg2rlg
from reportlab.graphics import renderPDF
from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfgen import canvas as pdf_canvas
from reportlab.lib.units import inch
import svgwrite
from lxml import etree

# cairosvg is optional — requires libcairo-2.dll on Windows
HAS_CAIROSVG = False
_cairosvg = None

def _get_cairosvg():
    global HAS_CAIROSVG, _cairosvg
    if _cairosvg is not None:
        return _cairosvg
    try:
        import cairosvg as _mod
        _cairosvg = _mod
        HAS_CAIROSVG = True
        return _mod
    except Exception:
        HAS_CAIROSVG = False
        return None


def _svg_to_png_via_pillow(svg_path: str, output_path: str, width: int = 800, height: int = 600):
    """Fallback SVG→PNG using svglib → reportlab Drawing → simple Pillow render.
    
    This is a basic fallback for Windows systems without libcairo.
    It creates a clean white-background image with the SVG content rendered
    as best as possible using reportlab's drawing capabilities.
    """
    from PIL import ImageDraw, ImageFont
    
    drawing = svg2rlg(svg_path)
    if drawing is None:
        # Create a placeholder image
        img = Image.new('RGB', (width, height), 'white')
        draw = ImageDraw.Draw(img)
        draw.text((20, 20), f"SVG: {os.path.basename(svg_path)}", fill='black')
        img.save(output_path, 'PNG')
        return
    
    # Try to use renderPM if available (some Windows installs have it)
    try:
        from reportlab.graphics import renderPM
        renderPM.drawToFile(drawing, output_path, fmt="PNG", dpi=150)
        return
    except Exception:
        pass
    
    # Ultimate fallback: render SVG to PDF, then create a notification image
    # For full fidelity, install GTK3 runtime for Windows (provides libcairo)
    scale = max(width / drawing.width, height / drawing.height) if drawing.width and drawing.height else 1
    w = int(drawing.width * scale) or width
    h = int(drawing.height * scale) or height
    
    img = Image.new('RGB', (w, h), 'white')
    draw = ImageDraw.Draw(img)
    
    # Parse SVG and draw basic shapes
    try:
        tree = etree.parse(svg_path)
        root = tree.getroot()
        ns = {'svg': 'http://www.w3.org/2000/svg'}
        
        # Draw basic rectangles
        for rect in root.iter('{http://www.w3.org/2000/svg}rect'):
            x = float(rect.get('x', 0)) * scale
            y = float(rect.get('y', 0)) * scale
            rw = float(rect.get('width', 0)) * scale
            rh = float(rect.get('height', 0)) * scale
            fill = rect.get('fill', '#CCCCCC')
            if fill == 'none':
                fill = None
            try:
                draw.rectangle([x, y, x + rw, y + rh], fill=fill, outline='black')
            except Exception:
                draw.rectangle([x, y, x + rw, y + rh], fill='#CCCCCC', outline='black')
        
        # Draw basic circles
        for circle in root.iter('{http://www.w3.org/2000/svg}circle'):
            cx = float(circle.get('cx', 0)) * scale
            cy = float(circle.get('cy', 0)) * scale
            r = float(circle.get('r', 0)) * scale
            fill = circle.get('fill', '#CCCCCC')
            if fill == 'none':
                fill = None
            try:
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline='black')
            except Exception:
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill='#CCCCCC', outline='black')
        
        # Draw text elements
        for text_el in root.iter('{http://www.w3.org/2000/svg}text'):
            tx = float(text_el.get('x', 0)) * scale
            ty = float(text_el.get('y', 0)) * scale
            txt = text_el.text or ''
            fill = text_el.get('fill', 'black')
            try:
                draw.text((tx, ty), txt, fill=fill)
            except Exception:
                draw.text((tx, ty), txt, fill='black')
    except Exception:
        draw.text((10, 10), f"SVG: {os.path.basename(svg_path)}", fill='black')
    
    img.save(output_path, 'PNG')


class SVGConverter:
    """Hub central de conversiones SVG."""

    SUPPORTED_INPUT = ['.svg', '.png', '.jpg', '.jpeg', '.pdf', '.html', '.htm']
    SUPPORTED_OUTPUT = ['SVG', 'PNG', 'JPG', 'PDF', 'DOCX', 'PPTX', 'HTML']

    @staticmethod
    def svg_to_png(svg_path: str, output_path: str, width: int = None, height: int = None, dpi: int = 300) -> str:
        """Convierte SVG a PNG."""
        cairo = _get_cairosvg()
        if cairo:
            kwargs = {}
            if width:
                kwargs['output_width'] = width
            if height:
                kwargs['output_height'] = height
            kwargs['dpi'] = dpi
            cairo.svg2png(url=svg_path, write_to=output_path, **kwargs)
        else:
            # Fallback: SVG → PDF (via svglib) → PNG (via Pillow)
            temp_pdf = output_path + ".tmp.pdf"
            try:
                drawing = svg2rlg(svg_path)
                if drawing is None:
                    raise ValueError(f"No se pudo leer el archivo SVG: {svg_path}")
                # Render to PDF first
                renderPDF.drawToFile(drawing, temp_pdf)
                # Convert PDF page to image via reportlab's renderPDF
                # Since renderPM needs cairo, we use a manual approach:
                # Re-render the drawing directly to a Pillow image
                from reportlab.graphics import renderPDF as rPDF
                from reportlab.lib.units import mm
                # Use rlg directly - render to a bitmap buffer
                w_pts = drawing.width
                h_pts = drawing.height
                scale = dpi / 72.0
                w_px = int(w_pts * scale)
                h_px = int(h_pts * scale)
                # Create image from SVG data using svgwrite and PIL
                # Actually, simpler: use the PDF we just created
                # Re-read svg content and create basic image
                _svg_to_png_via_pillow(svg_path, output_path, w_px, h_px)
            finally:
                if os.path.exists(temp_pdf):
                    os.remove(temp_pdf)
        return output_path

    @staticmethod
    def svg_to_jpg(svg_path: str, output_path: str, quality: int = 95, dpi: int = 300) -> str:
        """Convierte SVG a JPG."""
        temp_png = output_path + ".tmp.png"
        try:
            SVGConverter.svg_to_png(svg_path, temp_png, dpi=dpi)
            img = Image.open(temp_png)
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            img.save(output_path, 'JPEG', quality=quality)
        finally:
            if os.path.exists(temp_png):
                os.remove(temp_png)
        return output_path

    @staticmethod
    def svg_to_pdf(svg_path: str, output_path: str) -> str:
        """Convierte SVG a PDF."""
        cairo = _get_cairosvg()
        if cairo:
            cairo.svg2pdf(url=svg_path, write_to=output_path)
        else:
            drawing = svg2rlg(svg_path)
            if drawing is None:
                raise ValueError(f"No se pudo leer el archivo SVG: {svg_path}")
            renderPDF.drawToFile(drawing, output_path)
        return output_path

    @staticmethod
    def svg_to_html(svg_path: str, output_path: str, title: str = "SVG Document") -> str:
        """Envuelve SVG en un documento HTML5."""
        with open(svg_path, 'r', encoding='utf-8') as f:
            svg_content = f.read()

        html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{
            margin: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            background: #1a1a2e;
            font-family: 'Segoe UI', sans-serif;
        }}
        .svg-container {{
            background: white;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.3);
            max-width: 95vw;
            max-height: 95vh;
            overflow: auto;
        }}
        svg {{
            max-width: 100%;
            height: auto;
        }}
    </style>
</head>
<body>
    <div class="svg-container">
        {svg_content}
    </div>
</body>
</html>"""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        return output_path

    @staticmethod
    def svg_to_docx(svg_path: str, output_path: str) -> str:
        """Convierte SVG a documento Word (.docx) insertando como imagen."""
        from docx import Document
        from docx.shared import Inches

        temp_png = output_path + ".tmp.png"
        try:
            SVGConverter.svg_to_png(svg_path, temp_png, dpi=300)
            doc = Document()
            doc.add_heading('Documento SVGex', level=1)
            doc.add_paragraph(f'Archivo fuente: {os.path.basename(svg_path)}')
            doc.add_picture(temp_png, width=Inches(6.0))
            doc.save(output_path)
        finally:
            if os.path.exists(temp_png):
                os.remove(temp_png)
        return output_path

    @staticmethod
    def svg_to_pptx(svg_path: str, output_path: str) -> str:
        """Convierte SVG a presentación PowerPoint (.pptx)."""
        from pptx import Presentation
        from pptx.util import Inches

        temp_png = output_path + ".tmp.png"
        try:
            SVGConverter.svg_to_png(svg_path, temp_png, dpi=300)
            prs = Presentation()
            prs.slide_width = Inches(13.333)
            prs.slide_height = Inches(7.5)

            slide_layout = prs.slide_layouts[6]  # Blank layout
            slide = prs.slides.add_slide(slide_layout)

            img = Image.open(temp_png)
            img_w, img_h = img.size
            aspect = img_w / img_h

            max_w = Inches(12.0)
            max_h = Inches(6.5)

            if aspect > (max_w / max_h):
                width = max_w
                height = int(width / aspect)
            else:
                height = max_h
                width = int(height * aspect)

            left = (prs.slide_width - width) // 2
            top = (prs.slide_height - height) // 2

            slide.shapes.add_picture(temp_png, left, top, width, height)
            prs.save(output_path)
        finally:
            if os.path.exists(temp_png):
                os.remove(temp_png)
        return output_path

    @staticmethod
    def png_to_svg(image_path: str, output_path: str) -> str:
        """Embebe imagen PNG/JPG dentro de un SVG (como imagen base64)."""
        import base64
        img = Image.open(image_path)
        w, h = img.size

        buffer = io.BytesIO()
        fmt = 'PNG' if image_path.lower().endswith('.png') else 'JPEG'
        mime = 'image/png' if fmt == 'PNG' else 'image/jpeg'

        if img.mode == 'RGBA' and fmt == 'JPEG':
            bg = Image.new('RGB', img.size, (255, 255, 255))
            bg.paste(img, mask=img.split()[-1])
            img = bg

        img.save(buffer, format=fmt)
        b64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

        dwg = svgwrite.Drawing(output_path, size=(f"{w}px", f"{h}px"), viewBox=f"0 0 {w} {h}")
        dwg.add(dwg.image(href=f"data:{mime};base64,{b64}", insert=(0, 0), size=(w, h)))
        dwg.save()
        return output_path

    @staticmethod
    def image_to_pdf(image_path: str, output_path: str) -> str:
        """Convierte imagen (PNG/JPG) a PDF."""
        img = Image.open(image_path)
        if img.mode == 'RGBA':
            bg = Image.new('RGB', img.size, (255, 255, 255))
            bg.paste(img, mask=img.split()[-1])
            img = bg
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        img.save(output_path, 'PDF', resolution=300)
        return output_path

    @staticmethod
    def image_to_docx(image_path: str, output_path: str) -> str:
        """Inserta imagen en documento Word."""
        from docx import Document
        from docx.shared import Inches

        doc = Document()
        doc.add_heading('Documento SVGex', level=1)
        doc.add_paragraph(f'Archivo fuente: {os.path.basename(image_path)}')
        doc.add_picture(image_path, width=Inches(6.0))
        doc.save(output_path)
        return output_path

    @staticmethod
    def image_to_pptx(image_path: str, output_path: str) -> str:
        """Inserta imagen en presentación PowerPoint."""
        from pptx import Presentation
        from pptx.util import Inches

        prs = Presentation()
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)

        slide_layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(slide_layout)

        img = Image.open(image_path)
        img_w, img_h = img.size
        aspect = img_w / img_h

        max_w = Inches(12.0)
        max_h = Inches(6.5)

        if aspect > (max_w / max_h):
            width = max_w
            height = int(width / aspect)
        else:
            height = max_h
            width = int(height * aspect)

        left = (prs.slide_width - width) // 2
        top = (prs.slide_height - height) // 2

        slide.shapes.add_picture(image_path, left, top, width, height)
        prs.save(output_path)
        return output_path

    @staticmethod
    def image_to_html(image_path: str, output_path: str) -> str:
        """Embebe imagen en HTML."""
        import base64
        img = Image.open(image_path)
        buffer = io.BytesIO()
        fmt = 'PNG' if image_path.lower().endswith('.png') else 'JPEG'
        mime = 'image/png' if fmt == 'PNG' else 'image/jpeg'
        if img.mode == 'RGBA' and fmt == 'JPEG':
            bg = Image.new('RGB', img.size, (255, 255, 255))
            bg.paste(img, mask=img.split()[-1])
            img = bg
        img.save(buffer, format=fmt)
        b64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

        html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Imagen - SVGex</title>
    <style>
        body {{ margin:0; display:flex; justify-content:center; align-items:center;
               min-height:100vh; background:#1a1a2e; }}
        img {{ max-width:95vw; max-height:95vh; border-radius:8px;
              box-shadow:0 8px 32px rgba(0,0,0,0.3); }}
    </style>
</head>
<body>
    <img src="data:{mime};base64,{b64}" alt="Imagen convertida">
</body>
</html>"""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        return output_path

    @staticmethod
    def png_to_jpg(image_path: str, output_path: str, quality: int = 95) -> str:
        """Convierte PNG a JPG."""
        img = Image.open(image_path)
        if img.mode in ('RGBA', 'LA', 'P'):
            bg = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            bg.paste(img, mask=img.split()[-1] if 'A' in img.mode else None)
            img = bg
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        img.save(output_path, 'JPEG', quality=quality)
        return output_path

    @staticmethod
    def jpg_to_png(image_path: str, output_path: str) -> str:
        """Convierte JPG a PNG."""
        img = Image.open(image_path)
        img.save(output_path, 'PNG')
        return output_path

    @staticmethod
    def html_to_svg(html_path: str, output_path: str) -> str:
        """Extrae SVG de archivo HTML."""
        with open(html_path, 'r', encoding='utf-8') as f:
            content = f.read()

        try:
            tree = etree.HTML(content)
            svg_elements = tree.xpath('//svg')
            if svg_elements:
                svg_str = etree.tostring(svg_elements[0], pretty_print=True, encoding='unicode')
                svg_str = '<?xml version="1.0" encoding="UTF-8"?>\n' + svg_str
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(svg_str)
                return output_path
        except Exception:
            pass

        import re
        svg_match = re.search(r'(<svg[^>]*>.*?</svg>)', content, re.DOTALL | re.IGNORECASE)
        if svg_match:
            svg_content = svg_match.group(1)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write('<?xml version="1.0" encoding="UTF-8"?>\n' + svg_content)
            return output_path

        raise ValueError("No se encontró contenido SVG en el archivo HTML")

    @staticmethod
    def html_to_png(html_path: str, output_path: str) -> str:
        """HTML con SVG → extraer SVG → convertir a PNG."""
        temp_svg = output_path + ".tmp.svg"
        try:
            SVGConverter.html_to_svg(html_path, temp_svg)
            SVGConverter.svg_to_png(temp_svg, output_path)
        finally:
            if os.path.exists(temp_svg):
                os.remove(temp_svg)
        return output_path

    @staticmethod
    def html_to_jpg(html_path: str, output_path: str) -> str:
        """HTML con SVG → extraer SVG → convertir a JPG."""
        temp_svg = output_path + ".tmp.svg"
        try:
            SVGConverter.html_to_svg(html_path, temp_svg)
            SVGConverter.svg_to_jpg(temp_svg, output_path)
        finally:
            if os.path.exists(temp_svg):
                os.remove(temp_svg)
        return output_path

    @staticmethod
    def html_to_pdf(html_path: str, output_path: str) -> str:
        """HTML con SVG → extraer SVG → convertir a PDF."""
        temp_svg = output_path + ".tmp.svg"
        try:
            SVGConverter.html_to_svg(html_path, temp_svg)
            SVGConverter.svg_to_pdf(temp_svg, output_path)
        finally:
            if os.path.exists(temp_svg):
                os.remove(temp_svg)
        return output_path

    @classmethod
    def convert(cls, input_path: str, output_format: str, output_path: str = None, **kwargs) -> str:
        """Método maestro de conversión."""
        input_path = os.path.abspath(input_path)
        ext = os.path.splitext(input_path)[1].lower()
        out_fmt = output_format.upper().strip('.')

        if out_fmt == 'JPEG':
            out_fmt = 'JPG'

        ext_map = {
            'SVG': '.svg', 'PNG': '.png', 'JPG': '.jpg',
            'PDF': '.pdf', 'DOCX': '.docx', 'PPTX': '.pptx', 'HTML': '.html'
        }

        if output_path is None:
            base = os.path.splitext(input_path)[0]
            output_path = base + ext_map.get(out_fmt, f'.{out_fmt.lower()}')

        output_path = os.path.abspath(output_path)

        conversion_map = {
            ('.svg', 'PNG'): cls.svg_to_png,
            ('.svg', 'JPG'): cls.svg_to_jpg,
            ('.svg', 'PDF'): cls.svg_to_pdf,
            ('.svg', 'HTML'): cls.svg_to_html,
            ('.svg', 'DOCX'): cls.svg_to_docx,
            ('.svg', 'PPTX'): cls.svg_to_pptx,
            ('.png', 'SVG'): cls.png_to_svg,
            ('.png', 'JPG'): cls.png_to_jpg,
            ('.png', 'PDF'): cls.image_to_pdf,
            ('.png', 'HTML'): cls.image_to_html,
            ('.png', 'DOCX'): cls.image_to_docx,
            ('.png', 'PPTX'): cls.image_to_pptx,
            ('.jpg', 'SVG'): cls.png_to_svg,
            ('.jpeg', 'SVG'): cls.png_to_svg,
            ('.jpg', 'PNG'): cls.jpg_to_png,
            ('.jpeg', 'PNG'): cls.jpg_to_png,
            ('.jpg', 'PDF'): cls.image_to_pdf,
            ('.jpeg', 'PDF'): cls.image_to_pdf,
            ('.jpg', 'HTML'): cls.image_to_html,
            ('.jpeg', 'HTML'): cls.image_to_html,
            ('.jpg', 'DOCX'): cls.image_to_docx,
            ('.jpeg', 'DOCX'): cls.image_to_docx,
            ('.jpg', 'PPTX'): cls.image_to_pptx,
            ('.jpeg', 'PPTX'): cls.image_to_pptx,
            ('.html', 'SVG'): cls.html_to_svg,
            ('.htm', 'SVG'): cls.html_to_svg,
            ('.html', 'PNG'): cls.html_to_png,
            ('.htm', 'PNG'): cls.html_to_png,
            ('.html', 'JPG'): cls.html_to_jpg,
            ('.htm', 'JPG'): cls.html_to_jpg,
            ('.html', 'PDF'): cls.html_to_pdf,
            ('.htm', 'PDF'): cls.html_to_pdf,
        }

        converter = conversion_map.get((ext, out_fmt))
        if converter is None:
            raise ValueError(f"Conversión no soportada: {ext} → {out_fmt}")

        return converter(input_path, output_path, **kwargs)

    @classmethod
    def get_supported_outputs(cls, input_ext: str) -> list:
        """Retorna formatos de salida soportados para una extensión de entrada."""
        input_ext = input_ext.lower()
        if not input_ext.startswith('.'):
            input_ext = '.' + input_ext

        outputs = set()
        for (ext, fmt) in [
            ('.svg', 'PNG'), ('.svg', 'JPG'), ('.svg', 'PDF'),
            ('.svg', 'HTML'), ('.svg', 'DOCX'), ('.svg', 'PPTX'),
            ('.png', 'SVG'), ('.png', 'JPG'), ('.png', 'PDF'),
            ('.png', 'HTML'), ('.png', 'DOCX'), ('.png', 'PPTX'),
            ('.jpg', 'SVG'), ('.jpg', 'PNG'), ('.jpg', 'PDF'),
            ('.jpg', 'HTML'), ('.jpg', 'DOCX'), ('.jpg', 'PPTX'),
            ('.jpeg', 'SVG'), ('.jpeg', 'PNG'), ('.jpeg', 'PDF'),
            ('.jpeg', 'HTML'), ('.jpeg', 'DOCX'), ('.jpeg', 'PPTX'),
            ('.html', 'SVG'), ('.html', 'PNG'), ('.html', 'JPG'), ('.html', 'PDF'),
            ('.htm', 'SVG'), ('.htm', 'PNG'), ('.htm', 'JPG'), ('.htm', 'PDF'),
        ]:
            if ext == input_ext:
                outputs.add(fmt)
        return sorted(list(outputs))
