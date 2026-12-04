"""
CYD microSD-slot adapter for a CC1101 module (Semaeopus).

The tongue plugs into the CYD's TF (microSD) slot like a card. Its outline
and contact pads copy a microSD-shaped board known to work in card slots
(voltlog/emmc-wfbga153-microsd), moved so the tip is at y = 10.

SD contacts (bottom copper)          CC1101 (2x4, 2.54 mm, top)
  2 CD/DAT3  ESP32 IO5   -> CSN        1 GND   2 VCC
  3 CMD      ESP32 IO23  -> MOSI       3 GDO0  4 CSN
  5 CLK      ESP32 IO18  -> SCK        5 SCK   6 MOSI
  7 DAT0     ESP32 IO19  -> MISO       7 MISO  8 GDO2
  4 VDD      (via JP1, open)  -> 3V3
  6 VSS      -> GND
J1 (1x4 header for the CN1 JST pigtail): 1 GND, 2 IO22, 3 IO27, 4 3V3
  IO27 -> GDO0;  IO22 -> JP2 (open) -> GDO2
"""
import sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pcblib import Board, header_2x4_cc1101

B = Board(thickness_mm=0.6)

# ---------------------------------------------------------------- outline
NECK_END = 36.0           # tongue + neck, then the body
BODY = (0.0, 31.0, 74.0)  # x0, x1, y1
R = 1.0
x0, x1, y1 = BODY
# tongue (from voltlog, translated by (-103.4, -39))
B.edge_arc((10.0001, 10.8133), (10.2296, 10.2390), (10.8, 10.0))
B.edge_line((10.8, 10.0), (18.9995, 10.0))
B.edge_arc((18.9995, 10.0), (19.5054, 10.2637), (19.7, 10.8))
B.edge_line((19.7, 10.8), (19.7, 14.9))
B.edge_line((19.7, 14.9), (21.0, 16.4))
B.edge_line((21.0, 16.4), (21.0, 17.9))
B.edge_line((21.0, 17.9), (20.5, 17.9))
B.edge_arc((20.5, 17.9), (20.3586, 17.9586), (20.3, 18.1))
B.edge_line((20.3, 18.1), (20.3, 19.1))
B.edge_line((20.3, 19.1), (21.0, 19.9))
# right side of neck, then body
B.edge_line((21.0, 19.9), (21.0, NECK_END))
B.edge_line((21.0, NECK_END), (x1 - R, NECK_END))
B.edge_arc((x1 - R, NECK_END), (x1 - R + 0.7071, NECK_END + 0.2929), (x1, NECK_END + R))
B.edge_line((x1, NECK_END + R), (x1, y1 - R))
B.edge_arc((x1, y1 - R), (x1 - 0.2929, y1 - 0.2929), (x1 - R, y1))
B.edge_line((x1 - R, y1), (x0 + R, y1))
B.edge_arc((x0 + R, y1), (x0 + 0.2929, y1 - 0.2929), (x0, y1 - R))
B.edge_line((x0, y1 - R), (x0, NECK_END + R))
B.edge_arc((x0, NECK_END + R), (x0 + 0.2929, NECK_END + 0.2929), (x0 + R, NECK_END))
B.edge_line((x0 + R, NECK_END), (10.0, NECK_END))
B.edge_line((10.0, NECK_END), (10.0001, 10.8133))

# ------------------------------------------------------- microSD contacts
SD = B.footprint("J2", "microSD_plug", 15.0, 12.5)
sd_net = {1: None, 2: "CSN", 3: "MOSI", 4: "VDD_SD", 5: "SCK", 6: "GND", 7: "MISO", 8: None}
SDX = {k: 18.7 - (k - 1) * 1.1 for k in range(1, 9)}
for k in range(1, 9):
    if k in (4, 6):
        B.smd(SD, k, SDX[k], 12.4, 0.8, 3.2, sd_net[k], bottom=True)
    else:
        B.smd(SD, k, SDX[k], 12.55, 0.8, 2.9, sd_net[k], bottom=True)

# --------------------------------------------------------------- CC1101
HX, HY = 11.69, 42.0          # pin 1 (GND); odd row y=42, even row y=44.54
U1, _ = header_2x4_cc1101(B, "U1", HX, HY, {
    1: "GND", 2: "3V3", 3: "GDO0", 4: "CSN", 5: "SCK", 6: "MOSI", 7: "MISO", 8: "GDO2"})
c = [HX + i * 2.54 for i in range(4)]   # 11.69 14.23 16.77 19.31
ODD, EVEN = HY, HY + 2.54

# ------------------------------------------------------ J1 (CN1 pigtail)
J1 = B.footprint("J1", "PinHeader_1x4_P2.54", 5.0, 44.0)
JY = [44.0 + i * 2.54 for i in range(4)]  # 44 46.54 49.08 51.62
for i, n in enumerate(["GND", "IO22", "GDO0", "3V3"]):
    B.tht(J1, i + 1, 5.0, JY[i], n, square=(i == 0))

# ---------------------------------------------- jumpers and decoupling
def solder_jumper(ref, x, y, a, b, bottom=False, vertical=True):
    fp = B.footprint(ref, "SolderJumper_2_Open", x, y)
    if vertical:
        B.smd(fp, 1, x, y - 0.65, 1.0, 1.0, a, bottom)
        B.smd(fp, 2, x, y + 0.65, 1.0, 1.0, b, bottom)
    else:
        B.smd(fp, 1, x - 0.65, y, 1.0, 1.0, a, bottom)
        B.smd(fp, 2, x + 0.65, y, 1.0, 1.0, b, bottom)
    return fp

solder_jumper("JP1", 15.4, 37.6, "VDD_SD", "3V3", bottom=True)
solder_jumper("JP2", 25.0, 50.0, "GDO2", "IO22")
C1 = B.footprint("C1", "10uF 0805", 10.45, 50.5)
B.smd(C1, 1, 9.5, 50.5, 1.0, 1.3, "3V3")
B.smd(C1, 2, 11.4, 50.5, 1.0, 1.3, "GND")

# ---------------------------------------------------------------- routing
TIP_END = 14.0
# bottom: straight down the tongue
B.track([(SDX[7], TIP_END), (SDX[7], 29.0)], "MISO", "B")
B.via(SDX[7], 29.0, "MISO")
B.track([(SDX[6], TIP_END), (SDX[6], 30.3)], "GND", "B", 0.4)
B.via(SDX[6], 30.3, "GND")
B.track([(SDX[5], TIP_END), (SDX[5], 31.5)], "SCK", "B")
B.via(SDX[5], 31.5, "SCK")
B.track([(SDX[4], TIP_END), (SDX[4], 36.95)], "VDD_SD", "B", 0.4)
B.track([(SDX[3], TIP_END), (SDX[3], 38.7), (21.8, 38.7), (21.8, 46.8), (c[2], 46.8), (c[2], EVEN)], "MOSI", "B")
B.track([(SDX[2], TIP_END), (SDX[2], 37.5), (23.0, 37.5), (23.0, 48.0), (c[1], 48.0), (c[1], EVEN)], "CSN", "B")
# JP1 -> 3V3 on the bottom, to the VCC pad from the left
B.track([(15.4, 38.25), (15.4, 39.0), (14.6, 39.8), (9.5, 39.8), (9.5, EVEN), (c[0], EVEN)], "3V3", "B", 0.4)
# top
B.track([(SDX[7], 29.0), (c[3], 29.0), (c[3], ODD)], "MISO", "F")
B.track([(SDX[5], 31.5), (c[2], 34.0), (c[2], ODD)], "SCK", "F")
B.track([(5.0, JY[2]), (6.9, JY[2]), (6.9, 38.5), (c[1], 38.5), (c[1], ODD)], "GDO0", "F")
B.track([(5.0, JY[3]), (9.5, JY[3]), (9.5, EVEN), (c[0], EVEN)], "3V3", "F", 0.4)
# IO22: J1 pin 2 -> bottom -> right -> via -> top -> JP2 -> GDO2 pad
B.track([(5.0, JY[1]), (6.9, JY[1] + 1.0), (6.9, 56.0), (25.0, 56.0)], "IO22", "B")
B.via(25.0, 56.0, "IO22")
B.track([(25.0, 56.0), (25.0, 50.65)], "IO22", "F")
B.track([(25.0, 49.35), (25.0, EVEN), (c[3], EVEN)], "GDO2", "F")
# GND stitching vias on the body
for x, y in [(2.0, 39.0), (29.0, 39.0), (2.0, 60.0), (29.0, 60.0), (15.5, 71.0), (8.0, 71.0), (23.0, 71.0)]:
    B.via(x, y, "GND")

# ------------------------------------------------------------- mounting
B.npth("H1", 3.6, 70.4)
B.npth("H2", 27.4, 70.4)

# ------------------------------------------------------------ copper pour
outline_body = [(0.3, NECK_END + 0.3), (30.7, NECK_END + 0.3), (30.7, 73.7), (0.3, 73.7)]
# no top copper where the card sits in the slot (y < 27): thinner, and safe to sand
top_all = [(10.3, 27.0), (20.7, 27.0), (20.7, NECK_END + 0.3), (30.7, NECK_END + 0.3),
           (30.7, 73.7), (0.3, 73.7), (0.3, NECK_END + 0.3), (10.3, NECK_END + 0.3)]
B.zone(top_all, "GND", "F")
B.zone(outline_body, "GND", "B")      # no copper on the bottom of the tongue

# ------------------------------------------------------------ silkscreen
names = {1: "GND", 2: "VCC", 3: "GDO0", 4: "CSN", 5: "SCK", 6: "MOSI", 7: "MISO", 8: "GDO2"}
for pin, nm in names.items():
    col = (pin - 1) // 2; row = (pin - 1) % 2
    x = HX + col * 2.54
    y = HY - 2.9 if row == 0 else HY + 2.54 + 2.9
    B.text(nm, x, y, 0.8, angle=90)
B.text("1", HX - 1.7, HY, 0.8)
B.silk_dashed_rect(8.0, 37.0, 23.0, 67.5)
B.text("CC1101 module", 15.5, 58.0, 1.0)
B.text("(antenna this way)", 15.5, 60.0, 0.8)
B.silk_line((15.5, 62.0), (15.5, 65.5)); B.silk_line((15.5, 65.5), (14.6, 64.4)); B.silk_line((15.5, 65.5), (16.4, 64.4))
for i, nm in enumerate(["GND", "IO22", "IO27", "3V3"]):
    B.text(nm, 3.6, JY[i], 0.8, justify="right")
B.text("CN1", 5.0, 54.0, 0.8)
B.text("JP2 GDO2", 27.3, 50.0, 0.8, angle=90)
B.text("C1", 10.45, 49.4, 0.8)
B.text("Semaeopus CYD-CC1101 v1.1", 15.5, 72.6, 0.8)
B.text("0.6 mm ENIG", 15.5, 70.6, 0.8)
# bottom silk
B.text("JP1: SD VDD to 3V3", 15.5, 40.3, 0.8, layer="B")
B.text("contacts face the CYD", 15.5, 72.4, 0.8, layer="B")

B.fill_and_save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "cyd-cc1101", "cyd_adapter.kicad_pcb"))
print("saved")
