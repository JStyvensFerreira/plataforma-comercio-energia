"""
Configuración de pytest para los patrones CHAIN OF RESPONSIBILITY, COMMAND e INTERPRETER (Semana 12).

Añade esta carpeta al `sys.path` para poder importar `chain_of_responsibility.py`,
`command.py` e `interpreter.py` directamente.
"""

import os
import sys

CARPETA = os.path.dirname(os.path.abspath(__file__))
if CARPETA not in sys.path:
    sys.path.insert(0, CARPETA)
