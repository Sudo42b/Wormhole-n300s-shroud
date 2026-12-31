"""Wormhole n300s rear duct for one 120 x 25 mm fan (ARCTIC P12 Pro LN).

PROVISIONAL: every value marked MEASURE is scaled from Tenstorrent's cooling-kit
illustration, not from a drawing or a card. Replace it with a caliper reading.

Frame: fan face on z=0, air flows +Z into the card. +Y is the card's PCB side,
-X is its PCIe-finger side. The origin is the centre of the card's 99 x 39 rear end.
Check: cad model dfm "$ID" --process printing --technology fdm --material petg
"""
import build123d as bd
from cad import model

# Card rear end
CARD_W = 99.0  # official drawing
CARD_H = 39.0  # official drawing
OPEN_W = model.param("open_w", 95.0, min=60, max=99, unit="mm")  # MEASURE intake width
OPEN_BOTTOM = model.param("open_bottom", 1.0, min=0, max=10, unit="mm")  # MEASURE cover face to intake
TAB_H = model.param("tab_h", 12.0, min=6, max=20, unit="mm")  # MEASURE PCB face to tab's lower edge
TAB_W = model.param("tab_w", 51.0, min=30, max=99, unit="mm")  # MEASURE PCIe edge to first power connector
HOLE_1 = model.param("hole_1", 11.0, min=3, max=95, unit="mm")  # MEASURE PCIe edge to hole centre
HOLE_2 = model.param("hole_2", 28.0, min=3, max=95, unit="mm")  # MEASURE
HOLE_3 = model.param("hole_3", 45.0, min=3, max=95, unit="mm")  # MEASURE
HOLE_Y = model.param("hole_y", 6.0, min=2, max=18, unit="mm")  # MEASURE PCB face to hole centres
PLUG_L = model.param("plug_l", 40.0, min=15, max=80, unit="mm")  # MEASURE plug + cable bend behind the card

# Fan: 120 x 120 x 25 mm, 105 mm hole pitch (ARCTIC spec sheet)
FAN = 120.0
FAN_PITCH = 105.0
FAN_T = 25.0
FAN_DX = model.param("fan_dx", 0.0, min=-15, max=15, unit="mm")  # + moves the fan off the motherboard
FAN_DY = model.param("fan_dy", 0.0, min=-45, max=45, unit="mm")  # + moves the fan to the PCB side

# Print
WALL = model.param("wall", 2.4, min=1.6, max=5, unit="mm")
LOFT = model.param("loft", 60.0, min=40, max=120, unit="mm")
FLANGE = 4.0
PLATE = 4.0  # material under each M3 head
M3 = 3.4
M3_HEAD = 6.5
FAN_HOLE = 4.5

TOP = FLANGE + LOFT + PLUG_L
PCIE = -CARD_W / 2
PCB = CARD_H / 2
HOLES = [(PCIE + x, PCB - HOLE_Y) for x in (HOLE_1, HOLE_2, HOLE_3)]


def sections():
    """Neck interiors as (x0, x1, y0, y1): full-width low mouth, and the taller one behind the screw tab."""
    x0, y0 = -OPEN_W / 2, -CARD_H / 2 + OPEN_BOTTOM
    mouth = (x0, OPEN_W / 2, y0, PCB - TAB_H - WALL)  # wall stays below the power plugs
    tab = (x0, PCIE + TAB_W - WALL, y0, PCB - WALL)
    return mouth, tab


def rounded(z, x0, x1, y0, y1, grow, radius):
    w, h = x1 - x0 + 2 * grow, y1 - y0 + 2 * grow
    face = bd.Plane.XY.offset(z) * bd.Pos((x0 + x1) / 2, (y0 + y1) / 2) * bd.RectangleRounded(w, h, radius + grow)
    return face


def passage(grow):
    """The air path (grow=0) or its outside (grow=WALL)."""
    bore = (FAN_DX - 57, FAN_DX + 57, FAN_DY - 57, FAN_DY + 57)
    parts = []
    for s in sections():
        parts.append(bd.loft([rounded(FLANGE, *bore, grow, 40), rounded(FLANGE + LOFT, *s, grow, 2)], ruled=True))
        parts.append(bd.extrude(rounded(FLANGE + LOFT, *s, grow, 2), PLUG_L, dir=(0, 0, 1)))
    return parts


def ramp():
    """45-degree fill over the screw tab: prints without support and turns the air into the intake."""
    _, (x0, x1, _, y1) = sections()
    y_open, z = PCB - TAB_H, TOP - PLATE
    run = y1 - y_open
    yz = bd.Plane((x0 - 0.5, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    profile = yz * bd.Polygon((y_open, z), (y_open, TOP), (y1 + 0.5, TOP), (y1 + 0.5, z - run - 0.5), align=None)
    return bd.extrude(profile, x1 - x0 + 1, dir=(1, 0, 0))


def shroud_body():
    outer = bd.Pos(FAN_DX, FAN_DY, FLANGE / 2) * bd.Box(FAN, FAN, FLANGE)
    for p in passage(WALL):
        outer += p
    air = bd.Pos(FAN_DX, FAN_DY, FLANGE / 2) * bd.extrude(
        bd.Plane.XY.offset(-FLANGE / 2) * bd.RectangleRounded(114, 114, 40), FLANGE, dir=(0, 0, 1))
    for p in passage(0):
        air += p
    body = outer - (air - ramp())
    for x, y in HOLES:
        body -= bd.Pos(x, y, TOP - PLATE / 2) * bd.Cylinder(M3 / 2, PLATE + 1)
        body -= bd.Pos(x, y, TOP - PLATE - 15) * bd.Cylinder(M3_HEAD / 2, 30)
    for sx in (-1, 1):
        for sy in (-1, 1):
            body -= bd.Pos(FAN_DX + sx * FAN_PITCH / 2, FAN_DY + sy * FAN_PITCH / 2, FLANGE / 2) * bd.Cylinder(
                FAN_HOLE / 2, FLANGE + 1)

    assert len(body.solids()) == 1, "shroud is not one solid"
    for x, y in HOLES:  # a straight driver from the open fan side must reach every screw
        driver = bd.Pos(x, y, (TOP - PLATE) / 2) * bd.Cylinder(M3_HEAD / 2 - 0.05, TOP - PLATE - 0.1)
        hit = body & driver
        assert hit is None or sum(s.volume for s in hit.solids()) < 0.01, f"no driver access to screw at {x}, {y}"
    return finish(body, "shroud")


def finish(body, label):
    from bd_materials import plastics
    from bd_materials.processes import fdm

    body.material = plastics.petg(process=fdm(layer_height_mm=0.2))
    body.label = label
    body.color = "#D9622B"
    return body


@model
def shroud():
    return shroud_body()


@model
def fit_gauge():
    """The card-side 3 mm of the shroud, to test holes and outline before the full print."""
    cut = shroud_body() & (bd.Pos(0, 0, TOP - 1.5) * bd.Box(200, 200, 3))
    return finish(bd.Pos(0, 0, 3 - TOP) * cut.solids()[0], "fit_gauge")


@model
def installed():
    """Shroud with stand-ins for the card, the power plugs and the fan, for clearance checks."""
    card = bd.Pos(0, 0, TOP + 253 / 2) * bd.Box(CARD_W, CARD_H, 253)
    card.label, card.color = "card", "#5B6B8C"
    x0 = PCIE + TAB_W
    plugs = bd.Pos((x0 + CARD_W / 2) / 2, PCB - TAB_H / 2, TOP - PLUG_L / 2) * bd.Box(CARD_W / 2 - x0, TAB_H, PLUG_L)
    plugs.label, plugs.color = "power_plugs", "#222222"
    fan = bd.Pos(FAN_DX, FAN_DY, -FAN_T / 2) * (bd.Box(FAN, FAN, FAN_T) - bd.Cylinder(57, FAN_T))
    fan.label, fan.color = "fan", "#333333"
    return bd.Compound(children=[shroud().shape, card, plugs, fan])


if __name__ == "__main__":
    shroud()
    fit_gauge()
    installed()
