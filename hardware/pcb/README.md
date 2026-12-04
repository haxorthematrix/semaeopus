# PCBs: CYD and Pico radio boards

Two small 2-layer boards that replace the jumper wiring in
[`cyd-build.md`](../cyd-build.md). Both connect the CC1101 exactly as the
firmware expects, so nothing in `firmware/` changes.

| Board | Folder | Size | Thickness | Finish | Upload to PCBWay |
|-------|--------|------|-----------|--------|------------------|
| CYD-CC1101 microSD adapter, v1.1 | [`cyd-cc1101/`](cyd-cc1101/) | 31.1 x 64.1 mm | **0.6 mm** | **ENIG** | `cyd_adapter_v1.1_gerbers_PCBWay.zip` |
| Pico-CC1101 carrier, v1 | [`pico-cc1101/`](pico-cc1101/) | 33.9 x 88.1 mm | 1.6 mm | HASL lead-free | `pico_carrier_gerbers_PCBWay.zip` |

Each folder also has the KiCad board, a top/bottom preview, and a 1:1
PDF of the top side for a paper fit check.

## CYD-CC1101 adapter

A microSD-shaped tongue goes into the CYD's TF slot; the CC1101 solders
onto the wide part outside the slot. The tongue's outline and contacts
copy [voltlog/emmc-wfbga153-microsd](https://github.com/voltlog/emmc-wfbga153-microsd),
a microSD plug board known to fit card slots; contact positions match its
Gerbers exactly. A 1x4 header (J1) takes the CN1 JST pigtail.

| CC1101 pin | Comes from | ESP32 GPIO |
|------------|------------|------------|
| 1 GND  | SD pin 6 (VSS) and J1 GND | - |
| 2 VCC  | J1 3V3 (CN1) | - |
| 3 GDO0 | J1 IO27 (CN1) | 27 |
| 4 CSN  | SD pin 2 (CD/DAT3) | 5 |
| 5 SCK  | SD pin 5 (CLK) | 18 |
| 6 MOSI | SD pin 3 (CMD) | 23 |
| 7 MISO | SD pin 7 (DAT0) | 19 |
| 8 GDO2 | J1 IO22, through JP2 (open) | 22 |

* **JP1** (bottom, open): powers the radio from the SD slot's VDD
  instead of CN1. Leave open.
* **JP2** (top, open): bridge to connect GDO2 to IO22. The firmware
  doesn't use GDO2.
* **C1** (optional): 10 uF 0805 ceramic on the radio's 3.3 V.

**v1 vs v1.1.** v1 was ordered at 0.8 mm and came out too thick for the
slot: a microSD card is 0.7 mm where it sits in the socket (1.0 mm only
at the rear grip), and 0.8 mm plus copper, mask and plating is about
0.9 mm. v1.1 is 0.6 mm (finished about 0.7 mm) and has no top-side copper
on the part of the tongue that goes into the slot. Wiring and contacts are
unchanged.

### Thinning v1 (0.8 mm) adapters

Sand the **top** side of the tongue, the side **without** gold contacts.
The contacts are plated on copper about 0.035 mm thick; sanding that side
removes them.

1. Measure a real microSD card near its contacts with calipers (about
   0.7 mm). That's the target.
2. Tape over the gold contacts (Kapton or masking tape).
3. Wet-sand on 400-grit paper on glass or a flat tile. Wear a dust mask.
4. Sand only the first 16 mm from the tip. Press on the tongue, not the
   body, stroke along its length, and turn the board end for end every
   10 strokes.
5. Measure every 20 strokes at the tip, middle and notch. Stop at the
   card's thickness. If copper starts to show (the v1 top ground pour),
   stop there.
6. A few strokes of 800 grit, round the leading edge slightly, rinse,
   dry, remove the tape and wipe the contacts with isopropyl alcohol.
7. It should slide in with light pressure and click. Don't force it.

## Pico-CC1101 carrier

The Pico plugs in from the top on two 1x20 female headers (its
pre-soldered pins go straight in). The CC1101 solders in past the Pico's
far end, antenna pointing off the board. Four M3 holes take standoffs.

| CC1101 pin | Pico pin | GPIO |
|------------|----------|------|
| 1 GND  | 38 (and every GND pin) | - |
| 2 VCC  | 36 | 3V3 OUT |
| 3 GDO0 | 14 | GP10 |
| 4 CSN  | 17 | GP13 |
| 5 SCK  | 24 | GP18 |
| 6 MOSI | 25 | GP19 |
| 7 MISO | 21 | GP16 |
| 8 GDO2 | 29, through JP1 (bottom, open) | GP22 |

C1 is the same optional 10 uF capacitor.

## Before you order

The CC1101 footprint is the common 2x4, 2.54 mm layout (1 GND, 2 VCC,
3 GDO0, 4 CSN, 5 SCK, 6 MOSI, 7 MISO, 8 GDO2), but the physical
arrangement varies by vendor. Print `*_1to1_top.pdf` at 100% (the adapter
should measure 31.1 mm wide), hold the module component side up over the
header holes with its antenna toward the printed arrow, and check each
label. Row nearer the CYD/Pico: GND, GDO0, SCK, MISO. Row nearer the
antenna: VCC, CSN, MOSI, GDO2.

For the adapter, also check there is about 10 mm of clear space past the
end of a latched microSD card on your CYD.

## Ordering on PCBWay

1. PCB Instant Quote > **Quick-order PCB**, **+ Add Gerber File**, upload
   the zip as is.
2. Check the detected size and 2 layers, set the options below, save to
   cart. Repeat for the other board.
3. Pay once both orders move from Under Review to Awaiting Payment. If
   the engineer asks about the adapter's outline: "The narrow tab is a
   microSD card plug; please keep the outline as drawn and keep the 0.6 mm
   thickness."

| Option | CYD-CC1101 adapter | Pico-CC1101 carrier |
|--------|--------------------|---------------------|
| Quantity | 5 | 5 |
| Layers | 2 | 2 |
| Material | FR-4 | FR-4 |
| **Thickness** | **0.6 mm** | 1.6 mm |
| Min track/spacing | 6/6 mil | 6/6 mil |
| Min hole | 0.3 mm | 0.3 mm |
| Solder mask / silkscreen | any / white | any / white |
| Edge connector (gold fingers) | No | No |
| **Surface finish** | **Immersion gold (ENIG), 1U"** | HASL lead-free |
| Vias | Tented | Tented |
| Copper | 1 oz | 1 oz |

ENIG keeps the adapter's contacts flat; HASL leaves solder bumps that
catch in the slot. Gold fingers is for contacts at the board edge; these
sit 0.8 mm in from the tip like a real card's.

## Parts and assembly

| Part | Adapter | Carrier |
|------|---------|---------|
| 915 MHz CC1101, 2x4 pins fitted | 1 | 1 |
| 1x4 male header, 2.54 mm | 1 | - |
| 1x20 female header, 2.54 mm | - | 2 |
| 10 uF 0805 ceramic, 10 V+ (optional) | 1 | 1 |
| M3 standoff + screw (optional) | 2 | 4 |

* **Adapter:** C1, then J1 from the top, then the CC1101 from the top
  (component side up, square pad to GND); solder underneath and trim the
  pins to about 1 mm. Keep solder off the gold contacts.
* **Carrier:** C1. Plug the female headers onto the Pico, drop the Pico
  and headers into the board (USB end at the "USB" mark), solder the
  headers, lift the Pico out. Then the CC1101.

## Using them

* Insert the adapter the same way as a microSD card. It latches only one
  way; don't force it.
* Connect the CN1 pigtail to J1 **by label** (GND, IO22, IO27, 3V3), not
  by wire color; CN1's order varies between CYD revisions.
* Support the adapter (M3 holes or tape): the module and antenna hang off
  the socket.
* Then the usual `tools/deploy.sh bringup-cyd` / `bringup-pico` test and
  deploy targets.

## Regenerating

The boards are generated from code with KiCad 7's Python API, so they
can be rebuilt and checked without the GUI:

```bash
python3 hardware/pcb/scripts/cyd_adapter.py      # writes cyd-cc1101/cyd_adapter.kicad_pcb
python3 hardware/pcb/scripts/pico_carrier.py     # writes pico-cc1101/pico_carrier.kicad_pcb
python3 hardware/pcb/scripts/drc.py <board.kicad_pcb> drc.txt
```

Use the Python that ships with KiCad (the one where `import pcbnew`
works). Export Gerbers with `kicad-cli pcb export gerbers` and
`kicad-cli pcb export drill`, or open the `.kicad_pcb` in KiCad.
