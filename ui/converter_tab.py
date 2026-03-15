"""
SVGex - Pestaña de conversión de formatos.
"""
import os
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox
from converters.svg_converter import SVGConverter


class ConverterTab(ctk.CTkFrame):
    """Pestaña principal de conversión de formatos."""

    FORMAT_MAP = {
        "SVG (.svg)": "SVG",
        "PNG (.png)": "PNG",
        "JPG (.jpg)": "JPG",
        "PDF (.pdf)": "PDF",
        "Word (.docx)": "DOCX",
        "PowerPoint (.pptx)": "PPTX",
        "HTML (.html)": "HTML",
    }

    FILETYPES = [
        ("Archivos SVG", "*.svg"),
        ("Imágenes PNG", "*.png"),
        ("Imágenes JPG", "*.jpg;*.jpeg"),
        ("Documentos PDF", "*.pdf"),
        ("Archivos HTML", "*.html;*.htm"),
        ("Todos los archivos", "*.*"),
    ]

    def __init__(self, parent, status_callback=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.status_callback = status_callback
        self.historial = []

        self._build_ui()

    def _build_ui(self):
        # ── Main container ──
        main = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=16)
        main.pack(fill="both", expand=True, padx=20, pady=20)

        # ── Header ──
        header_frame = ctk.CTkFrame(main, fg_color="transparent")
        header_frame.pack(fill="x", padx=25, pady=(20, 5))

        ctk.CTkLabel(header_frame, text="🔄",
                     font=("Segoe UI", 36)).pack(side="left", padx=(0, 10))

        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.pack(side="left")
        ctk.CTkLabel(title_frame, text="Conversor de Formatos",
                     font=("Segoe UI", 22, "bold"),
                     text_color="#00E5FF").pack(anchor="w")
        ctk.CTkLabel(title_frame, text="SVG • PNG • JPG • PDF • Word • PowerPoint • HTML",
                     font=("Segoe UI", 11),
                     text_color="#7F8C8D").pack(anchor="w")

        sep = ctk.CTkFrame(main, fg_color="#00E5FF", height=2)
        sep.pack(fill="x", padx=25, pady=(10, 15))

        # ── Input Section ──
        input_frame = ctk.CTkFrame(main, fg_color="#0f3460", corner_radius=12)
        input_frame.pack(fill="x", padx=25, pady=(0, 10))

        ctk.CTkLabel(input_frame, text="📁 Archivo de entrada",
                     font=("Segoe UI", 13, "bold"),
                     text_color="#00E5FF").pack(anchor="w", padx=15, pady=(12, 5))

        file_row = ctk.CTkFrame(input_frame, fg_color="transparent")
        file_row.pack(fill="x", padx=15, pady=(0, 12))

        self.entry_file = ctk.CTkEntry(file_row, placeholder_text="Seleccione un archivo...",
                                        fg_color="#1a1a2e", border_color="#00E5FF",
                                        text_color="white", font=("Segoe UI", 11),
                                        height=38)
        self.entry_file.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(file_row, text="Examinar", fg_color="#00E5FF",
                      hover_color="#00B8D4", text_color="#1a1a2e",
                      font=("Segoe UI", 11, "bold"), width=100, height=38,
                      command=self._seleccionar_archivo).pack(side="right")

        # ── File Info ──
        self.lbl_info = ctk.CTkLabel(input_frame, text="",
                                      font=("Segoe UI", 10),
                                      text_color="#95A5A6")
        self.lbl_info.pack(anchor="w", padx=15, pady=(0, 10))

        # ── Output Format ──
        output_frame = ctk.CTkFrame(main, fg_color="#0f3460", corner_radius=12)
        output_frame.pack(fill="x", padx=25, pady=(0, 10))

        ctk.CTkLabel(output_frame, text="📤 Formato de salida",
                     font=("Segoe UI", 13, "bold"),
                     text_color="#00E5FF").pack(anchor="w", padx=15, pady=(12, 5))

        format_grid = ctk.CTkFrame(output_frame, fg_color="transparent")
        format_grid.pack(fill="x", padx=15, pady=(0, 12))

        self.var_format = ctk.StringVar(value="PNG (.png)")
        self.format_buttons = []

        colors = {
            "SVG (.svg)": "#8E44AD", "PNG (.png)": "#2ECC71",
            "JPG (.jpg)": "#E67E22", "PDF (.pdf)": "#E74C3C",
            "Word (.docx)": "#3498DB", "PowerPoint (.pptx)": "#E74C3C",
            "HTML (.html)": "#1ABC9C"
        }

        for i, (label, fmt) in enumerate(self.FORMAT_MAP.items()):
            btn = ctk.CTkRadioButton(
                format_grid, text=label, variable=self.var_format,
                value=label, fg_color=colors.get(label, "#00E5FF"),
                hover_color="#0f3460", text_color="white",
                font=("Segoe UI", 11)
            )
            btn.grid(row=i // 4, column=i % 4, padx=8, pady=4, sticky="w")
            self.format_buttons.append(btn)

        # ── Output location ──
        out_row = ctk.CTkFrame(output_frame, fg_color="transparent")
        out_row.pack(fill="x", padx=15, pady=(0, 12))

        self.entry_output = ctk.CTkEntry(out_row, placeholder_text="Ruta de salida (auto-generada)",
                                          fg_color="#1a1a2e", border_color="#00E5FF",
                                          text_color="white", font=("Segoe UI", 11),
                                          height=38)
        self.entry_output.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(out_row, text="Guardar en", fg_color="#0f3460",
                      hover_color="#16213e", text_color="#00E5FF",
                      font=("Segoe UI", 11), width=100, height=38,
                      border_width=1, border_color="#00E5FF",
                      command=self._seleccionar_salida).pack(side="right")

        # ── Convert Button ──
        self.btn_convert = ctk.CTkButton(
            main, text="⚡  CONVERTIR", fg_color="#00E5FF",
            hover_color="#00B8D4", text_color="#1a1a2e",
            font=("Segoe UI", 16, "bold"), height=48,
            corner_radius=12, command=self._convertir
        )
        self.btn_convert.pack(fill="x", padx=25, pady=(5, 10))

        # ── Progress ──
        self.progress = ctk.CTkProgressBar(main, fg_color="#1a1a2e",
                                            progress_color="#00E5FF", height=6)
        self.progress.pack(fill="x", padx=25, pady=(0, 5))
        self.progress.set(0)

        self.lbl_status = ctk.CTkLabel(main, text="Listo para convertir",
                                        font=("Segoe UI", 11),
                                        text_color="#7F8C8D")
        self.lbl_status.pack(pady=(0, 5))

        # ── History ──
        hist_frame = ctk.CTkFrame(main, fg_color="#0f3460", corner_radius=12)
        hist_frame.pack(fill="both", expand=True, padx=25, pady=(5, 20))

        ctk.CTkLabel(hist_frame, text="📜 Historial reciente",
                     font=("Segoe UI", 12, "bold"),
                     text_color="#00E5FF").pack(anchor="w", padx=15, pady=(10, 5))

        self.hist_text = ctk.CTkTextbox(hist_frame, fg_color="#1a1a2e",
                                         text_color="#BDC3C7", font=("Consolas", 10),
                                         height=100, state="disabled")
        self.hist_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def _seleccionar_archivo(self):
        path = filedialog.askopenfilename(
            title="Seleccionar archivo",
            filetypes=self.FILETYPES
        )
        if path:
            self.entry_file.delete(0, "end")
            self.entry_file.insert(0, path)

            ext = os.path.splitext(path)[1].lower()
            size = os.path.getsize(path)
            size_str = f"{size / 1024:.1f} KB" if size < 1048576 else f"{size / 1048576:.1f} MB"
            self.lbl_info.configure(text=f"Tipo: {ext.upper()} | Tamaño: {size_str}")

            # Update available formats
            outputs = SVGConverter.get_supported_outputs(ext)
            if outputs:
                first = None
                for btn in self.format_buttons:
                    label = btn.cget("text")
                    fmt = self.FORMAT_MAP.get(label, "")
                    if fmt in outputs:
                        btn.configure(state="normal")
                        if first is None:
                            first = label
                    else:
                        btn.configure(state="disabled")
                if first:
                    self.var_format.set(first)

    def _seleccionar_salida(self):
        fmt_label = self.var_format.get()
        fmt = self.FORMAT_MAP.get(fmt_label, "PNG")
        ext_map = {
            'SVG': '.svg', 'PNG': '.png', 'JPG': '.jpg',
            'PDF': '.pdf', 'DOCX': '.docx', 'PPTX': '.pptx', 'HTML': '.html'
        }
        default_ext = ext_map.get(fmt, '.png')
        path = filedialog.asksaveasfilename(
            title="Guardar como",
            defaultextension=default_ext,
            filetypes=[(f"Archivo {fmt}", f"*{default_ext}")]
        )
        if path:
            self.entry_output.delete(0, "end")
            self.entry_output.insert(0, path)

    def _convertir(self):
        input_path = self.entry_file.get().strip()
        if not input_path or not os.path.isfile(input_path):
            messagebox.showerror("Error", "Seleccione un archivo de entrada válido.")
            return

        fmt_label = self.var_format.get()
        fmt = self.FORMAT_MAP.get(fmt_label, "PNG")
        output_path = self.entry_output.get().strip() or None

        self.btn_convert.configure(state="disabled", text="⏳ Convirtiendo...")
        self.progress.set(0.3)
        self.lbl_status.configure(text="Convirtiendo...", text_color="#F39C12")

        def do_convert():
            try:
                result = SVGConverter.convert(input_path, fmt, output_path)
                self.after(0, lambda: self._conversion_ok(input_path, fmt, result))
            except Exception as e:
                self.after(0, lambda: self._conversion_error(str(e)))

        threading.Thread(target=do_convert, daemon=True).start()

    def _conversion_ok(self, input_path, fmt, output_path):
        self.progress.set(1.0)
        self.btn_convert.configure(state="normal", text="⚡  CONVERTIR")
        self.lbl_status.configure(
            text=f"✓ Convertido exitosamente → {os.path.basename(output_path)}",
            text_color="#2ECC71"
        )

        entry = f"✓ {os.path.basename(input_path)} → {fmt} → {os.path.basename(output_path)}"
        self.historial.insert(0, entry)
        self._actualizar_historial()

        if self.status_callback:
            self.status_callback(f"Convertido: {os.path.basename(output_path)}")

    def _conversion_error(self, error_msg):
        self.progress.set(0)
        self.btn_convert.configure(state="normal", text="⚡  CONVERTIR")
        self.lbl_status.configure(text=f"✕ Error: {error_msg}", text_color="#E74C3C")
        messagebox.showerror("Error de conversión", f"No se pudo convertir el archivo:\n\n{error_msg}")

    def _actualizar_historial(self):
        self.hist_text.configure(state="normal")
        self.hist_text.delete("1.0", "end")
        for entry in self.historial[:20]:
            self.hist_text.insert("end", entry + "\n")
        self.hist_text.configure(state="disabled")
