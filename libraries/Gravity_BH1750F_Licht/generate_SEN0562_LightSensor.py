"""
Erzeugt Schematic-Symbol (.kicad_sym) und Footprint (.kicad_mod) fuer den
DFRobot Gravity Wasserdichten I2C-Lichtsensor (SEN0562, BH1750FVI).

Quelle: https://wiki.dfrobot.com/sen0562/#tech_specs
  - Chip: BH1750FVI (I2C Ambient Light Sensor)
  - Versorgung: 5V (Gravity-Modul mit Onboard-Regulator)
  - Schutzart: IP68, M25x1.5-Gewinde, 1m Kabel
  - Stecker: 4-polige Steckerleiste, 2.54mm Raster (laut Mal: "Der Stecker
    entspricht einer 4poligen Steckerleiste (2.54mm)")
  - Pinbelegung aus dem Foto, oben->unten: SDA (gruen), SCL (gelb),
    GND (blau), VCC (rot)

Hinweis (Tipp gemaess Malls Praeferenz "Normstecker nicht neu zeichnen"):
Ein reiner 4-poliger 2.54mm-Header OHNE weitere Mechanik entspricht exakt
KiCads Standard-Footprint "PinHeader_1x04_P2.54mm_Vertical"
(Bibliothek Connector_PinHeader_2.54mm). Da die generischen Pin-1..4-Namen
dort nicht sensor-spezifisch sind, wird hier trotzdem ein eigenes Symbol mit
sprechenden Pin-Namen (SDA/SCL/GND/VCC) sowie ein mechanisch identischer,
eigener Footprint erzeugt.

Erzeugt mit kiutils (pip install kiutils --break-system-packages).
"""

from kiutils.symbol import SymbolLib, Symbol, SymbolPin, SyRect, Property
from kiutils.items.common import Position, Effects, Font, Stroke, Fill
from kiutils.footprint import Footprint, Pad, DrillDefinition
from kiutils.items.fpitems import FpLine, FpText, FpRect, FpCircle

LIB_NAME = "SEN0562_LightSensor"
SYMBOL_ID = "SEN0562_LightSensor"
FOOTPRINT_LIB = "SEN0562_LightSensor_Footprints"
FOOTPRINT_NAME = "SEN0562_LightSensor"

# Pin-Belegung, oben -> unten (Foto): SDA, SCL, GND, VCC
J1 = {
    1: "SDA",
    2: "SCL",
    3: "GND",
    4: "VCC",
}


def electrical_type(net: str) -> str:
    if net == "GND":
        return "power_in"
    if net == "VCC":
        return "power_in"
    if net == "SCL":
        return "input"   # I2C-Takt, vom Master getrieben
    return "bidirectional"  # SDA (I2C-Datenleitung)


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

    n_pins = len(J1)
    pitch = 2.54
    half_w = 10.16  # mm, reine Optik
    body_height = (n_pins - 1) * pitch + pitch  # etwas Luft
    half_h = body_height / 2
    pin_len = 5.08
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

    # Alle 4 Pins links, von oben (Pin1=SDA) nach unten (Pin4=VCC)
    for num, net in J1.items():
        y = top_y - (num - 1) * pitch
        sym.pins.append(
            SymbolPin(
                electricalType=electrical_type(net),
                graphicalStyle="line",
                position=Position(-half_w - pin_len, y, 0),
                length=pin_len,
                name=net,
                number=f"{num}",
            )
        )

    return sym


def build_symbol_lib() -> SymbolLib:
    lib = SymbolLib(version="20211014", generator="generate_SEN0562_LightSensor")
    lib.symbols.append(build_symbol())
    return lib


# ---------------------------------------------------------------------
# Hilfsfunktionen: einfache Bemassungslinien + Logo, auf Dwgs.User
# Achtung Layer-Name im .kicad_mod-Dateiformat: "User.Drawings" ist nur der
# Anzeigename in der KiCad-Oberflaeche. Der interne/kanonische Layer-String
# lautet "Dwgs.User".
# ---------------------------------------------------------------------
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
# 2) Footprint: 1x4 THT-Stiftleiste, vertikal, 0.1" (2.54mm) Raster.
#    Mechanisch identisch zum KiCad-Standard "PinHeader_1x04_P2.54mm_Vertical".
#    Kein Platinenumriss/keine Befestigungsloecher, da es sich um einen
#    kabelgebundenen Sensorkopf handelt, nicht um ein Breakout-Board.
# ---------------------------------------------------------------------
def build_footprint() -> Footprint:
    fp = Footprint.create_new(
        library_id=f"{FOOTPRINT_LIB}:{FOOTPRINT_NAME}",
        value=FOOTPRINT_NAME,
        type="through_hole",
        reference="U**",
    )

    pitch = 2.54
    n_pins = len(J1)
    pad_size = 1.7
    drill = 1.0

    x = 0.0
    for num, net in J1.items():
        y = (num - 1) * pitch
        is_pin1 = num == 1
        fp.pads.append(
            Pad(
                number=f"{num}",
                type="thru_hole",
                shape="rect" if is_pin1 else "circle",
                position=Position(x, y),
                size=Position(pad_size, pad_size),
                drill=DrillDefinition(diameter=drill),
                layers=["*.Cu", "*.Mask"],
            )
        )

    row_span = (n_pins - 1) * pitch
    margin = 1.5

    fp.graphicItems.append(
        FpRect(
            start=Position(-pad_size, -margin),
            end=Position(pad_size, row_span + margin),
            layer="F.SilkS",
            width=0.12,
            fill="none",
        )
    )
    fp.graphicItems.append(
        FpRect(
            start=Position(-pad_size - 0.5, -margin - 0.5),
            end=Position(pad_size + 0.5, row_span + margin + 0.5),
            layer="F.CrtYd",
            width=0.05,
            fill="none",
        )
    )

    # create_new() legt bereits Referenz-/Wert-Texte an -> nur repositionieren
    for item in fp.graphicItems:
        if isinstance(item, FpText) and item.type == "reference":
            item.text = "REF**"
            item.position = Position(0, -margin - 2.0)
            item.layer = "F.SilkS"
        elif isinstance(item, FpText) and item.type == "value":
            item.text = FOOTPRINT_NAME
            item.position = Position(0, row_span + margin + 2.0)
            item.layer = "F.Fab"

    # --- Bemassung (Dwgs.User) ---
    add_dim_v(fp, 0, row_span, x=-5, label=f"{row_span:.2f}mm (3x 2.54)")
    add_dim_h(
        fp, -pad_size, pad_size, y=row_span + margin + 5,
        label="Raster 2.54mm, Pin1 (SDA) oben",
        text_h=0.8,
    )

    # --- Logo ---
    add_logo(fp, x=4.5, y=row_span / 2)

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
