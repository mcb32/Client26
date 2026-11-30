"""
Erzeugt Schematic-Symbol (.kicad_sym) und Footprint (.kicad_mod) fuer das
MT3608 Step-Up DC-DC Boost-Modul (2-24V -> 3-26V, mit Micro-USB), Art.-Nr.
421630 (bastelgarage.ch).

Quellen (von Mal hochgeladen):
- StepUP_.txt: Groesse 43 x 20 x 14mm (L x B x H), Eingang 2-24V,
  Ausgang 3-26V (einstellbar), 1A Dauerstrom / 2A Spitzenstrom.
- Fotos (Top/Bottom/schraeg): 4 Eck-Loetpads dienen GLEICHZEITIG als
  Befestigungsloch UND Anschlusspunkt (VIN-, VIN+, OUT-, OUT+ -- Text
  direkt neben den Ecken auf der Oberseite lesbar). Alternative Speisung
  ueber die Micro-USB-Buchse liegt intern auf denselben VIN+/VIN--Netzen,
  bekommt daher keine eigenen Schematic-Pins.

Eckpad-Position (Einrueckung von den Kanten) aus dem Fotoverhaeltnis
GESCHAETZT, nicht gemessen -- bitte am realen Bauteil gegenpruefen.

Erzeugt mit kiutils (pip install kiutils --break-system-packages).
"""

from kiutils.symbol import SymbolLib, Symbol, SymbolPin, SyRect, Property
from kiutils.items.common import Position, Effects, Font, Stroke, Fill
from kiutils.footprint import Footprint, Pad, DrillDefinition
from kiutils.items.fpitems import FpLine, FpText, FpRect, FpCircle

LIB_NAME = "StepUP_MT3608"
SYMBOL_ID = "StepUP_MT3608"
FOOTPRINT_LIB = "StepUP_MT3608_Footprints"
FOOTPRINT_NAME = "StepUP_MT3608"

# --- Anschluesse: 4 Eckpads (Loetpad = Befestigungsloch), siehe Docstring ---
# Positionen wie auf dem Board bedruckt: VIN- oben links, VIN+ oben rechts,
# OUT- unten links, OUT+ unten rechts.
PINS = {
    1: "VIN_MINUS",   # oben links
    2: "VIN_PLUS",    # oben rechts
    3: "OUT_MINUS",   # unten links
    4: "OUT_PLUS",    # unten rechts
}


def electrical_type(net: str) -> str:
    if net.startswith("VIN"):
        return "power_in"
    return "power_out"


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
    half_h = pitch + pitch / 2

    sym.graphicItems.append(
        SyRect(
            start=Position(-half_w, half_h),
            end=Position(half_w, -half_h),
            stroke=Stroke(width=0.254),
            fill=Fill(type="background"),
        )
    )

    # VIN links (oben=VIN-, unten=VIN+), OUT rechts (oben=OUT-, unten=OUT+)
    # -- Anordnung im Symbol rein schematisch (Eingang links, Ausgang rechts),
    # unabhaengig von der physischen Eckposition auf der Platine.
    layout = {
        1: (-half_w - pin_len, pitch / 2, 0),      # VIN-
        2: (-half_w - pin_len, -pitch / 2, 0),     # VIN+
        3: (half_w + pin_len, pitch / 2, 180),     # OUT-
        4: (half_w + pin_len, -pitch / 2, 180),    # OUT+
    }
    for num, net in PINS.items():
        x, y, angle = layout[num]
        sym.pins.append(
            SymbolPin(
                electricalType=electrical_type(net),
                graphicalStyle="line",
                position=Position(x, y, angle),
                length=pin_len,
                name=net,
                number=str(num),
            )
        )

    return sym


def build_symbol_lib() -> SymbolLib:
    lib = SymbolLib(version="20211014", generator="generate_StepUP_MT3608")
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
# 2) Footprint: 43 x 20mm, 4 Eckpads (Loetpad = Befestigungsloch)
# ---------------------------------------------------------------------
def build_footprint() -> Footprint:
    fp = Footprint.create_new(
        library_id=f"{FOOTPRINT_LIB}:{FOOTPRINT_NAME}",
        value=FOOTPRINT_NAME,
        type="through_hole",
        reference="U**",
    )

    board_w, board_h = 43.0, 20.0  # mm, von Mal vorgegeben (Hoehe 14mm nur Notiz)
    inset = 3.0  # mm von den Kanten, GESCHAETZT (nicht gemessen)

    corner_positions = {
        1: (inset, inset),                       # VIN-  oben links
        2: (board_w - inset, inset),              # VIN+  oben rechts
        3: (inset, board_h - inset),               # OUT-  unten links
        4: (board_w - inset, board_h - inset),      # OUT+  unten rechts
    }
    for num, net in PINS.items():
        x, y = corner_positions[num]
        fp.pads.append(
            Pad(
                number=str(num),
                type="thru_hole",
                shape="rect" if num == 1 else "circle",
                position=Position(x, y),
                size=Position(3.0, 3.0),
                drill=DrillDefinition(diameter=1.8),
                layers=["*.Cu", "*.Mask"],
            )
        )

    # --- Platinenumriss + Courtyard ---
    fp.graphicItems.append(
        FpRect(start=Position(0, 0), end=Position(board_w, board_h), layer="F.SilkS", width=0.15, fill="none")
    )
    fp.graphicItems.append(
        FpRect(
            start=Position(-0.5, -0.5), end=Position(board_w + 0.5, board_h + 0.5),
            layer="F.CrtYd", width=0.05, fill="none",
        )
    )

    for item in fp.graphicItems:
        if isinstance(item, FpText) and item.type == "reference":
            item.text = "REF**"
            item.position = Position(board_w / 2, -2.0)
            item.layer = "F.SilkS"
        elif isinstance(item, FpText) and item.type == "value":
            item.text = FOOTPRINT_NAME
            item.position = Position(board_w / 2, board_h + 2.0)
            item.layer = "F.Fab"

    # --- Micro-USB-Umriss zur Orientierung (rein informativ, F.SilkS) ---
    usb_w, usb_h = 8.0, 6.0
    fp.graphicItems.append(
        FpRect(
            start=Position(board_w / 2 - usb_w / 2, -usb_h),
            end=Position(board_w / 2 + usb_w / 2, 0),
            layer="F.SilkS", width=0.1, fill="none",
        )
    )
    fp.graphicItems.append(
        FpText(
            type="user", text="USB", position=Position(board_w / 2, -usb_h - 1.2),
            layer="F.SilkS", effects=Effects(font=Font(height=1.0, width=1.0, thickness=0.15)),
        )
    )

    # --- Bemassung (Dwgs.User) ---
    add_dim_h(fp, 0, board_w, y=board_h + 5, label='43.0mm')
    add_dim_v(fp, 0, board_h, x=-3, label='20.0mm')
    add_dim_h(
        fp, 0, board_w, y=board_h + 8,
        label='Eckpad-Einrueckung ~3mm geschaetzt -- Hoehe 14mm beachten',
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
