"""
Pico + CC1101 carrier (Semaeopus attacker modem / Pico satellite).

The Pico plugs in from the top (its pre-soldered pins into two 1x20
female headers soldered here, or straight into the holes). The CC1101
module's 2x4 header solders in past the Pico's far end (away from USB),
antenna pointing off the board.

Pico pin (GPIO)       CC1101
  14 (GP10)       ->  3 GDO0
  17 (GP13)       ->  4 CSN
  21 (GP16)       ->  7 MISO   (SPI0 RX)
  24 (GP18)       ->  5 SCK
  25 (GP19)       ->  6 MOSI
  36 (3V3 OUT)    ->  2 VCC
  all GND pins    ->  1 GND
  29 (GP22)  -> JP1 (open) -> 8 GDO2
"""
import sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pcblib import Board, header_2x4_cc1101

B = Board(thickness_mm=1.6)
OX, OY = 12.0, 12.0                  # Pico pin 1
P = lambda dx, dy: (OX + dx, OY + dy)

# ---------------------------------------------------------------- outline
X0, X1, Y0, Y1 = OX - 8.0, OX + 25.78, OY - 5.0, OY + 83.0
R = 1.5
B.edge_line((X0 + R, Y0), (X1 - R, Y0))
B.edge_arc((X1 - R, Y0), (X1 - R + R * 0.7071, Y0 + R - R * 0.7071), (X1, Y0 + R))
B.edge_line((X1, Y0 + R), (X1, Y1 - R))
B.edge_arc((X1, Y1 - R), (X1 - R + R * 0.7071, Y1 - R + R * 0.7071), (X1 - R, Y1))
B.edge_line((X1 - R, Y1), (X0 + R, Y1))
B.edge_arc((X0 + R, Y1), (X0 + R - R * 0.7071, Y1 - R + R * 0.7071), (X0, Y1 - R))
B.edge_line((X0, Y1 - R), (X0, Y0 + R))
B.edge_arc((X0, Y0 + R), (X0 + R - R * 0.7071, Y0 + R - R * 0.7071), (X0 + R, Y0))

# ------------------------------------------------------------------ Pico
GND_PINS = {3, 8, 13, 18, 23, 28, 33, 38}
NETS = {14: "GDO0", 17: "CSN", 21: "MISO", 24: "SCK", 25: "MOSI", 36: "3V3", 29: "GP22"}
def pico_xy(pin):
    if pin <= 20:
        return P(0.0, (pin - 1) * 2.54)
    return P(17.78, (40 - pin) * 2.54)
U2 = B.footprint("U2", "RPi_Pico_2x20_sockets", *P(8.89, 24.13))
for pin in range(1, 41):
    net = "GND" if pin in GND_PINS else NETS.get(pin)
    x, y = pico_xy(pin)
    B.tht(U2, pin, x, y, net, square=(pin == 1))

# --------------------------------------------------------------- CC1101
HX, HY = OX + 8.89 - 3.81, OY + 55.0     # pin 1
U1, _ = header_2x4_cc1101(B, "U1", HX, HY, {
    1: "GND", 2: "3V3", 3: "GDO0", 4: "CSN", 5: "SCK", 6: "MOSI", 7: "MISO", 8: "GDO2"})
c = [HX + i * 2.54 for i in range(4)]
ODD, EVEN = HY, HY + 2.54

# ------------------------------------------------- jumper, decoupling
JP = B.footprint("JP1", "SolderJumper_2_Open", OX + 14.0, OY + 46.0)
B.smd(JP, 1, OX + 14.0, OY + 45.35, 1.0, 1.0, "GP22", bottom=True)
B.smd(JP, 2, OX + 14.0, OY + 46.65, 1.0, 1.0, "GDO2", bottom=True)
C1 = B.footprint("C1", "10uF 0805", OX + 18.5, OY + 63.15)
B.smd(C1, 1, OX + 18.5, OY + 62.2, 1.3, 1.0, "3V3")
B.smd(C1, 2, OX + 18.5, OY + 64.1, 1.3, 1.0, "GND")

# ---------------------------------------------------------------- routing
# top layer
x, y = pico_xy(14)
B.track([(x, y), P(3.0, y - OY), P(3.0, 51.5), (c[1], OY + 51.5), (c[1], ODD)], "GDO0", "F")
x, y = pico_xy(24)
B.track([(x, y), P(13.8, y - OY), P(13.8, 51.5), (c[2], OY + 51.5), (c[2], ODD)], "SCK", "F")
x, y = pico_xy(21)
B.track([(x, y), P(15.2, y - OY), P(15.2, 52.8), (c[3], OY + 52.8), (c[3], ODD)], "MISO", "F")
x, y = pico_xy(36)
B.track([(x, y), P(20.6, y - OY), P(20.6, 62.2), (c[0], OY + 62.2), (c[0], EVEN)], "3V3", "F", 0.5)
# bottom layer
x, y = pico_xy(17)
B.track([(x, y), P(1.9, y - OY), P(1.9, 60.3), (c[1], OY + 60.3), (c[1], EVEN)], "CSN", "B")
x, y = pico_xy(25)
B.track([(x, y), P(15.4, y - OY), P(15.4, 60.9), (c[2], OY + 60.9), (c[2], EVEN)], "MOSI", "B")
x, y = pico_xy(29)
B.track([(x, y), P(14.0, y - OY), P(14.0, 44.85)], "GP22", "B")
B.track([P(14.0, 47.15), P(14.0, 59.6), (c[3], OY + 59.6), (c[3], EVEN)], "GDO2", "B")

# GND stitching
for dx, dy in [(-5.5, 8.0), (-5.5, 30.0), (-5.5, 50.0), (-5.5, 75.5), (23.3, 30.0), (23.3, 50.0),
               (23.3, 75.5), (8.89, 20.0), (8.89, 35.0), (-2.5, 72.0), (20.3, 72.0), (8.89, 76.0)]:
    B.via(*P(dx, dy), "GND")

# ---------------------------------------------------------------- holes
for dx, dy in [(-4.5, -1.5), (22.28, -1.5), (-4.5, 79.5), (22.28, 79.5)]:
    B.npth("H", *P(dx, dy))

# ------------------------------------------------------------------ pour
pour = [(X0 + 0.3, Y0 + 0.3), (X1 - 0.3, Y0 + 0.3), (X1 - 0.3, Y1 - 0.3), (X0 + 0.3, Y1 - 0.3)]
B.zone(pour, "GND", "F")
B.zone(pour, "GND", "B")

# ------------------------------------------------------------ silkscreen
# Pico outline and USB end
B.silk_rect(OX - 1.61 - 0.4, OY - 1.37 - 0.4, OX + 19.39 + 0.4, OY + 49.63 + 0.4)
B.silk_rect(OX + 8.89 - 4.0, OY - 1.77 - 0.8, OX + 8.89 + 4.0, OY - 1.77)
B.text("USB", OX + 8.89, OY - 3.6, 1.0)
B.text("Raspberry Pi Pico", OX + 8.89, OY + 12.0, 1.2)
B.text("(component side up)", OX + 8.89, OY + 14.0, 0.8)
for pin in (1, 20, 21, 40):
    x, y = pico_xy(pin)
    if pin <= 20:
        B.text(str(pin), x + 1.6, y, 0.8, justify="left")
    else:
        B.text(str(pin), x - 1.6, y, 0.8, justify="right")
for pin, lab in [(14, "GP10"), (17, "GP13"), (29, "GP22")]:
    x, y = pico_xy(pin)
    if pin <= 20:
        B.text(lab, x - 2.4, y, 0.8, justify="right")
for pin, lab in [(21, "GP16"), (24, "GP18"), (25, "GP19"), (36, "3V3"), (29, "GP22")]:
    x, y = pico_xy(pin)
    B.text(lab, x + 2.4, y, 0.8, justify="left")
# CC1101
names = {1: "GND", 2: "VCC", 3: "GDO0", 4: "CSN", 5: "SCK", 6: "MOSI", 7: "MISO", 8: "GDO2"}
for pin, nm in names.items():
    col = (pin - 1) // 2; row = (pin - 1) % 2
    x = HX + col * 2.54
    y = HY - 2.9 if row == 0 else HY + 2.54 + 2.9
    B.text(nm, x, y, 0.8, angle=90)
B.text("1", HX - 1.7, HY, 0.8)
B.silk_dashed_rect(OX + 1.39, OY + 50.4, OX + 16.39, OY + 81.5)
B.text("CC1101 module", OX + 8.89, OY + 70.0, 1.0)
B.text("(antenna this way)", OX + 8.89, OY + 72.0, 0.8)
B.silk_line(P(8.89, 74.0), P(8.89, 77.5)); B.silk_line(P(8.89, 77.5), P(7.99, 76.4)); B.silk_line(P(8.89, 77.5), P(9.79, 76.4))
B.text("C1", OX + 18.5, OY + 65.6, 0.8)
B.text("Semaeopus", X0 + 2.2, OY + 67.0, 1.0, angle=90)
B.text("Pico-CC1101 v1", X1 - 2.2, OY + 67.0, 1.0, angle=90)
B.text("JP1: GDO2 to GP22", OX + 8.89, OY + 64.5, 0.8, layer="B")

B.fill_and_save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "pico-cc1101", "pico_carrier.kicad_pcb"))
print("saved")
