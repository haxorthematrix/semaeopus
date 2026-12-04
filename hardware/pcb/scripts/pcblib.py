"""Small helpers over the KiCad 7 pcbnew API to build boards from code."""
import pcbnew
from pcbnew import FromMM as mm, VECTOR2I

V = lambda x, y: VECTOR2I(mm(x), mm(y))


class Board:
    def __init__(self, thickness_mm=1.6):
        self.b = pcbnew.BOARD()
        ds = self.b.GetDesignSettings()
        ds.SetBoardThickness(mm(thickness_mm))
        ds.SetCopperLayerCount(2)
        ds.m_TrackMinWidth = mm(0.2)
        ds.m_MinClearance = mm(0.2)
        ds.m_ViasMinSize = mm(0.6)
        ds.m_MinThroughDrill = mm(0.3)
        ds.m_CopperEdgeClearance = mm(0.3)
        ds.m_HoleClearance = mm(0.25)
        ds.m_HoleToHoleMin = mm(0.25)
        ds.m_SilkClearance = mm(0.0)
        nc = ds.m_NetSettings.m_DefaultNetClass
        nc.SetClearance(mm(0.2))
        nc.SetTrackWidth(mm(0.3))
        nc.SetViaDiameter(mm(0.6))
        nc.SetViaDrill(mm(0.3))
        self.nets = {}

    # ---- nets ---------------------------------------------------------
    def net(self, name):
        if name not in self.nets:
            n = pcbnew.NETINFO_ITEM(self.b, name)
            self.b.Add(n)
            self.nets[name] = n
        return self.nets[name]

    # ---- outline ------------------------------------------------------
    def edge_line(self, a, b):
        s = pcbnew.PCB_SHAPE(self.b)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*a)); s.SetEnd(V(*b))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
        self.b.Add(s)

    def edge_arc(self, start, mid, end):
        s = pcbnew.PCB_SHAPE(self.b)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(V(*start), V(*mid), V(*end))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
        self.b.Add(s)

    def edge_poly(self, pts):
        for a, b in zip(pts, pts[1:] + pts[:1]):
            self.edge_line(a, b)

    # ---- footprints ---------------------------------------------------
    def footprint(self, ref, value, x, y, silk_ref=True):
        fp = pcbnew.FOOTPRINT(self.b)
        fp.SetReference(ref); fp.SetValue(value)
        fp.SetPosition(V(x, y))
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.Value().SetLayer(pcbnew.F_Fab)
        self.b.Add(fp)
        return fp

    def _pad(self, fp, num, x, y, net):
        p = pcbnew.PAD(fp)
        p.SetNumber(str(num))
        fp.Add(p)
        fpos = fp.GetPosition()
        p.SetPos0(VECTOR2I(mm(x) - fpos.x, mm(y) - fpos.y))
        p.SetPosition(V(x, y))
        if net:
            p.SetNet(self.net(net))
        return p

    def tht(self, fp, num, x, y, net, drill=1.0, size=1.7, square=False):
        p = self._pad(fp, num, x, y, net)
        p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetShape(pcbnew.PAD_SHAPE_RECT if square else pcbnew.PAD_SHAPE_CIRCLE)
        p.SetSize(V(size, size)); p.SetDrillSize(V(drill, drill))
        p.SetLayerSet(pcbnew.PAD.PTHMask())
        return p

    def smd(self, fp, num, x, y, w, h, net, bottom=False):
        p = self._pad(fp, num, x, y, net)
        p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        p.SetShape(pcbnew.PAD_SHAPE_RECT)
        p.SetSize(V(w, h))
        ls = pcbnew.LSET()
        if bottom:
            ls.AddLayer(pcbnew.B_Cu); ls.AddLayer(pcbnew.B_Mask)
        else:
            ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.F_Mask); ls.AddLayer(pcbnew.F_Paste)
        p.SetLayerSet(ls)
        return p

    def npth(self, ref, x, y, d=3.2):
        fp = self.footprint(ref, "MountingHole_M3", x, y)
        p = pcbnew.PAD(fp)
        p.SetNumber("")
        fp.Add(p)
        p.SetPos0(VECTOR2I(0, 0))
        p.SetPosition(V(x, y))
        p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
        p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        p.SetSize(V(d, d)); p.SetDrillSize(V(d, d))
        p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask())
        p.SetLocalClearance(mm(1.0))
        self.silk_circle(x, y, d / 2 + 0.9)
        return fp

    # ---- copper -------------------------------------------------------
    def track(self, pts, net, layer="F", width=0.3):
        lyr = pcbnew.F_Cu if layer == "F" else pcbnew.B_Cu
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(self.b)
            t.SetStart(V(*a)); t.SetEnd(V(*b))
            t.SetWidth(mm(width)); t.SetLayer(lyr)
            t.SetNet(self.net(net))
            self.b.Add(t)

    def via(self, x, y, net, size=0.6, drill=0.3):
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(V(x, y))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetWidth(mm(size)); v.SetDrill(mm(drill))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(self.net(net))
        self.b.Add(v)

    def zone(self, pts, net, layer="F", clearance=0.3):
        z = pcbnew.ZONE(self.b)
        z.SetLayer(pcbnew.F_Cu if layer == "F" else pcbnew.B_Cu)
        z.SetNet(self.net(net))
        ol = z.Outline()
        ol.NewOutline()
        for x, y in pts:
            ol.Append(mm(x), mm(y))
        z.SetLocalClearance(mm(clearance))
        z.SetMinThickness(mm(0.25))
        z.SetThermalReliefGap(mm(0.3))
        z.SetThermalReliefSpokeWidth(mm(0.4))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIsFilled(False)
        self.b.Add(z)
        return z

    def keepout(self, pts, layers=("F", "B")):
        z = pcbnew.ZONE(self.b)
        z.SetIsRuleArea(True)
        z.SetDoNotAllowCopperPour(True)
        z.SetDoNotAllowTracks(False)
        z.SetDoNotAllowVias(False)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        ls = pcbnew.LSET()
        for l in layers:
            ls.AddLayer(pcbnew.F_Cu if l == "F" else pcbnew.B_Cu)
        z.SetLayerSet(ls)
        ol = z.Outline(); ol.NewOutline()
        for x, y in pts:
            ol.Append(mm(x), mm(y))
        self.b.Add(z)

    # ---- silkscreen ---------------------------------------------------
    def text(self, s, x, y, size=1.0, layer="F", angle=0, bold=False, justify=None):
        t = pcbnew.PCB_TEXT(self.b)
        t.SetText(s)
        t.SetPosition(V(x, y))
        lyr = {"F": pcbnew.F_SilkS, "B": pcbnew.B_SilkS, "Fab": pcbnew.F_Fab}[layer]
        t.SetLayer(lyr)
        t.SetTextSize(V(size, size))
        t.SetTextThickness(mm(max(0.15, size * (0.2 if bold else 0.15))))
        if angle:
            t.SetTextAngleDegrees(angle)
        if layer == "B":
            t.SetMirrored(True)
        if justify == "left":
            t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        elif justify == "right":
            t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
        self.b.Add(t)

    def silk_line(self, a, b, layer="F", w=0.15):
        s = pcbnew.PCB_SHAPE(self.b)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*a)); s.SetEnd(V(*b))
        s.SetLayer({"F": pcbnew.F_SilkS, "B": pcbnew.B_SilkS, "Fab": pcbnew.F_Fab}[layer])
        s.SetWidth(mm(w))
        self.b.Add(s)

    def silk_rect(self, x0, y0, x1, y1, layer="F", w=0.15):
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            self.silk_line(a, b, layer, w)

    def silk_dashed_rect(self, x0, y0, x1, y1, dash=1.0, layer="F"):
        def dl(a, b):
            import math
            L = math.dist(a, b); n = int(L / (2 * dash))
            for i in range(n + 1):
                t0 = 2 * i * dash / L; t1 = min(1, (2 * i + 1) * dash / L)
                if t0 >= 1: break
                self.silk_line((a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                               (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1), layer)
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            dl(a, b)

    def silk_circle(self, x, y, r, layer="F", w=0.15):
        s = pcbnew.PCB_SHAPE(self.b)
        s.SetShape(pcbnew.SHAPE_T_CIRCLE)
        s.SetCenter(V(x, y)); s.SetEnd(V(x + r, y))
        s.SetLayer({"F": pcbnew.F_SilkS, "B": pcbnew.B_SilkS}[layer])
        s.SetWidth(mm(w))
        self.b.Add(s)

    # ---- finish -------------------------------------------------------
    def fill_and_save(self, path):
        self.b.Save(path)
        b = pcbnew.LoadBoard(path)
        b.BuildConnectivity()
        filler = pcbnew.ZONE_FILLER(b)
        filler.Fill(b.Zones())
        b.Save(path)


def header_2x4_cc1101(B, ref, x0, y0, net_for_pin, label=True):
    """CC1101 module 2x4, 2.54 mm. Odd pins in the row at y0 (1,3,5,7 left
    to right), even pins in the row at y0+2.54. Pin 1 square."""
    fp = B.footprint(ref, "CC1101_2x4_P2.54", x0, y0)
    names = {1: "GND", 2: "VCC", 3: "GDO0", 4: "CSN", 5: "SCK", 6: "MOSI", 7: "MISO", 8: "GDO2"}
    for pin in range(1, 9):
        col = (pin - 1) // 2
        row = (pin - 1) % 2
        x = x0 + col * 2.54
        y = y0 + row * 2.54
        B.tht(fp, pin, x, y, net_for_pin.get(pin), square=(pin == 1))
    return fp, names
