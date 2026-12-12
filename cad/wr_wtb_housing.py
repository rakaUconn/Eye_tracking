"""Parametric Wurth WR-WTB 1.00 mm female terminal housing (665 0xx 113 322).

Built with SolidCraft (https://pypi.org/project/solidcraft/). Run:
    pip install solidcraft
    python wr_wtb_housing.py            # exports 8 and 10 positions
    python wr_wtb_housing.py 6          # any pin count 2..n

Axes: X along the row (pin 1 at -X), Y depth (wire-entry windows on -Y),
Z height (mating face at Z = 0, wire side at Z = 5).

Datasheet values (WE 665008113322 / 665010113322):
  pitch 1.00, height 5.0, depth 2.8, top section 1.9, lower body depth 2.10,
  L = n + 3 mm, L1 = n + 0.35 mm, Pl = (n - 1) mm.
Internal details (ear height, cavity and window sizes, pocket) are estimated
from the drawing; this is an envelope model for fit checks, not tooling data.
"""
import sys
from pathlib import Path

import solidcraft as sc

OUT = Path(__file__).resolve().parent


def build(d, n: int):
    c = d.cmd
    c.parameters.add(name="n", expression=str(n), unit="", comment="number of positions")
    c.parameters.add(name="p", expression="1 mm", comment="pitch")
    c.parameters.add(name="L", expression="n*p + 3 mm", comment="overall length (Wurth table)")
    c.parameters.add(name="L1", expression="n*p + 0.35 mm", comment="lower body length (Wurth table)")
    # Top flange with latch ears, full length L
    c.solid.box(length="L", width=2.4, height=1, center=[0, -0.2, 4.5], name="Ears", body_name="Housing")
    # Upper body: 1.9 tall, 2.8 deep
    c.solid.box(length="L - 2 mm", width=2.8, height=1.9, center=[0, 0, 4.05],
                operation="join", targets=["Housing"], name="UpperBody")
    # Side shoulders
    c.solid.box(length="L - 2 mm", width=2.1, height=2.1, center=[0, -0.11, 2.05],
                operation="join", targets=["Housing"], name="MidBody")
    # Lower body: L1 long, 2.10 deep, down to the mating face
    c.solid.box(length="L1", width=2.1, height=3.1, center=[0, -0.11, 1.55],
                operation="join", targets=["Housing"], name="LowerBody")
    # Shallow recess around the contact openings on top
    c.solid.box(length="L1", width=2.0, height=0.3, center=[0, -0.11, 4.85],
                operation="cut", targets=["Housing"], name="TopPocket")
    # One contact cavity (through) and its front window, then patterned n times at pitch p
    c.solid.box(length=0.55, width=1.2, height=5.4, center=["-(n - 1)*p/2", -0.11, 2.5],
                operation="cut", targets=["Housing"], name="Cavity")
    c.solid.box(length=0.7, width=0.9, height=2.7, center=["-(n - 1)*p/2", -1.05, 2.55],
                operation="cut", targets=["Housing"], name="Window")
    c.solid.pattern.rectangular(features=["Cavity", "Window"], dir1=[1, 0, 0],
                                count1="n", spacing1="p", name="PinPattern")


def main(counts):
    for n in counts:
        with sc.session() as d:
            build(d, n)
            print(d.changes())
            stem = OUT / f"WR-WTB_1mm_female_housing_{n}pin"
            d.cmd.file.export_step(path=str(stem.with_suffix(".step")))
            d.cmd.file.export(path=str(stem.with_suffix(".stl")), format="stl")
            d.cmd.file.save(path=str(stem.with_suffix(".sc")))


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or [8, 10])
