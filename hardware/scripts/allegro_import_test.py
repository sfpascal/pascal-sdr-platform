"""Time-boxed KiCad 10 Allegro import test (asserts suppressed, no modal dialogs)."""
import os, sys, time, collections

import wx
wx.DisableAsserts()          # kill the modal assert dialogs
app = wx.App(False)          # own the wxApp so KiCad does not create a GUI one
wx.Log.SetActiveTarget(wx.LogStderr())
wx.Log.SetLogLevel(wx.LOG_Error)

import pcbnew

SRC = sys.argv[1]
OUT = sys.argv[2]

t0 = time.time()
print("loading:", os.path.basename(SRC), os.path.getsize(SRC), "bytes", flush=True)
brd = pcbnew.LoadBoard(SRC, pcbnew.PCB_IO_MGR.ALLEGRO)
print("parsed in %.1f s" % (time.time() - t0), flush=True)

mm = pcbnew.ToMM
bb = brd.GetBoardEdgesBoundingBox()
print("outline: %.2f x %.2f mm" % (mm(bb.GetWidth()), mm(bb.GetHeight())))
print("copper layers:", brd.GetCopperLayerCount())

fps = list(brd.GetFootprints())
tracks = list(brd.GetTracks())
vias = [t for t in tracks if t.Type() == pcbnew.PCB_VIA_T]
segs = [t for t in tracks if t.Type() == pcbnew.PCB_TRACE_T]
print("footprints: %d  tracks: %d  vias: %d  zones: %d"
      % (len(fps), len(segs), len(vias), brd.Zones().GetCount() if hasattr(brd.Zones(), "GetCount") else len(list(brd.Zones()))))
print("nets:", brd.GetNetCount())

w = collections.Counter(round(mm(s.GetWidth()), 3) for s in segs)
print("track widths (mm):", dict(sorted(w.items())[:12]))
d = collections.Counter((round(mm(v.GetDrill()), 3), round(mm(v.GetWidth()), 3)) for v in vias)
print("via drill/pad (mm):", dict(sorted(d.items())[:12]))

pcbnew.SaveBoard(OUT, brd)
print("saved:", OUT, os.path.getsize(OUT), "bytes")
print("total %.1f s" % (time.time() - t0))
