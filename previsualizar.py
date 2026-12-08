#!/usr/bin/env python3
"""Gera uma PRE-VISUALIZACAO (PNG) dos esquematicos a partir dos mesmos dados.

Serve para documentacao no README (o GitHub nao renderiza .kicad_sch). O
desenho oficial e o do KiCad: abra o .kicad_pro e exporte o PDF.
Uso: python3 previsualizar.py  -> ../../docs/img/esquematico_*.png
"""
import importlib
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import kicad_gen as k  # noqa: E402

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI.parents[1] / "docs" / "img"


def desenhar(modulo, arquivo, titulo):
    m = importlib.import_module(modulo)
    fig, ax = plt.subplots(figsize=(14, 9.9))
    ax.set_xlim(0, 297); ax.set_ylim(210, 0); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(plt.Rectangle((3, 3), 291, 204, fill=False, lw=0.8))
    ax.text(148.5, 12, titulo, ha="center", fontsize=12, weight="bold")
    for ref, sname, val, x, y in m.PARTS:
        s = m.SYM[sname]
        ax.add_patch(plt.Rectangle((x - s.hw, y - s.hh), 2 * s.hw, 2 * s.hh, fill=True,
                                   fc="#fffbe6" if s.graphics == "box" else "white", ec="#7a0000", lw=1))
        ax.text(x, y - s.hh - 2.5, ref, ha="center", fontsize=8, weight="bold")
        ax.text(x, y + s.hh + 4, val, ha="center", fontsize=7, color="#333")
        for num, name, side, off in s.pins:
            px, py = k.sch_point(s, x, y, side, off)
            bx, by = {"L": (px + k.G, py), "R": (px - k.G, py), "T": (px, py + k.G), "B": (px, py - k.G)}[side]
            ax.plot([px, bx], [py, by], color="#7a0000", lw=1)
            if s.show_names:
                ax.text(bx + (1 if side == "L" else -1), py, name, fontsize=5.5,
                        ha="left" if side == "L" else "right", va="center")
            net = m.NETS.get(ref, {}).get(num)
            if net:
                dx, dy = {"L": (-5.08, 0), "R": (5.08, 0), "T": (0, -5.08), "B": (0, 5.08)}[side]
                ax.plot([px, px + dx], [py, py + dy], color="#006600", lw=1)
                ax.text(px + dx + (-0.8 if side == "L" else 0.8 if side == "R" else 0),
                        py + dy + (-0.8 if side == "T" else 0), net,
                        fontsize=5.5, color="#1d4ed8", weight="bold",
                        ha="right" if side == "L" else "left" if side == "R" else "center",
                        rotation=90 if side in "TB" else 0,
                        va="bottom" if side == "T" else "center")
    for x, y, t in m.NOTES:
        ax.text(x, y, t, fontsize=7 if not t.isupper() else 8, weight="bold" if t.isupper() else None)
    ax.text(290, 205, "Pre-visualizacao gerada da mesma netlist do esquematico KiCad", ha="right", fontsize=6, color="#666")
    SAIDA.mkdir(parents=True, exist_ok=True)
    fig.savefig(SAIDA / arquivo, dpi=150, bbox_inches="tight")
    print("salvo", SAIDA / arquivo)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(AQUI))
    desenhar("gen_cp1", "esquematico_cp1.png", "Checkpoint 1 - I2C Raspberry Pi / Arduino Uno (LED_BUILTIN)")
