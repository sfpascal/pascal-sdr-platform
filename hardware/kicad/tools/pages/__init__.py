"""Drawn schematic pages: page key -> draw(sheet, inst_path)."""
from . import p01, p01b, p01c

DRAWN = {"01": p01.draw, "01b": p01b.draw, "01c": p01c.draw}
