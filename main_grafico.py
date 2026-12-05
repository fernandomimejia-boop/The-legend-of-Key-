"""Punto de entrada del modo gráfico. Conserva el comando del primer MVP."""
import sys

import main as juego
from palacio_visual import PalacioVisual as PalacioGrafico


if __name__ == "__main__":
    PalacioGrafico(juego.leer_semilla(sys.argv)).iniciar()
