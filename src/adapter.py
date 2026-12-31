"""ARCTIC P12 (120 x 25 mm) in place of the blower of Tenstorrent's Active Cooling Kit TX-01001.

The kit's plastic duct stays on the card. This part replaces the blower and its steel plate and
reuses the plate's three screws. DRAFT: PHOTO values are solved from three photographs together, with
the overall scale set by plate_w (measure hole 1 to hole 3: 89.7 mm here);
GUESS values were not visible in any photograph.

Kit frame: x from the PCIe-side edge, d = distance from the plate's card-side edge.
Model frame (as printed, fan face on the bed): X = x, Y = up from the plate into the duct, Z = TOP - d.
Check: cad model dfm "$ID" --process printing --technology fdm --material petg
"""
import build123d as bd
from cad import model

# Steel plate, card-side half
PLATE_W = model.param("plate_w", 97.0, min=85, max=110, unit="mm")  # PHOTO
NARROW_W = model.param("narrow_w", 70.2, min=60, max=85, unit="mm")  # PHOTO
BEND_D = model.param("bend_d", 52.0, min=40, max=65, unit="mm")  # PHOTO card edge to the bend
HOLE_1 = model.param("hole_1", 3.9, min=2, max=10, unit="mm")  # PHOTO
HOLE_2 = model.param("hole_2", 35.3, min=20, max=60, unit="mm")  # PHOTO
HOLE_3 = model.param("hole_3", 93.6, min=70, max=108, unit="mm")  # PHOTO
HOLE_D = model.param("hole_d", 7.4, min=3, max=15, unit="mm")  # PHOTO card edge to hole centres
WING_D0, WING_D1 = 13.9, 43.0  # PHOTO 13.9 and 37.6; 43 keeps the wing printable without support

# Nose that enters the duct where the blower outlet was (outside sizes)
NOSE_X = model.param("nose_x", 4.0, min=0, max=20, unit="mm")  # PHOTO
NOSE_W = model.param("nose_w", 60.0, min=40, max=75, unit="mm")  # PHOTO
NOSE_H = model.param("nose_h", 31.0, min=20, max=38, unit="mm")  # GUESS above the plate
NOSE_L = model.param("nose_l", 12.0, min=0, max=25, unit="mm")  # GUESS insertion past the bend

# Fan (ARCTIC spec sheet)
FAN, FAN_PITCH = 120.0, 105.0
FAN_X = model.param("fan_x", 48.5, min=20, max=80, unit="mm")
FAN_Y = model.param("fan_y", 18.0, min=0, max=60, unit="mm")

# Print
PLATE_T = 3.0
SEAT_T = 1.5  # plastic left under each screw head; the steel is about 1 mm
WALL = 2.4
LOFT = model.param("loft", 60.0, min=50, max=120, unit="mm")
FLANGE = 4.0
SCREW, SCREW_HEAD = 4.0, 7.2
EDGE = 1.5  # wider than the steel, so the end screw seats stay closed

TOP = FLANGE + LOFT + BEND_D
NECK = FLANGE + LOFT
HOLES = (HOLE_1, HOLE_2, HOLE_3)


def rounded(z, x0, x1, y0, y1, radius):
    return bd.Plane.XY.offset(z) * bd.Pos((x0 + x1) / 2, (y0 + y1) / 2) * bd.RectangleRounded(x1 - x0, y1 - y0, radius)


def plate():
    """Card-side half of the steel plate, its duct face on y=0, with a 45-degree run-in to the funnel."""
    w = PLATE_W + EDGE
    outline = [(-EDGE, 0), (w, 0), (w, WING_D0), (NARROW_W, WING_D1), (NARROW_W, BEND_D),
               (NARROW_W - 14, BEND_D + 16), (12, BEND_D + 16), (-EDGE, BEND_D)]
    face = bd.Plane.XZ * bd.Polygon(*[(x, TOP - d) for x, d in outline], align=None)
    return bd.extrude(face, PLATE_T, dir=(0, -1, 0))


def bar(x, y, z, dia, length):
    return bd.Pos(x, y, z) * bd.Rot(90, 0, 0) * bd.Cylinder(dia / 2, length)


def adapter_body():
    x0, x1 = NOSE_X, NOSE_X + NOSE_W
    out_n = (x0, x1, -PLATE_T, NOSE_H)
    in_n = (x0 + WALL, x1 - WALL, 0, NOSE_H - WALL)
    fan = lambda r: (FAN_X - r, FAN_X + r, FAN_Y - r, FAN_Y + r)
    up = (0, 0, 1)

    body = bd.Pos(FAN_X, FAN_Y, FLANGE / 2) * bd.Box(FAN, FAN, FLANGE)
    body += bd.loft([rounded(FLANGE, *fan(57 + WALL), 42), rounded(NECK, *out_n, 2.5)], ruled=True)
    body += bd.extrude(rounded(NECK, *out_n, 2.5), NOSE_L, dir=up)
    body += plate()
    body -= bd.extrude(rounded(0, *fan(57), 40), FLANGE, dir=up)
    body -= bd.loft([rounded(FLANGE, *fan(57), 40), rounded(NECK, *in_n, 1)], ruled=True)
    body -= bd.extrude(rounded(NECK, *in_n, 1), NOSE_L + 0.01, dir=up)
    for x in HOLES:
        body -= bar(x, -PLATE_T / 2, TOP - HOLE_D, SCREW, PLATE_T + 1)
        body -= bar(x, -SEAT_T - 10, TOP - HOLE_D, SCREW_HEAD, 20)
    for sx in (-1, 1):
        for sy in (-1, 1):
            body -= bd.Pos(FAN_X + sx * FAN_PITCH / 2, FAN_Y + sy * FAN_PITCH / 2, FLANGE / 2) * bd.Cylinder(2.25, FLANGE + 1)
    ends = min(HOLE_1, PLATE_W - HOLE_3) + EDGE - SCREW_HEAD / 2
    assert ends >= 1.2, f"only {ends:.1f} mm of plastic beside an end screw seat"
    assert len(body.solids()) == 1, f"{len(body.solids())} solids"
    return finish(body, "p12_adapter")


def finish(body, label):
    from bd_materials import plastics
    from bd_materials.processes import fdm

    body.material = plastics.petg(process=fdm(layer_height_mm=0.2))
    body.label = label
    body.color = "#D9622B"
    return body


@model
def adapter():
    return adapter_body()


if __name__ == "__main__":
    adapter()
