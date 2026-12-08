#!/usr/bin/env python3
"""Biblioteca minima para gerar esquematicos KiCad (.kicad_sch) a partir de tabelas.

As conexoes sao feitas por rotulos de rede (net labels): cada pino recebe um
fio curto e um rotulo com o nome da rede; pinos com o mesmo rotulo estao
ligados. A tabela de redes de cada script e a fonte unica da verdade.

Usada por gen_cp1_cp2.py e gen_cp3.py. Formato: KiCad 8 (abre tambem no KiCad 9).
"""
from __future__ import annotations

import json
import uuid
from pathlib import Path

G = 2.54  # grade padrao (100 mil)
PROJECT = "pratica4"
_counter = 0
_seed = ""


def uid() -> str:
    global _counter
    _counter += 1
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"sel0337-pratica4-{_seed}-{_counter}"))


def q(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


FONT = "(effects (font (size 1.27 1.27)))"
FONT_HIDE = "(effects (font (size 1.27 1.27)) hide)"

# ----------------------------------------------------------------------------
# Simbolos da biblioteca local do projeto
#   pinos: (numero, nome, lado, deslocamento)  lado em L/R/T/B
#   deslocamento: posicao ao longo do lado, em multiplos de G a partir do centro
# ----------------------------------------------------------------------------


class Sym:
    def __init__(self, name, pins, half_w, half_h, graphics="box", show_pin_names=True, ref="U"):
        self.name, self.pins, self.hw, self.hh = name, pins, half_w, half_h
        self.graphics, self.show_names, self.ref = graphics, show_pin_names, ref

    def pin_point(self, side: str, off: float):
        """Ponto de conexao do pino em coordenadas da biblioteca (y para cima)."""
        L = G  # comprimento do pino
        if side == "L":
            return (-self.hw - L, off * G, 0)
        if side == "R":
            return (self.hw + L, off * G, 180)
        if side == "T":
            return (off * G, self.hh + L, 270)
        return (off * G, -self.hh - L, 90)  # B

    def body(self) -> str:
        hw, hh = self.hw, self.hh
        stroke = "(stroke (width 0.254) (type default))"
        if self.graphics == "box":
            return f"(rectangle (start {-hw} {hh}) (end {hw} {-hh}) {stroke} (fill (type background)))"
        if self.graphics == "resistor":
            return f"(rectangle (start {-hw} {hh}) (end {hw} {-hh}) {stroke} (fill (type none)))"
        if self.graphics == "led":
            return (f"(polyline (pts (xy -1.27 1.27) (xy -1.27 -1.27) (xy 1.27 0) (xy -1.27 1.27)) {stroke} (fill (type none)))"
                    f"(polyline (pts (xy 1.27 1.27) (xy 1.27 -1.27)) {stroke} (fill (type none)))"
                    f"(polyline (pts (xy 0 1.778) (xy 1.016 2.794)) (stroke (width 0.15) (type default)) (fill (type none)))"
                    f"(polyline (pts (xy 0.762 1.778) (xy 1.778 2.794)) (stroke (width 0.15) (type default)) (fill (type none)))")
        if self.graphics == "pot":
            return (f"(rectangle (start -2.54 1.016) (end 2.54 -1.016) {stroke} (fill (type none)))"
                    f"(polyline (pts (xy 0 2.54) (xy 0 1.27)) {stroke} (fill (type none)))"
                    f"(polyline (pts (xy -0.508 1.778) (xy 0 1.27) (xy 0.508 1.778)) {stroke} (fill (type none)))")
        if self.graphics == "npn":
            return (f"(circle (center 0.635 0) (radius 2.794) {stroke} (fill (type none)))"
                    f"(polyline (pts (xy -0.508 1.905) (xy -0.508 -1.905)) (stroke (width 0.508) (type default)) (fill (type none)))"
                    f"(polyline (pts (xy -2.54 0) (xy -0.508 0)) {stroke} (fill (type none)))"
                    f"(polyline (pts (xy -0.508 0.635) (xy 1.27 2.54)) {stroke} (fill (type none)))"
                    f"(polyline (pts (xy -0.508 -0.635) (xy 1.27 -2.54)) {stroke} (fill (type none)))"
                    f"(polyline (pts (xy 0.762 -1.524) (xy 1.27 -2.54) (xy 0.254 -2.286)) {stroke} (fill (type none)))")
        if self.graphics == "buzzer":
            return (f"(circle (center 0 0) (radius 2.54) {stroke} (fill (type background)))"
                    f"(text \"+\" (at -1.27 1.27 0) {FONT})")
        raise ValueError(self.graphics)

    def lib_sexpr(self) -> str:
        pins = []
        for num, name, side, off in self.pins:
            x, y, ang = self.pin_point(side, off)
            pins.append(f"(pin passive line (at {x:.3f} {y:.3f} {ang}) (length {G})"
                        f" (name {q(name)} {FONT}) (number {q(num)} {FONT}))")
        pin_names = "" if self.show_names else "(pin_names hide)"
        pin_numbers = "" if self.show_names else "(pin_numbers hide)"
        return (f"(symbol {q(PROJECT + ':' + self.name)} {pin_numbers} {pin_names} (exclude_from_sim no) (in_bom yes) (on_board yes)"
                f" (property \"Reference\" {q(self.ref)} (at 0 {self.hh + 2.54:.3f} 0) {FONT})"
                f" (property \"Value\" {q(self.name)} (at 0 {-self.hh - 2.54:.3f} 0) {FONT})"
                f" (property \"Footprint\" \"\" (at 0 0 0) {FONT_HIDE})"
                f" (property \"Datasheet\" \"\" (at 0 0 0) {FONT_HIDE})"
                f" (symbol {q(self.name + '_0_1')} {self.body()})"
                f" (symbol {q(self.name + '_1_1')} {' '.join(pins)}))")


def box(name, left, right, ref="U", top=(), bottom=()):
    """Caixa com pinos nomeados; left/right = listas de (num, nome)."""
    n = max(len(left), len(right))
    hh = (n + 1) * G / 2 + G / 2
    hh = round(hh / 1.27) * 1.27
    pins = []
    for i, (num, nm) in enumerate(left):
        pins.append((num, nm, "L", (n - 1) / 2 - i))
    for i, (num, nm) in enumerate(right):
        pins.append((num, nm, "R", (n - 1) / 2 - i))
    longest = max([len(nm) for _, nm in left + right] + [6])
    hw = round(max(10.16, longest * 1.27 + 2.54) / 2.54) * 2.54
    for num, nm, off in top:
        pins.append((num, nm, "T", off))
    for num, nm, off in bottom:
        pins.append((num, nm, "B", off))
    return Sym(name, pins, hw, hh, ref=ref)



def base_symbols():
    return {
        "R": Sym("R", [("1", "~", "L", 0), ("2", "~", "R", 0)], 2.54, 1.016, "resistor", False, "R"),
        "LED": Sym("LED", [("1", "A", "L", 0), ("2", "K", "R", 0)], 1.27, 1.27, "led", False, "D"),
        "POT_10k": Sym("POT_10k", [("1", "1", "L", 0), ("2", "W", "T", 0), ("3", "3", "R", 0)],
                       2.54, 1.27, "pot", False, "RV"),
    }


def sch_point(sym: Sym, x: float, y: float, side: str, off: float):
    px, py, _ = sym.pin_point(side, off)
    return x + px, y - py  # eixo y do esquematico aponta para baixo


def build(project, title, comments, symbols, parts, nets, notes) -> str:
    global _seed, _counter
    _seed, _counter = project, 0
    root = str(uuid.uuid5(uuid.NAMESPACE_URL, f"sel0337-{project}-root"))
    out = [f"(kicad_sch (version 20231120) (generator \"eeschema\") (generator_version \"8.0\")",
           f"(uuid {q(root)})", "(paper \"A4\")",
           f"(title_block (title {q(title)}) (date \"2026-12-08\") (rev \"1.0\")"
           " (company \"SEL0337 - Projetos em Sistemas Embarcados - EESC/USP\")"
           + "".join(f" (comment {i + 1} {q(c)})" for i, c in enumerate(comments)) + ")"]
    out.append("(lib_symbols " + " ".join(s.lib_sexpr() for s in symbols.values()) + ")")

    for ref, sname, value, x, y in parts:
        sym = symbols[sname]
        pins_uuid = " ".join(f"(pin {q(p[0])} (uuid {q(uid())}))" for p in sym.pins)
        out.append(
            f"(symbol (lib_id {q(PROJECT + ':' + sname)}) (at {x} {y} 0) (unit 1)"
            f" (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid {q(uid())})"
            f" (property \"Reference\" {q(ref)} (at {x} {y - sym.hh - 3.81:.2f} 0) {FONT})"
            f" (property \"Value\" {q(value)} (at {x} {y + sym.hh + 3.81:.2f} 0) {FONT})"
            f" (property \"Footprint\" \"\" (at {x} {y} 0) {FONT_HIDE})"
            f" (property \"Datasheet\" \"\" (at {x} {y} 0) {FONT_HIDE})"
            f" {pins_uuid}"
            f" (instances (project {q(project)} (path {q('/' + root)} (reference {q(ref)}) (unit 1)))))")

        # fio + rotulo em cada pino ligado
        for num, _name, side, off in sym.pins:
            net = nets.get(ref, {}).get(num)
            if net is None:
                continue
            x0, y0 = sch_point(sym, x, y, side, off)
            dx, dy, ang, just = {"L": (-2 * G, 0, 180, "right"), "R": (2 * G, 0, 0, "left"),
                                 "T": (0, -2 * G, 90, "left"), "B": (0, 2 * G, 270, "right")}[side]
            x1, y1 = round(x0 + dx, 3), round(y0 + dy, 3)
            out.append(f"(wire (pts (xy {x0:.3f} {y0:.3f}) (xy {x1:.3f} {y1:.3f}))"
                       f" (stroke (width 0) (type default)) (uuid {q(uid())}))")
            out.append(f"(label {q(net)} (at {x1:.3f} {y1:.3f} {ang}) (fields_autoplaced yes)"
                       f" (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {q(uid())}))")

    for x, y, txt in notes:
        size = "1.778 1.778" if txt.isupper() else "1.27 1.27"
        out.append(f"(text {q(txt)} (exclude_from_sim no) (at {x} {y} 0)"
                   f" (effects (font (size {size})) (justify left bottom)) (uuid {q(uid())}))")

    out.append("(sheet_instances (path \"/\" (page \"1\")))")
    out.append(")")
    return "\n".join(out) + "\n"


def check_balanced(text: str) -> None:
    depth, in_str, esc = 0, False, False
    for ch in text:
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                raise SystemExit("parenteses desbalanceados")
    if depth != 0 or in_str:
        raise SystemExit("parenteses/aspas desbalanceados")


def netlist_report(nets) -> str:
    por_rede: dict[str, list[str]] = {}
    for ref, pins in nets.items():
        for pin, net in pins.items():
            por_rede.setdefault(net, []).append(f"{ref}.{pin}")
    lines = ["Rede | Pinos ligados", "---|---"]
    for net in sorted(por_rede):
        lines.append(f"{net} | {', '.join(por_rede[net])}")
    return "\n".join(lines)




def write_project(directory, project, title, comments, symbols, parts, nets, notes):
    """Gera <project>.kicad_sch, <project>.kicad_pro e netlist_<project>.md."""
    directory = Path(directory)
    text = build(project, title, comments, symbols, parts, nets, notes)
    check_balanced(text)
    root = str(uuid.uuid5(uuid.NAMESPACE_URL, f"sel0337-{project}-root"))
    (directory / f"{project}.kicad_sch").write_text(text)
    pro = {"meta": {"filename": f"{project}.kicad_pro", "version": 1},
           "sheets": [[root, "Root"]], "boards": [], "libraries": {"pinned_symbol_libs": []}}
    (directory / f"{project}.kicad_pro").write_text(json.dumps(pro, indent=2) + "\n")
    counts = {}
    for p in nets.values():
        for n in p.values():
            counts[n] = counts.get(n, 0) + 1
    single = [n for n, c in counts.items() if c < 2]
    if single:
        raise SystemExit(f"redes com um so pino (erro de ligacao): {single}")
    (directory / f"netlist_{project}.md").write_text(
        f"# Lista de redes – {title}\n\n(gerada automaticamente a partir do mesmo script do esquematico)\n\n"
        + netlist_report(nets) + "\n")
    print(f"gerado {project}.kicad_sch, {project}.kicad_pro e netlist_{project}.md")
