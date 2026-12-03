from cadquery import Solid, Face, Workplane
from cadquery.occ_impl import shapes
from typing import List
from pathlib import Path
import cadquery as cq
import time

from cq_svg import svg_pattern
from functools import reduce

_show = globals().get("show_object", lambda *args, **kwargs: print("show disabled"))


def show_object(shape: cq.Shape, name: str):
    return _show(shape, name)


def loft_faces(f1: Face, f2: Face) -> Solid:
    solid = cq.Solid.makeLoft([f1.outerWire(), f2.outerWire()])
    for inner1, inner2 in zip(f1.innerWires(), f2.innerWires()):
        solid_inner = cq.Solid.makeLoft([inner1, inner2])
        solid = solid.cut(solid_inner)
    return solid


def loftz(f: Face, d: float):
    return loft_faces(f, f.translate(cq.Vector(0, 0, d)))


def cut(subject: Workplane, tool: Solid):
    return subject.cut(tool)


def fuse(subject: Workplane, tool: Solid):
    return subject.union(tool)


def main(svg_file: Path):
    scale = (88.9 * 0.95, 63.5 * 0.95)
    tile = (1, 1)
    height = 1

    print("creating faces")
    faces = svg_pattern(
        svg_file,
        scale=scale,
        density=10,
        repeat=tile,
        thickness=0.01,
    )

    reverse = False

    # face_solids = [loftz(f.translate((0, 0, 0.01)), -0.1) for f in faces]
    print("creating solids")
    face_solids = [f.translate((0, 0, 0)).thicken(height) for f in faces]

    print("cuting block")
    back_place = cq.Workplane("XY").rect(*scale).extrude(height)
    solid = reduce(fuse, face_solids, back_place).rotate((0, 0, 0), (0, 1, 0), 180)

    stl_file = (
        f"/workspaces/cqsvg/stl_files/{'{}'}_{int(time.time())}_{svg_file.stem}.stl"
    )
    print(stl_solid := stl_file.format("solid"))
    print(stl_face := stl_file.format("face"))
    cq.exporters.export(solid, stl_solid)
    cq.exporters.export(cq.Compound.makeCompound(faces), stl_face)

    show_object(solid, name="solid")
    show_object(faces, name="faces")


def cqeditor():
    import traceback

    svg_file = Path("/workspaces/cqsvg/patterns/blobs.svg")
    try:
        main(svg_file)
    except Exception as e:
        print(traceback.print_exc())


if __name__ == "__cq_main__":
    cqeditor()

if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("-i", type=str)
    args = p.parse_args()
    main(Path(args.i))
