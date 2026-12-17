import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy

import kit
import surfaces

LENGTH, WIDTH, HEIGHT = 16.0, 9.0, 4.2


def build():
    plaster = surfaces.plaster("studio-wall", "#e9e1d4", 0.05)
    floor = surfaces.oak_planks("studio-floor", "#c9a679", 0.2, 3.0)
    oak = surfaces.oak_planks("table-oak", "#b28c62", 0.22, 3.2)
    card = surfaces.model_card("card", "#f3f0ea")
    base = surfaces.oak_planks("base", "#c8a983", 0.3, 2.0)
    paper = surfaces.model_card("paper", "#f6f3ec")
    steel = surfaces.metal("steel", "#2a2927", 0.45)
    pane = surfaces.glass()
    kit.box("floor", (-LENGTH / 2, -WIDTH / 2, -0.1), (LENGTH / 2, WIDTH / 2, 0.0), floor)
    kit.box("wall-n", (-LENGTH / 2, WIDTH / 2, 0), (LENGTH / 2, WIDTH / 2 + 0.3, HEIGHT), plaster)
    kit.box("wall-w", (-LENGTH / 2 - 0.3, -WIDTH / 2, 0), (-LENGTH / 2, WIDTH / 2, HEIGHT), plaster)
    kit.box("wall-e", (LENGTH / 2, -WIDTH / 2, 0), (LENGTH / 2 + 0.3, WIDTH / 2, HEIGHT), plaster)
    kit.box("wall-s-low", (-LENGTH / 2, -WIDTH / 2 - 0.3, 0), (LENGTH / 2, -WIDTH / 2, 1.9), plaster)
    kit.box("wall-s-high", (-LENGTH / 2, -WIDTH / 2 - 0.3, 3.5), (LENGTH / 2, -WIDTH / 2, HEIGHT), plaster)
    kit.box("window", (-LENGTH / 2, -WIDTH / 2 - 0.2, 0.6), (LENGTH / 2, -WIDTH / 2 - 0.18, 3.5), pane)
    kit.box("street", (-40, -30, -0.2), (40, -WIDTH / 2 - 0.4, 0), surfaces.plaster("street", "#8d877e", 0.2))
    kit.box("opposite", (-40, -22, 0), (40, -20, 14), surfaces.plaster("opposite", "#d8cbb7", 0.1))
    for index in range(9):
        x = -LENGTH / 2 + index * LENGTH / 8
        kit.box("mullion", (x - 0.04, -WIDTH / 2 - 0.26, 1.9), (x + 0.04, -WIDTH / 2 - 0.12, 3.5), steel)
    for index in range(5):
        x = -LENGTH / 2 + index * 4.0
        kit.box("ceiling", (x, -WIDTH / 2, HEIGHT), (x + 2.8, WIDTH / 2, HEIGHT + 0.3), plaster)
        kit.box("rooflight", (x + 2.8, -WIDTH / 2, HEIGHT + 0.28), (x + 4.0, WIDTH / 2, HEIGHT + 0.3), pane)
        kit.box("roof-upstand", (x + 2.8, -WIDTH / 2, HEIGHT), (x + 2.85, WIDTH / 2, HEIGHT + 0.28), plaster)
    kit.box("table", (-5.0, -1.3, 0.86), (5.0, 1.3, 0.92), oak, bevel=0.006)
    for x in (-4.7, 4.6):
        kit.box("trestle", (x, -1.1, 0.0), (x + 0.08, 1.1, 0.86), steel)
    models(card, base)
    for index, x in enumerate((-3.9, -3.2, 2.8, 3.6)):
        sheet = kit.box("drawing", (x - 0.3, -1.2 + (index % 2) * 0.2, 0.921), (x + 0.3, -0.78 + (index % 2) * 0.2, 0.923), paper)
        sheet.rotation_euler.z = math.radians((index - 1.5) * 7)
    for y in (WIDTH / 2 - 0.4,):
        for row in range(4):
            kit.box("shelf", (-7.6, y - 0.35, 0.5 + row * 0.85), (-1.0, y, 0.54 + row * 0.85), oak)
            for column in range(6):
                x = -7.2 + column * 1.05
                height = 0.15 + ((column * 7 + row * 3) % 5) * 0.08
                kit.box("archive-model", (x - 0.3, y - 0.3, 0.54 + row * 0.85), (x + 0.3, y - 0.05, 0.54 + row * 0.85 + height), card, bevel=0.003)
    kit.sky(30.0, 200, 0.3, dust=0.6)
    kit.sun(30.0, 200, 9.0, 0.6, "#ffdcb4")
    kit.area((0.0, 0.0, 3.6), (0.0, 0.0, 0.0), (9.0, 2.2), 900, "#ffe3c2")
    kit.area((-4.2, 3.9, 3.0), (-4.2, 0.0, 0.0), (6.0, 1.0), 300, "#ffe3c2")
    kit.exposure(0.9)


def models(card, base):
    random = kit.seeded(21)
    kit.box("model-base", (-2.4, -0.9, 0.92), (2.4, 0.9, 0.96), base)
    for index in range(26):
        w, d = random.uniform(0.12, 0.5), random.uniform(0.12, 0.4)
        h = random.choice((0.08, 0.12, 0.18, 0.26, 0.4, 0.55))
        x, y = random.uniform(-2.1 + w / 2, 2.1 - w / 2), random.uniform(-0.75 + d / 2, 0.75 - d / 2)
        kit.box("block", (x - w / 2, y - d / 2, 0.96), (x + w / 2, y + d / 2, 0.96 + h), card, bevel=0.002)
    kit.box("site-base", (1.2, -1.2, 0.92), (2.4, -0.95, 0.94), base)
    kit.box("model-alba", (-4.6, -0.2, 0.92), (-3.4, 0.9, 0.95), base)
    kit.box("alba-lower", (-4.4, 0.1, 0.95), (-3.6, 0.42, 1.08), card, bevel=0.002)
    kit.box("alba-upper", (-4.1, 0.0, 1.08), (-3.45, 0.3, 1.2), card, bevel=0.002)


def shots(folder, wanted):
    def wide():
        kit.camera((7.2, 3.6, 1.7), (-2.0, -1.0, 1.1), 22)

    def model():
        kit.camera((1.6, -2.4, 1.35), (-0.4, 0.0, 1.05), 50, focus=2.7, fstop=2.0)

    kit.shoot(folder, {"atelier-wide": wide, "atelier-model": model}, wanted)


if __name__ == "__main__":
    folder, width, samples, wanted = kit.arguments()
    kit.reset(width, width * 9 // 16, samples)
    build()
    shots(folder, wanted)
