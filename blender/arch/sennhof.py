import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy

import kit
import surfaces

HALL = (-14.0, -10.0, 14.0, 10.0)
CEILING = 7.5


def roof(stone, glass):
    x0, y0, x1, y1 = HALL
    slabs = [(-14.0, -6.8), (-6.0, -1.2), (-0.4, 5.2), (6.0, 14.0)]
    for a, b in slabs:
        kit.box("roof", (a, y0, CEILING), (b, y1, CEILING + 0.9), stone)
    for a, b in zip([s[1] for s in slabs], [s[0] for s in slabs[1:]]):
        kit.box("skylight", (a, y0, CEILING + 0.85), (b, y1, CEILING + 0.87), glass)


def build():
    stone = surfaces.layered_stone("gneiss", "#5d5952")
    floor = surfaces.wet_stone("floor", "#45423c")
    water = surfaces.pool("bath", "#1f4a4c")
    glass = surfaces.glass("skylight", "#f4f6f5")
    x0, y0, x1, y1 = HALL
    kit.box("floor", (x0, y0, -0.2), (x1, y1, 0.0), floor)
    kit.box("wall-n", (x0 - 1, y1, -0.2), (x1 + 1, y1 + 1, CEILING), stone)
    kit.box("wall-s", (x0 - 1, y0 - 1, -0.2), (x1 + 1, y0, CEILING), stone)
    kit.box("wall-w", (x0 - 1, y0, -0.2), (x0, y1, CEILING), stone)
    kit.box("wall-e-a", (x1, y0, -0.2), (x1 + 1, -2.0, CEILING), stone)
    kit.box("wall-e-b", (x1, 2.0, -0.2), (x1 + 1, y1, CEILING), stone)
    kit.box("wall-e-top", (x1, -2.0, 3.2), (x1 + 1, 2.0, CEILING), stone)
    kit.box("opening-glass", (x1 + 0.5, -2.0, 0.0), (x1 + 0.52, 2.0, 3.2), glass)
    roof(stone, glass)
    kit.box("basin", (-9.0, -6.0, -1.4), (7.0, 5.0, -0.02), surfaces.wet_stone("basin", "#3a3833"))
    kit.box("water", (-8.6, -5.6, -1.3), (6.6, 4.6, -0.12), water)
    kit.box("plinth", (-9.0, -6.0, -0.02), (7.0, -5.6, 0.0), floor)
    for x, y, w, d, h in ((-11.5, 6.5, 2.0, 2.0, CEILING), (9.5, -7.0, 2.5, 2.5, CEILING), (10.0, 6.0, 2.0, 2.4, CEILING)):
        kit.box("block", (x - w / 2, y - d / 2, 0.0), (x + w / 2, y + d / 2, h), stone)
    kit.box("bench", (-12.5, -9.6, 0.0), (-4.0, -8.9, 0.45), stone)
    kit.box("step", (-9.0, 4.6, -0.5), (-6.0, 5.0, -0.12), stone)
    kit.box("landscape", (x1 + 1, -40, -0.2), (80, 40, -0.1), surfaces.gravel("snow-ground", "#cfd2d1"))
    kit.box("mountain", (60, -80, -0.2), (70, 80, 30), surfaces.rock("mountain", "#7f7a72"))
    kit.atmosphere(surfaces.haze("steam", 0.004, "#f4f1ec"), (x0, y0, 0.0), (x1, y1, CEILING))
    kit.sky(46.0, 140, 0.8, dust=0.4)
    kit.sun(46.0, 140, 16.0, 0.35, "#fff3e3")
    kit.exposure(4.3)


def shots(folder, wanted):
    def hero():
        kit.camera((-12.8, -8.6, 1.5), (5.0, 3.0, 2.2), 20)

    def shafts():
        kit.camera((12.6, -1.0, 1.5), (-6.0, 2.0, 3.6), 22)

    def water_line():
        kit.camera((-8.2, 3.9, 0.35), (6.0, -3.0, 1.2), 28, focus=6.0, fstop=4)

    def opening():
        kit.portrait()
        kit.camera((-6.0, 0.2, 1.4), (15.0, 0.0, 1.7), 28)

    def roof_slots():
        kit.portrait()
        kit.camera((-3.0, -1.5, 1.0), (-2.2, 2.6, 7.5), 20)

    def bench():
        kit.camera((-4.6, -7.4, 0.9), (-12.0, -9.3, 0.4), 35)

    kit.shoot(folder, {"sennhof-hero": hero, "sennhof-shafts": shafts, "sennhof-water": water_line, "sennhof-opening": opening, "sennhof-roof": roof_slots, "sennhof-bench": bench}, wanted)


if __name__ == "__main__":
    folder, width, samples, wanted = kit.arguments()
    kit.reset(width, width * 9 // 16, samples)
    build()
    shots(folder, wanted)
