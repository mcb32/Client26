"""
Erzeugt Schematic-Symbol (.kicad_sym) und Footprint (.kicad_mod) fuer das
BMx280-Breakout (GY-BM(P/E)280), 1x6-Pin-Stiftleiste im 0.1"-Raster,
horizontal am unteren Platinenrand.

Board-Masse (15.5 x 12.0 mm) von Mal per Messung angegeben. Pin-Pitch,
Pad-Reihen-Position und Pin-Reihenfolge per Bildanalyse aus dem Foto
"sen-08-023-4-bme280-...-bme280.jpg" (GY-BM E/P280-Beschriftung) vermessen:
Pitch 2.54mm bestaetigt, Pad-Reihe ca. 1.4mm von der Beschriftungskante,
Reihe horizontal und mittig (~1.4mm Rand je Seite). WICHTIG: die 1.4mm-Werte
sind aus dem Foto abgeschaetzt (Pixel-Skalierung), nicht mit Messschieber
verifiziert -- vor der Fertigung gegenpruefen!

Erzeugt mit kiutils (pip install kiutils --break-system-packages).
"""

from kiutils.symbol import SymbolLib, Symbol, SymbolPin, SyRect, Property
from kiutils.items.common import Position, Effects, Font, Stroke, Fill
from kiutils.footprint import Footprint, Pad, DrillDefinition
from kiutils.items.fpitems import FpLine, FpText, FpRect, FpCircle

LIB_NAME = "BMx280_Breakout"
SYMBOL_ID = "BMx280_Breakout"
FOOTPRINT_LIB = "BMx280_Breakout_Footprints"
FOOTPRINT_NAME = "BMx280_Breakout"

# --- Pin-Belegung, links->rechts wie auf dem Foto (GY-BM E/P280) ---
# EIN Header, horizontale Reihe, kein J2.
J1 = {
    1: "SDO", 2: "CSB", 3: "SDA", 4: "SCL", 5: "GND", 6: "VCC",
}


def electrical_type(net: str) -> str:
    if net in ("GND", "VCC"):
        return "power_in"
    if net in ("SCL", "CSB"):
        return "input"   # von Master getrieben (Takt / Chip-Select)
    return "bidirectional"  # SDA (I2C-Datenleitung), SDO (I2C-Adresse/SPI-MISO)


# ---------------------------------------------------------------------
# 1) Schematic-Symbol
# ---------------------------------------------------------------------
def build_symbol() -> Symbol:
    sym = Symbol.create_new(
        id=SYMBOL_ID,
        reference="U",
        value=SYMBOL_ID,
        footprint=f"{FOOTPRINT_LIB}:{FOOTPRINT_NAME}_TopView",
    )
    sym.pinNumbers = True
    sym.pinNames = True

    n_pins = len(J1)
    body_height = 10.16  # mm, reine Optik im Schematic (4 x pitch)
    half_h = body_height / 2
    half_w = 12.7  # mm
    pin_len = 5.08
    pitch = 2.54
    top_y = (n_pins - 1) * pitch / 2

    # Koerper (Rechteck)
    sym.graphicItems.append(
        SyRect(
            start=Position(-half_w, half_h),
            end=Position(half_w, -half_h),
            stroke=Stroke(width=0.254),
            fill=Fill(type="background"),
        )
    )

    # Alle 6 Pins links, von oben (Pin 1 = SDO) nach unten (Pin 6 = VCC)
    for num, net in J1.items():
        y = top_y - (num - 1) * pitch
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
    lib = SymbolLib(version="20211014", generator="generate_BMx280_Board")
    lib.symbols.append(build_symbol())
    return lib


# ---------------------------------------------------------------------
# Hilfsfunktionen: einfache Bemassungslinien + Logo, auf Dwgs.User
# (kiutils 1.4.8 kann echte KiCad-"dimension"-Objekte in Footprints noch
# nicht parsen -> stattdessen simple Linien/Texte, die jede KiCad-Version
# problemlos liest)
# ---------------------------------------------------------------------
# Achtung Layer-Name im .kicad_mod-Dateiformat: "User.Drawings" ist nur der
# Anzeigename in der KiCad-Oberflaeche. Der interne/kanonische Layer-String
# lautet "Dwgs.User".
DIM_LAYER = "Dwgs.User"


def add_dim_h(fp, x1, x2, y, label, tick=0.6, width=0.1, text_h=1.0):
    fp.graphicItems.append(FpLine(start=Position(x1, y), end=Position(x2, y), layer=DIM_LAYER, width=width))
    for x in (x1, x2):
        fp.graphicItems.append(
            FpLine(start=Position(x, y - tick / 2), end=Position(x, y + tick / 2), layer=DIM_LAYER, width=width)
        )
    fp.graphicItems.append(
        FpText(
            type="user",
            text=label,
            position=Position((x1 + x2) / 2, y - text_h - 0.4),
            layer=DIM_LAYER,
            effects=Effects(font=Font(height=text_h, width=text_h, thickness=0.15)),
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
            type="user",
            text=label,
            position=Position(x - text_h - 0.4, (y1 + y2) / 2, 90),
            layer=DIM_LAYER,
            effects=Effects(font=Font(height=text_h, width=text_h, thickness=0.15)),
        )
    )


def add_logo(fp, x, y, radius=1.2, text="CZ"):
    fp.graphicItems.append(
        FpCircle(
            center=Position(x, y),
            end=Position(x + radius, y),
            layer=DIM_LAYER,
            width=0.1,
            fill="none",
        )
    )
    fp.graphicItems.append(
        FpText(
            type="user",
            text=text,
            position=Position(x, y),
            layer=DIM_LAYER,
            effects=Effects(font=Font(height=0.8, width=0.8, thickness=0.12)),
        )
    )


# ---------------------------------------------------------------------
# 2) Footprint: 1x6 THT-Stiftleiste, HORIZONTAL am unteren Rand,
#    0.1" Raster. Masse per Foto vermessen (siehe Modul-Docstring).
# ---------------------------------------------------------------------
def build_footprint(mirror_x: bool = False, name_suffix: str = "") -> Footprint:
    """
    mirror_x=False: Ansicht wie auf dem Foto vermessen (Unterseite, ohne
                     Bauteile, Beschriftung normal lesbar).
    mirror_x=True:  Ansicht von der Bestueckungsseite (Oberseite, mit den
                     Chips) -- X-Achse gespiegelt, Y unveraendert. Das ist
                     die fuer KiCad uebliche Blickrichtung (F.SilkS/F.Cu).
    """
    fp_name = FOOTPRINT_NAME + name_suffix
    fp = Footprint.create_new(
        library_id=f"{FOOTPRINT_LIB}:{fp_name}",
        value=fp_name,
        type="through_hole",
        reference="U**",
    )

    board_w, board_h = 15.5, 12.0  # mm, von Mal gemessen
    pitch = 2.54
    n_pins = len(J1)

    # Pinreihe horizontal, mittig, ca. 1.4mm Randabstand je Seite (aus Foto)
    row_span = (n_pins - 1) * pitch  # 12.7mm
    x_start = (board_w - row_span) / 2  # ca. 1.4mm
    # Pad-Reihe ca. 1.4mm von der unteren (Beschriftungs-)Kante entfernt (aus Foto)
    y_row = board_h - 1.4

    def mx(x):
        return board_w - x if mirror_x else x

    for num, net in J1.items():
        x = mx(x_start + (num - 1) * pitch)
        is_pin1 = num == 1
        fp.pads.append(
            Pad(
                number=f"J1.{num}",
                type="thru_hole",
                shape="rect" if is_pin1 else "circle",
                position=Position(x, y_row),
                size=Position(1.3, 1.3),
                drill=DrillDefinition(diameter=0.8),
                layers=["*.Cu", "*.Mask"],
            )
        )

    fp.graphicItems.append(
        FpRect(
            start=Position(0, 0),
            end=Position(board_w, board_h),
            layer="F.SilkS",
            width=0.15,
            fill="none",
        )
    )
    fp.graphicItems.append(
        FpRect(
            start=Position(-0.5, -0.5),
            end=Position(board_w + 0.5, board_h + 0.5),
            layer="F.CrtYd",
            width=0.05,
            fill="none",
        )
    )

    # create_new() legt bereits Referenz-/Wert-Texte an -> nur repositionieren
    for item in fp.graphicItems:
        if isinstance(item, FpText) and item.type == "reference":
            item.text = "REF**"
            item.position = Position(board_w / 2, -2.0)
            item.layer = "F.SilkS"
        elif isinstance(item, FpText) and item.type == "value":
            item.text = fp_name
            item.position = Position(board_w / 2, board_h + 2.0)
            item.layer = "F.Fab"

    # --- Bemassung (Dwgs.User) ---
    add_dim_h(fp, 0, board_w, y=board_h + 5, label='15.5mm')
    add_dim_v(fp, 0, board_h, x=-3, label='12.0mm')
    add_dim_v(fp, y_row, board_h, x=board_w + 2.5, label='~1.4mm (Foto)')
    # Pin-1-Hinweis: welcher Netzname physisch links liegt, haengt von
    # mirror_x ab -- als Klartext-Hinweis mit ins Footprint schreiben.
    pin1_side = "rechts" if mirror_x else "links"
    add_dim_h(
        fp, 0, board_w, y=-4,
        label=f"Ansicht {'Bestueckungsseite' if mirror_x else 'Unterseite'}: "
              f"Pin1 ({J1[1]}) {pin1_side}",
        text_h=0.8,
    )

    # --- Logo ---
    add_logo(fp, x=board_w / 2, y=board_h / 2 - 1)

    return fp


if __name__ == "__main__":
    import os

    os.makedirs(f"{FOOTPRINT_LIB}.pretty", exist_ok=True)

    lib = build_symbol_lib()
    lib.to_file(f"{LIB_NAME}.kicad_sym")

    # Zwei Footprint-Varianten: wie vermessen (Unterseite) und gespiegelt
    # fuer die uebliche KiCad-Blickrichtung von der Bestueckungsseite.
    fp_bottom = build_footprint(mirror_x=False, name_suffix="_BottomView")
    fp_bottom.to_file(f"{FOOTPRINT_LIB}.pretty/{FOOTPRINT_NAME}_BottomView.kicad_mod")

    fp_top = build_footprint(mirror_x=True, name_suffix="_TopView")
    fp_top.to_file(f"{FOOTPRINT_LIB}.pretty/{FOOTPRINT_NAME}_TopView.kicad_mod")

    print("Fertig:")
    print(f"  {LIB_NAME}.kicad_sym")
    print(f"  {FOOTPRINT_LIB}.pretty/{FOOTPRINT_NAME}_BottomView.kicad_mod")
    print(f"  {FOOTPRINT_LIB}.pretty/{FOOTPRINT_NAME}_TopView.kicad_mod")
