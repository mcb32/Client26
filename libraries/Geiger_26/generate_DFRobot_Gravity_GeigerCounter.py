"""
Erzeugt Schematic-Symbol (.kicad_sym) und Footprint (.kicad_mod) fuer den
DFRobot Gravity Geigerzaehler (SEN0463), Messgeraet fuer ionisierende
Strahlung.

Quelle: von Mal direkt angegeben (Produktseiten bastelgarage.ch /
wiki.dfrobot.com/sen0463):
- Abmessung: 107 x 42 x 22mm (L x B x H)
- Anschluss: 2.54mm-Stiftleiste, 3 Pins
  Pin1 = GND, Pin2 = 5V, Pin3 = D (Signalausgang)

Position/Einrueckung des Steckers und der 4 Befestigungsloecher wurden aus
dem Fotoverhaeltnis (Bild_layout1.webp) GESCHAETZT, nicht gemessen -- bitte
am realen Bauteil gegenpruefen, falls es auf exakte Lochposition ankommt.

Auf ausdruecklichen Wunsch traegt der Footprint einen grossen
"HIGH VOLTAGE"-Warnhinweis auf der Silkscreen (das Board erzeugt intern
die Hochspannung fuer das Geiger-Mueller-Zaehlrohr, auch wenn nach aussen
nur 5V/GND/Signal gefuehrt werden -- Warnhinweis spiegelt das Warndreieck
auf dem Originalboard).

Erzeugt mit kiutils (pip install kiutils --break-system-packages).
"""

from kiutils.symbol import SymbolLib, Symbol, SymbolPin, SyRect, Property
from kiutils.items.common import Position, Effects, Font, Stroke, Fill
from kiutils.footprint import Footprint, Pad, DrillDefinition
from kiutils.items.fpitems import FpLine, FpText, FpRect, FpCircle

LIB_NAME = "DFRobot_Gravity_GeigerCounter"
SYMBOL_ID = "DFRobot_Gravity_GeigerCounter"
FOOTPRINT_LIB = "DFRobot_Gravity_GeigerCounter_Footprints"
FOOTPRINT_NAME = "DFRobot_Gravity_GeigerCounter"

# --- Anschluesse: 2.54mm-Stiftleiste, 3 Pins (von Mal vorgegeben) ---
J1 = {
    1: "GND", 2: "5V", 3: "D_OUT",
}


def electrical_type(net: str) -> str:
    if net == "GND":
        return "power_in"
    if net == "5V":
        return "power_in"
    return "output"  # D_OUT: Signalausgang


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
    half_w = 17.78
    top_y = (len(J1) - 1) * pitch / 2 + pitch

    sym.graphicItems.append(
        SyRect(
            start=Position(-half_w, top_y),
            end=Position(half_w, -top_y),
            stroke=Stroke(width=0.254),
            fill=Fill(type="background"),
        )
    )

    top_y_pins = (len(J1) - 1) * pitch / 2
    for num, net in J1.items():
        y = top_y_pins - (num - 1) * pitch
        sym.pins.append(
            SymbolPin(
                electricalType=electrical_type(net),
                graphicalStyle="line",
                position=Position(-half_w - pin_len, y, 0),
                length=pin_len,
                name=net,
                number=f"J1.{num}",
            )
        )

    return sym


def build_symbol_lib() -> SymbolLib:
    lib = SymbolLib(version="20211014", generator="generate_DFRobot_Gravity_GeigerCounter")
    lib.symbols.append(build_symbol())
    return lib


# ---------------------------------------------------------------------
# Hilfsfunktionen: einfache Bemassungslinien + Logo, auf Dwgs.User
# ---------------------------------------------------------------------
DIM_LAYER = "Dwgs.User"  # Achtung: NICHT "User.Drawings" (nur GUI-Anzeigename)


def add_dim_h(fp, x1, x2, y, label, tick=0.6, width=0.1, text_h=1.2):
    fp.graphicItems.append(FpLine(start=Position(x1, y), end=Position(x2, y), layer=DIM_LAYER, width=width))
    for x in (x1, x2):
        fp.graphicItems.append(
            FpLine(start=Position(x, y - tick / 2), end=Position(x, y + tick / 2), layer=DIM_LAYER, width=width)
        )
    fp.graphicItems.append(
        FpText(
            type="user", text=label, position=Position((x1 + x2) / 2, y - text_h - 0.4),
            layer=DIM_LAYER, effects=Effects(font=Font(height=text_h, width=text_h, thickness=0.18)),
        )
    )


def add_dim_v(fp, y1, y2, x, label, tick=0.6, width=0.1, text_h=1.2):
    fp.graphicItems.append(FpLine(start=Position(x, y1), end=Position(x, y2), layer=DIM_LAYER, width=width))
    for y in (y1, y2):
        fp.graphicItems.append(
            FpLine(start=Position(x - tick / 2, y), end=Position(x + tick / 2, y), layer=DIM_LAYER, width=width)
        )
    fp.graphicItems.append(
        FpText(
            type="user", text=label, position=Position(x - text_h - 0.4, (y1 + y2) / 2, 90),
            layer=DIM_LAYER, effects=Effects(font=Font(height=text_h, width=text_h, thickness=0.18)),
        )
    )


def add_logo(fp, x, y, radius=2.2, text="CZ"):
    fp.graphicItems.append(
        FpCircle(center=Position(x, y), end=Position(x + radius, y), layer=DIM_LAYER, width=0.15, fill="none")
    )
    fp.graphicItems.append(
        FpText(
            type="user", text=text, position=Position(x, y),
            layer=DIM_LAYER, effects=Effects(font=Font(height=1.3, width=1.3, thickness=0.2)),
        )
    )


# ---------------------------------------------------------------------
# 2) Footprint
# ---------------------------------------------------------------------
def build_footprint() -> Footprint:
    fp = Footprint.create_new(
        library_id=f"{FOOTPRINT_LIB}:{FOOTPRINT_NAME}",
        value=FOOTPRINT_NAME,
        type="through_hole",
        reference="U**",
    )

    # Platine: 107 x 42mm (von Mal vorgegeben). Hoehe 22mm nur als Notiz
    # relevant (Zaehlrohr-Bauhoehe), nicht Teil der 2D-Geometrie.
    board_w, board_h = 107.0, 42.0
    pitch = 2.54

    # --- Stecker: 3 Pins, 2.54mm Raster, GESCHAETZTE Position rechts,
    # vertikal zentriert (aus Fotoverhaeltnis, nicht gemessen) ---
    conn_x = board_w - 6.0
    conn_span = (len(J1) - 1) * pitch
    conn_y0 = (board_h - conn_span) / 2

    for num, net in J1.items():
        y = conn_y0 + (num - 1) * pitch
        fp.pads.append(
            Pad(
                number=f"J1.{num}",
                type="thru_hole",
                shape="rect" if num == 1 else "circle",
                position=Position(conn_x, y),
                size=Position(1.6, 1.6),
                drill=DrillDefinition(diameter=1.0),
                layers=["*.Cu", "*.Mask"],
            )
        )

    # --- 4 Befestigungsloecher (Eckbereich), Position aus Fotoverhaeltnis geschaetzt ---
    hole_inset = 6.0
    mount_positions = [
        (hole_inset, hole_inset),
        (board_w - hole_inset, hole_inset),
        (hole_inset, board_h - hole_inset),
        (board_w - hole_inset, board_h - hole_inset),
    ]
    for i, (x, y) in enumerate(mount_positions, start=1):
        fp.pads.append(
            Pad(
                number=f"MP{i}",
                type="np_thru_hole",
                shape="circle",
                position=Position(x, y),
                size=Position(3.2, 3.2),
                drill=DrillDefinition(diameter=3.2),
                layers=["*.Cu", "*.Mask"],
            )
        )

    # --- Platinenumriss ---
    fp.graphicItems.append(
        FpRect(start=Position(0, 0), end=Position(board_w, board_h), layer="F.SilkS", width=0.2, fill="none")
    )
    fp.graphicItems.append(
        FpRect(
            start=Position(-2, -2), end=Position(board_w + 2, board_h + 2),
            layer="F.CrtYd", width=0.05, fill="none",
        )
    )

    for item in fp.graphicItems:
        if isinstance(item, FpText) and item.type == "reference":
            item.text = "REF**"
            item.position = Position(board_w / 2, -3.5)
            item.layer = "F.SilkS"
        elif isinstance(item, FpText) and item.type == "value":
            item.text = FOOTPRINT_NAME
            item.position = Position(board_w / 2, board_h + 3.5)
            item.layer = "F.Fab"

    # --- Logo + grosser HIGH VOLTAGE-Warnhinweis darunter (F.SilkS, wie gewuenscht) ---
    logo_x, logo_y = board_w / 2, board_h / 2 - 4
    add_logo(fp, x=logo_x, y=logo_y)
    fp.graphicItems.append(
        FpText(
            type="user",
            text="HIGH VOLTAGE",
            position=Position(logo_x, logo_y + 6),
            layer="F.SilkS",
            effects=Effects(font=Font(height=3.0, width=3.0, thickness=0.4)),
        )
    )

    # --- Bemassung (Dwgs.User) ---
    add_dim_h(fp, 0, board_w, y=board_h + 8, label='107.0mm (PCB)')
    add_dim_v(fp, 0, board_h, x=-6, label='42.0mm (PCB)')
    add_dim_h(
        fp, 0, board_w, y=-8,
        label='Stecker- und Lochposition geschaetzt (nicht gemessen) -- Hoehe 22mm beachten',
        text_h=1.0,
    )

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
