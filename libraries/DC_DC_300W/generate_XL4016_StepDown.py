"""
Erzeugt Schematic-Symbol (.kicad_sym) und einen bewusst GROSSZUEGIGEN
Footprint (.kicad_mod) fuer das XL4016 High-Power Step-Down Modul (300W,
DC-DC CC/CV), z.B. RBS10566 (Roboter-Bausatz.de) / baugleiche China-Module.

Quellen (von Mal hochgeladen):
- RBS10566.pdf / RBS10566-XL4016-Spannungswandler.pdf: uebereinstimmend
  65 x 47 x 22mm (L x B x H). Anschlussplan zeigt die 4-polige Schraub-
  klemme von oben nach unten: IN+, IN-, OUT-, OUT+.
- xl4016-...webp: bestaetigt Eingang 7-40V, Ausgang 0-9A (bzw. lt. PDF bis 8A).
- Top_2.webp (46.5 x 65 x 37/47/20mm, je nach Verkaeufer-Bemassung):
  leichte Abweichungen zu den 65x47x22mm der PDFs -- vermutlich nur
  unterschiedliche Rundung/Messmethode verschiedener Verkaeufer. Hier
  werden die PDF-Werte (65x47x22mm) verwendet, da sie in BEIDEN
  Roboter-Bausatz-Dokumenten uebereinstimmen.

WICHTIG -- bewusst KEINE Praezisionsmessung (im Gegensatz zu den bisherigen
Boards): Mal wollte hier ausdruecklich einen GROSSZUEGIGEN Footprint, da
die Kuehlkoerper oben/unten ueber die Platine hinausragen und Platz
brauchen. Folgende Werte sind daher PLAUSIBLE ANNAHMEN, keine Messungen:
- Klemmenraster 5.0mm (typisch fuer diese blauen Schraubklemmenbloecke,
  z.B. KF128/KF301-5.0 -- NICHT gemessen, bitte am realen Bauteil pruefen)
- Position/Einrueckung der Klemme und der 4 Befestigungsloecher: aus dem
  Fotoverhaeltnis grob geschaetzt
- Courtyard: bewusst grosszuegig ueberdimensioniert (siehe unten), um
  Luftraum fuer die ueberstehenden Kuehlkoerper-Rippen freizuhalten --
  KEIN Versuch, deren exakte Kontur nachzubilden.

Erzeugt mit kiutils (pip install kiutils --break-system-packages).
"""

from kiutils.symbol import SymbolLib, Symbol, SymbolPin, SyRect, Property
from kiutils.items.common import Position, Effects, Font, Stroke, Fill
from kiutils.footprint import Footprint, Pad, DrillDefinition
from kiutils.items.fpitems import FpLine, FpText, FpRect, FpCircle

LIB_NAME = "XL4016_StepDown"
SYMBOL_ID = "XL4016_StepDown"
FOOTPRINT_LIB = "XL4016_StepDown_Footprints"
FOOTPRINT_NAME = "XL4016_StepDown"

# --- Anschluesse: 4-polige Schraubklemme, oben->unten (Anschlussplan-PDF) ---
J1 = {
    1: "IN_PLUS", 2: "IN_MINUS", 3: "OUT_MINUS", 4: "OUT_PLUS",
}


def electrical_type(net: str) -> str:
    if net in ("IN_PLUS", "IN_MINUS"):
        return "power_in"
    return "power_out"  # OUT_PLUS, OUT_MINUS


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
    half_w = 15.24
    top_y = (len(J1) - 1) * pitch / 2 + pitch

    sym.graphicItems.append(
        SyRect(
            start=Position(-half_w, top_y),
            end=Position(half_w, -top_y),
            stroke=Stroke(width=0.254),
            fill=Fill(type="background"),
        )
    )

    # Alle 4 Pins links, oben (IN+) -> unten (OUT+), wie am Anschlussplan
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
    lib = SymbolLib(version="20211014", generator="generate_XL4016_StepDown")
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
# 2) Footprint: bewusst GROSSZUEGIG, wegen ueberstehender Kuehlkoerper.
# ---------------------------------------------------------------------
def build_footprint() -> Footprint:
    fp = Footprint.create_new(
        library_id=f"{FOOTPRINT_LIB}:{FOOTPRINT_NAME}",
        value=FOOTPRINT_NAME,
        type="through_hole",
        reference="U**",
    )

    # Platine: 65 x 47mm (beide PDFs uebereinstimmend). Hoehe 22mm nur als
    # Notiz relevant (3D/Gehaeuse-Clearance), nicht Teil der 2D-Geometrie.
    board_w, board_h = 65.0, 47.0

    # --- Schraubklemme: 4 Pins, GESCHAETZTES 5.0mm-Raster (nicht gemessen) ---
    term_pitch = 5.0
    term_x = 4.0  # mm von der linken Kante (geschaetzt)
    term_span = (len(J1) - 1) * term_pitch
    term_y0 = (board_h - term_span) / 2  # vertikal zentriert angenommen

    for num, net in J1.items():
        y = term_y0 + (num - 1) * term_pitch
        fp.pads.append(
            Pad(
                number=f"J1.{num}",
                type="thru_hole",
                shape="rect" if num == 1 else "circle",
                position=Position(term_x, y),
                size=Position(2.2, 2.2),
                drill=DrillDefinition(diameter=1.3),
                layers=["*.Cu", "*.Mask"],
            )
        )

    # --- 4 Befestigungsloecher (Eckbereich), M3-Freiraum, Position geschaetzt ---
    hole_inset = 5.0  # mm von den Kanten (geschaetzt aus dem Fotoverhaeltnis)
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
                size=Position(3.4, 3.4),
                drill=DrillDefinition(diameter=3.4),
                layers=["*.Cu", "*.Mask"],
            )
        )

    # --- Platinenumriss ---
    fp.graphicItems.append(
        FpRect(start=Position(0, 0), end=Position(board_w, board_h), layer="F.SilkS", width=0.2, fill="none")
    )

    # --- GROSSZUEGIGER Courtyard: bewusst deutlich ueber die Platine hinaus,
    # um Luftraum fuer die ueber die Kanten hinausragenden Kuehlkoerper-
    # Rippen (oben/unten) und Klemmen-/Poti-Zugaenglichkeit (links/rechts)
    # freizuhalten. Werte sind Sicherheitsmarge, keine Messung. ---
    margin_top_bottom = 10.0  # mm zusaetzlich fuer Kuehlkoerper-Ueberstand
    margin_left_right = 6.0   # mm zusaetzlich fuer Klemmen/Trimmer-Zugriff
    fp.graphicItems.append(
        FpRect(
            start=Position(-margin_left_right, -margin_top_bottom),
            end=Position(board_w + margin_left_right, board_h + margin_top_bottom),
            layer="F.CrtYd", width=0.05, fill="none",
        )
    )

    # --- Trimmer-Potis (nur Silkscreen-Hinweis, keine elektrischen Pins) ---
    for label, x in (("VOLT", board_w - 14), ("CURR", board_w - 6)):
        fp.graphicItems.append(
            FpCircle(
                center=Position(x, board_h / 2), end=Position(x + 3, board_h / 2),
                layer="F.SilkS", width=0.15, fill="none",
            )
        )
        fp.graphicItems.append(
            FpText(
                type="user", text=label, position=Position(x, board_h / 2 + 6),
                layer="F.SilkS", effects=Effects(font=Font(height=1.2, width=1.2, thickness=0.15)),
            )
        )

    for item in fp.graphicItems:
        if isinstance(item, FpText) and item.type == "reference":
            item.text = "REF**"
            item.position = Position(board_w / 2, -margin_top_bottom - 3)
            item.layer = "F.SilkS"
        elif isinstance(item, FpText) and item.type == "value":
            item.text = FOOTPRINT_NAME
            item.position = Position(board_w / 2, board_h + margin_top_bottom + 3)
            item.layer = "F.Fab"

    # --- Bemassung (Dwgs.User) ---
    add_dim_h(fp, 0, board_w, y=board_h + margin_top_bottom + 8, label='65.0mm (PCB)')
    add_dim_v(fp, 0, board_h, x=-margin_left_right - 4, label='47.0mm (PCB)')
    add_dim_h(
        fp, -margin_left_right, board_w + margin_left_right, y=-margin_top_bottom - 8,
        label='Courtyard grosszuegig: +6mm L/R, +10mm oben/unten (Kuehlkoerper!) -- Hoehe 22mm beachten',
        text_h=1.0,
    )

    # --- Logo ---
    add_logo(fp, x=board_w / 2, y=board_h / 2)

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
