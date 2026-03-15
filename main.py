#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════╗
║     SVGex — Suite Profesional de Conversión      ║
║           de Formatos y Genogramas                ║
║                  v1.0 - 2026                     ║
╚══════════════════════════════════════════════════╝

Aplicación de escritorio para Windows 10+ que permite:
  • Conversión bidireccional entre SVG, PNG, JPG, PDF, Word, PowerPoint y HTML
  • Editor visual profesional de genogramas con simbología estándar

Uso:
  python main.py
"""

import sys
import os

# Ensure the project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.app import main

if __name__ == "__main__":
    main()
