"""
Erzeugt Schematic-Symbol (.kicad_sym) und Footprint (.kicad_mod) fuer das
LM66200-Modul ("Ideal Diodes"-Board), als wiederverwendbares Bauteil zum
Einbetten in ein groesseres System.

Quelle: NICHT aus Fotos/Datenblatt geschaetzt, sondern DIREKT aus den von
Mal hochgeladenen KiCad-Projektdateien ausgelesen:
- LM66200B.kicad_sch: IC LM66200 (X1, SOT583), 6-poliger Header JP3
  (1X06_ROUND_70), 2x Befestigungsloch 2.5mm.
- LM66200B.kicad_pcb: Netzliste (Pad->Netz) UND exakte Geometrie
  (Edge.Cuts-Umriss, Pad-/Lochpositionen). Das ist die verlaessliche
  Quelle fuer die Pin-Zuordnung -- die Schema-Verdrahtung allein war
  wegen Eagle-Import-Artefakten nicht eindeutig genug.

Extrahierte Fakten:
- Board: 16.51 x 10.16mm, abgerundetes Rechteck (2.54mm Eckenradius,
  hier vereinfacht als einfaches Rechteck gezeichnet -- die Rundung ist
  nur optisch, fuer Platzierung/Kollision unerheblich)
- 2 Befestigungsloecher (Bohrung 2.5mm, Pad 3.2mm), an den Mittelpunkten
  zweier Eckenrundungen auf der Oberkante
- 6-poliger Header (JP3), 2.54mm Pitch, an der Unterkante, 2.54mm
  Randabstand. Pin-Reihenfolge links->rechts (aus PCB-Netzliste):
  VIN1, VIN2, GND, VOUT, ~ON (aktiv-low Enable), STATUS (Fault-Flag)

Erzeugt mit kiutils (pip install kiutils --break-system-packages).
"""

from kiutils.symbol import SymbolLib, Symbol, SymbolPin, SyRect, Property
from kiutils.items.common import Position, Effects, Font, Stroke, Fill
from kiutils.footprint import Footprint, Pad, DrillDefinition
from kiutils.items.fpitems import FpLine, FpText, FpRect, FpCircle

LIB_NAME = "LM66200_Mod"
SYMBOL_ID = "LM66200_Mod"
FOOTPRINT_LIB = "LM66200_Mod_Footprints"
FOOTPRINT_NAME = "LM66200_Mod"

# --- Anschluesse: 6-poliger Header, links->rechts (aus PCB-Netzliste JP3) ---
PINS = {
    1: "VIN1",
    2: "VIN2",
    3: "GND",
    4: "VOUT",
    5: "~{ON}",   # aktiv-low Enable (Tilde-Klammer-Syntax fuer Overbar in KiCad)
    6: "STATUS",  # Fault-Flag, open-drain
}


def electrical_type(net: str) -> str:
    if net in ("VIN1", "VIN2", "GND"):
        return "power_in"
    if net == "VOUT":
        return "power_out"
    if net == "~{ON}":
        return "input"
    if net == "STATUS":
        return "open_collector"  # Fault-Flag, typischerweise Open-Drain
    return "bidirectional"


# ---------------------------------------------------------------------
# 1) Schematic-Symbol
# ---------------------------------------------------------------------
def build_symbol() -> Symbol:
    sym = Symbol.create_new(
        id=SYMBOL_ID,
        reference="U",
        value=SYMBOL_ID,
        footprint=f"{FOOTPRINT_LIB}:{FOOTPRINT_NAME}",
    )
    sym.pinNumbers = True
    sym.pinNames = True

    pitch = 2.54
    pin_len = 5.08
    half_w = 12.7
    top_y = (len(PINS) - 1) * pitch / 2 + pitch

    sym.graphicItems.append(
        SyRect(
            start=Position(-half_w, top_y),
            end=Position(half_w, -top_y),
            stroke=Stroke(width=0.254),
            fill=Fill(type="background"),
        )
    )

    # Eingaenge (VIN1, VIN2, GND, ~ON) links, Ausgaenge (VOUT, STATUS) rechts
    left_pins = {1: "VIN1", 2: "VIN2", 3: "GND", 5: "~{ON}"}
    right_pins = {4: "VOUT", 6: "STATUS"}

    top_y_pins = (max(len(left_pins), len(right_pins)) - 1) * pitch / 2
    for i, (num, net) in enumerate(left_pins.items()):
        y = top_y_pins - i * pitch
        sym.pins.append(
            SymbolPin(
                electricalType=electrical_type(net),
                graphicalStyle="line",
                position=Position(-half_w - pin_len, y, 0),
                length=pin_len,
                name=net,
                number=str(num),
            )
        )
    for i, (num, net) in enumerate(right_pins.items()):
        y = top_y_pins - i * pitch
        sym.pins.append(
            SymbolPin(
                electricalType=electrical_type(net),
                graphicalStyle="line",
                position=Position(half_w + pin_len, y, 180),
                length=pin_len,
                name=net,
                number=str(num),
            )
        )

    return sym


def build_symbol_lib() -> SymbolLib:
    lib = SymbolLib(version="20211014", generator="generate_LM66200_Mod")
    lib.symbols.append(build_symbol())
    return lib


# ---------------------------------------------------------------------
# Hilfsfunktionen: einfache Bemassungslinien + Logo, auf Dwgs.User
# ---------------------------------------------------------------------
DIM_LAYER = "Dwgs.User"  # Achtung: NICHT "User.Drawings" (nur GUI-Anzeigename)


def add_dim_h(fp, x1, x2, y, label, tick=0.6, width=0.1, text_h=1.0):
    fp.graphicItems.append(FpLine(start=Position(x1, y), end=Position(x2, y), layer=DIM_LAYER, width=width))
    for x in (x1, x2):
        fp.graphicItems.append(
            FpLine(start=Position(x, y - tick / 2), end=Position(x, y + tick / 2), layer=DIM_LAYER, width=width)
        )
    fp.graphicItems.append(
        FpText(
            type="user", text=label, position=Position((x1 + x2) / 2, y - text_h - 0.4),
            layer=DIM_LAYER, effects=Effects(font=Font(height=text_h, width=text_h, thickness=0.15)),
        )
    )


def add_dim_v(fp, y1, y2, x, label, tick=0.6, width=0.1, text_h=1.0):
    fp.graphicItems.append(FpLine(start=Position(x, y1), end=Position(x, y2), layer=DIM_LAYER, width=width))
    for y in (y1, y2):
        fp.graphicItems.append(
            FpLine(start=Position(x - tick / 2, y), end=Position(x + tick / 2, y), layer=DIM_LAYER, width=width)
        )
    fp.graphicItems.append(
        FpText(
            type="user", text=label, position=Position(x - text_h - 0.4, (y1 + y2) / 2, 90),
            layer=DIM_LAYER, effects=Effects(font=Font(height=text_h, width=text_h, thickness=0.15)),
        )
    )


def add_logo(fp, x, y, radius=1.2, text="CZ"):
    fp.graphicItems.append(
        FpCircle(center=Position(x, y), end=Position(x + radius, y), layer=DIM_LAYER, width=0.1, fill="none")
    )
    fp.graphicItems.append(
        FpText(
            type="user", text=text, position=Position(x, y),
            layer=DIM_LAYER, effects=Effects(font=Font(height=0.8, width=0.8, thickness=0.12)),
        )
    )


# ---------------------------------------------------------------------
# 2) Footprint: exakte Geometrie aus LM66200B.kicad_pcb uebernommen
# ---------------------------------------------------------------------
def build_footprint() -> Footprint:
    fp = Footprint.create_new(
        library_id=f"{FOOTPRINT_LIB}:{FOOTPRINT_NAME}",
        value=FOOTPRINT_NAME,
        type="through_hole",
        reference="U**",
    )

    # Board: 16.51 x 10.16mm (aus Edge.Cuts-Bounding-Box der Original-PCB)
    board_w, board_h = 16.51, 10.16

    # Befestigungsloecher: exakte Positionen aus der Original-PCB
    # (an den Mittelpunkten zweier Eckenrundungen, Oberkante)
    for i, (x, y) in enumerate([(2.54, 2.54), (13.97, 2.54)], start=1):
        fp.pads.append(
            Pad(
                number=f"MP{i}",
                type="np_thru_hole",
                shape="circle",
                position=Position(x, y),
                size=Position(3.2, 3.2),
                drill=DrillDefinition(diameter=2.5),
                layers=["*.Cu", "*.Mask"],
            )
        )

    # Header JP3: 6 Pins, 2.54mm Pitch, exakte Positionen aus Original-PCB
    # (Reihenfolge links->rechts, y=7.62mm ab Oberkante = 2.54mm Randabstand
    # zur Unterkante)
    header_x = {1: 1.905, 2: 4.445, 3: 6.985, 4: 9.525, 5: 12.065, 6: 14.605}
    for num, net in PINS.items():
        fp.pads.append(
            Pad(
                number=str(num),
                type="thru_hole",
                shape="rect" if num == 1 else "circle",
                position=Position(header_x[num], 7.62),
                size=Position(1.778, 1.778),
                drill=DrillDefinition(diameter=1.0),
                layers=["*.Cu", "*.Mask"],
            )
        )

    # --- Platinenumriss (vereinfacht als Rechteck; Original hat 2.54mm
    # Eckenradius an allen 4 Ecken -- rein optisch, hier nicht nachgebildet) ---
    fp.graphicItems.append(
        FpRect(start=Position(0, 0), end=Position(board_w, board_h), layer="F.SilkS", width=0.15, fill="none")
    )
    fp.graphicItems.append(
        FpRect(
            start=Position(-1, -1), end=Position(board_w + 1, board_h + 1),
            layer="F.CrtYd", width=0.05, fill="none",
        )
    )

    for item in fp.graphicItems:
        if isinstance(item, FpText) and item.type == "reference":
            item.text = "REF**"
            item.position = Position(board_w / 2, -2.5)
            item.layer = "F.SilkS"
        elif isinstance(item, FpText) and item.type == "value":
            item.text = FOOTPRINT_NAME
            item.position = Position(board_w / 2, board_h + 2.5)
            item.layer = "F.Fab"

    # --- Original-Beschriftung "Ideal Diodes" vom Quell-Board uebernommen ---
    fp.graphicItems.append(
        FpText(
            type="user", text="Ideal Diodes", position=Position(board_w / 2, board_h / 2 - 2.5),
            layer="F.SilkS", effects=Effects(font=Font(height=1.0, width=1.0, thickness=0.15)),
        )
    )

    # --- Bemassung (Dwgs.User) ---
    add_dim_h(fp, 0, board_w, y=board_h + 5, label='16.51mm (PCB)')
    add_dim_v(fp, 0, board_h, x=-3, label='10.16mm (PCB)')
    add_dim_h(
        fp, 0, board_w, y=-6,
        label='Geometrie 1:1 aus LM66200B.kicad_pcb uebernommen',
        text_h=0.8,
    )

    # --- Logo ---
    add_logo(fp, x=board_w / 2, y=board_h / 2 + 2)

    return fp


if __name__ == "__main__":
    import os

    os.makedirs(f"{FOOTPRINT_LIB}.pretty", exist_ok=True)

    lib = build_symbol_lib()
    lib.to_file(f"{LIB_NAME}.kicad_sym")

    fp = build_footprint()
    fp.to_file(f"{FOOTPRINT_LIB}.pretty/{FOOTPRINT_NAME}.kicad_mod")

    print("Fertig:")
    print(f"  {LIB_NAME}.kicad_sym")
    print(f"  {FOOTPRINT_LIB}.pretty/{FOOTPRINT_NAME}.kicad_mod")
