import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy

import kit
import surfaces


def build():
    concrete = surfaces.board_concrete("concrete", "#a7a198")
    floor_concrete = surfaces.board_concrete("floor-concrete", "#9c968c", board=1.2)
    paving = surfaces.stone_paving("plaza", "#b8ad9c", 1.2)
    oak = surfaces.oak_planks("oak", "#a8835a", 0.2, 2.4)
    bronze = surfaces.metal("bronze", "#3b3026", 0.35)
    pane = surfaces.glass()
    pool = surfaces.pool("mirror-pool", "#1c2627")
    paper = surfaces.model_card("paper", "#efe9dd")
    spines = surfaces.canvas("spines")

    kit.plane("plaza", (-120, -40), (120, 160), 0.0, paving)
    kit.plane("ground", (-1000, -1000), (1000, 1000), -0.02, surfaces.gravel("field", "#8f8776"))
    rim = surfaces.stone_paving("rim", "#a99e8d", 2.0)
    kit.box("rim-n", (-24.0, 10.0, -0.3), (24.0, 10.4, 0.12), rim)
    kit.box("rim-s", (-24.0, 25.6, -0.3), (24.0, 26.0, 0.12), rim)
    kit.box("rim-w", (-24.0, 10.4, -0.3), (-23.6, 25.6, 0.12), rim)
    kit.box("rim-e", (23.6, 10.4, -0.3), (24.0, 25.6, 0.12), rim)
    kit.box("pool", (-23.6, 10.4, -0.3), (23.6, 25.6, 0.1), pool)

    kit.box("base-back", (-21.0, -12.0, 0.0), (21.0, -11.4, 4.0), concrete)
    kit.box("base-west", (-21.0, -12.0, 0.0), (-19.0, 0.0, 4.0), concrete)
    kit.box("base-east", (19.0, -12.0, 0.0), (21.0, 0.0, 4.0), concrete)
    kit.box("mass", (-25.0, -13.0, 4.0), (25.0, 1.5, 13.0), concrete)
    kit.box("floor", (-19.0, -11.4, 0.0), (19.0, 0.2, 0.05), floor_concrete)
    kit.box("ceiling", (-19.0, -11.4, 3.85), (19.0, 0.2, 4.0), oak)
    kit.box("glass", (-19.0, -0.42, 0.05), (19.0, -0.4, 3.85), pane)
    for index in range(17):
        x = -19.0 + index * 38.0 / 16
        kit.box("fin", (x - 0.06, -0.5, 0.05), (x + 0.06, -0.3, 3.85), bronze)
    for index, x in enumerate(range(-16, 17, 4)):
        kit.box("shelf-back", (x - 1.6, -11.4, 0.05), (x + 1.6, -11.3, 3.4), oak)
        for side in (-1.6, 1.55):
            kit.box("shelf-side", (x + side, -11.4, 0.05), (x + side + 0.05, -10.95, 3.4), oak)
        for row in range(6):
            kit.box("board", (x - 1.6, -11.4, 0.12 + row * 0.55), (x + 1.6, -10.95, 0.15 + row * 0.55), oak)
            kit.box("books", (x - 1.5, -11.3, 0.15 + row * 0.55), (x + 1.5, -11.02, 0.45 + row * 0.55), spines)
    for x in range(-15, 16, 5):
        kit.box("table", (x - 1.4, -6.0, 0.74), (x + 1.4, -4.8, 0.78), oak, bevel=0.005)
        for leg in (-1.3, 1.24):
            kit.box("leg", (x + leg, -5.95, 0.05), (x + leg + 0.06, -4.85, 0.74), oak)
        kit.box("lamp", (x - 0.03, -5.45, 0.78), (x + 0.03, -5.35, 1.2), bronze)
        kit.point((x, -5.4, 1.15), 18, 0.08)
    for x in range(-17, 18, 4):
        kit.area((x, -6.0, 3.8), (x, -6.0, 0.0), (2.0, 4.0), 160, color="#ffd7a6")
    slot = kit.box("slot", (-25.0, 1.5, 9.6), (25.0, 1.52, 10.0), surfaces.emission("slot-light", "#ffd9ad", 3.0))
    kit.box("stair", (19.0, 0.2, 0.0), (23.0, 6.0, 0.12), concrete)


def dusk():
    kit.no_sun()
    kit.sky(-1.5, 210, 1.1, dust=1.0)
    kit.exposure(1.4)


def day():
    kit.sky(32.0, 125, 0.45, dust=0.5)
    kit.sun(32.0, 125, 7.5, 0.5, "#fff0dc")
    kit.exposure(-0.4)


def shots(folder, wanted):
    def hero():
        dusk()
        kit.camera((-3.0, 27.4, 0.75), (0.0, 0.0, 5.2), 24, shift=(0.0, -0.1))

    def corner():
        day()
        kit.camera((34.0, 14.0, 1.6), (22.0, 0.0, 6.5), 30)

    def hall():
        day()
        kit.camera((-17.5, -1.2, 1.6), (6.0, -8.0, 1.6), 22)

    def pool():
        day()
        kit.portrait()
        kit.camera((18.0, 25.2, 0.35), (-4.0, 4.0, 6.0), 30)

    def fins():
        day()
        kit.portrait()
        kit.camera((6.2, 3.6, 1.0), (4.0, -0.4, 4.6), 40)

    def desk():
        dusk()
        kit.camera((-2.9, -3.5, 1.25), (-5.0, -5.4, 0.9), 50, focus=2.8, fstop=2.8)

    def stacks():
        day()
        kit.portrait()
        kit.camera((13.5, -9.4, 1.5), (-14.0, -11.2, 1.7), 35)

    kit.shoot(folder, {"marren-hero": hero, "marren-corner": corner, "marren-hall": hall, "marren-pool": pool, "marren-fins": fins, "marren-desk": desk, "marren-stacks": stacks}, wanted)


if __name__ == "__main__":
    folder, width, samples, wanted = kit.arguments()
    kit.reset(width, width * 9 // 16, samples)
    build()
    shots(folder, wanted)
