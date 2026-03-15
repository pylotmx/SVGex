"""
SVGex - Ventana principal de la aplicación.
Suite profesional de conversión de formatos y editor de genogramas.
"""
import customtkinter as ctk
from ui.converter_tab import ConverterTab
from ui.genogram_tab import GenogramTab


class SVGexApp(ctk.CTk):
    """Aplicación principal SVGex."""

    def __init__(self):
        super().__init__()

        # ── Window Config ──
        self.title("SVGex — Suite de Conversión y Genogramas")
        self.geometry("1280x780")
        self.minsize(1000, 650)
        self.configure(fg_color="#0f0f23")

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self._build_ui()

    def _build_ui(self):
        # ── Top Bar ──
        topbar = ctk.CTkFrame(self, fg_color="#0a0a1a", height=56, corner_radius=0)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        # Logo / title
        logo_frame = ctk.CTkFrame(topbar, fg_color="transparent")
        logo_frame.pack(side="left", padx=20)

        ctk.CTkLabel(logo_frame, text="◆",
                     font=("Segoe UI", 28, "bold"),
                     text_color="#00E5FF").pack(side="left", padx=(0, 8))

        title_block = ctk.CTkFrame(logo_frame, fg_color="transparent")
        title_block.pack(side="left")
        ctk.CTkLabel(title_block, text="SVGex",
                     font=("Segoe UI", 20, "bold"),
                     text_color="#FFFFFF").pack(anchor="w")
        ctk.CTkLabel(title_block, text="Suite Profesional v1.0",
                     font=("Segoe UI", 9),
                     text_color="#7F8C8D").pack(anchor="w")

        # Right side info
        info_frame = ctk.CTkFrame(topbar, fg_color="transparent")
        info_frame.pack(side="right", padx=20)
        ctk.CTkLabel(info_frame, text="Windows 10+ | Python",
                     font=("Segoe UI", 9), text_color="#7F8C8D").pack()

        # ── Accent line ──
        accent = ctk.CTkFrame(self, fg_color="#00E5FF", height=2, corner_radius=0)
        accent.pack(fill="x")

        # ── Tabview ──
        self.tabview = ctk.CTkTabview(
            self,
            fg_color="#1a1a2e",
            segmented_button_fg_color="#0a0a1a",
            segmented_button_selected_color="#00E5FF",
            segmented_button_selected_hover_color="#00B8D4",
            segmented_button_unselected_color="#16213e",
            segmented_button_unselected_hover_color="#0f3460",
            text_color="#1a1a2e",
            corner_radius=0
        )
        self.tabview.pack(fill="both", expand=True)

        # Tab 1: Conversor
        tab_conv = self.tabview.add("  🔄  Conversor de Formatos  ")
        self.converter_tab = ConverterTab(tab_conv, status_callback=self._update_status)
        self.converter_tab.pack(fill="both", expand=True)

        # Tab 2: Genogramas
        tab_geno = self.tabview.add("  📊  Editor de Genogramas  ")
        self.genogram_tab = GenogramTab(tab_geno, status_callback=self._update_status)
        self.genogram_tab.pack(fill="both", expand=True)

        # ── Status Bar ──
        self.statusbar = ctk.CTkFrame(self, fg_color="#0a0a1a", height=30, corner_radius=0)
        self.statusbar.pack(fill="x", side="bottom")
        self.statusbar.pack_propagate(False)

        self.lbl_status = ctk.CTkLabel(self.statusbar, text="✓ SVGex listo",
                                        font=("Consolas", 10),
                                        text_color="#2ECC71")
        self.lbl_status.pack(side="left", padx=15)

        ctk.CTkLabel(self.statusbar, text="SVGex © 2026",
                     font=("Segoe UI", 9),
                     text_color="#7F8C8D").pack(side="right", padx=15)

        # Keyboard shortcuts
        self.bind('<Control-z>', lambda e: self._shortcut_undo())
        self.bind('<Control-y>', lambda e: self._shortcut_redo())

    def _update_status(self, msg):
        self.lbl_status.configure(text=f"● {msg}")

    def _shortcut_undo(self):
        if hasattr(self, 'genogram_tab') and self.genogram_tab.editor:
            self.genogram_tab.editor.deshacer()

    def _shortcut_redo(self):
        if hasattr(self, 'genogram_tab') and self.genogram_tab.editor:
            self.genogram_tab.editor.rehacer()


def main():
    app = SVGexApp()
    app.mainloop()
