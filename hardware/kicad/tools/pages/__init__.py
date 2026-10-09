"""Drawn schematic pages: page key -> draw(sheet, inst_path)."""
from . import p01, p01b, p01c, p02, p02b, p03

DRAWN = {"01": p01.draw, "01b": p01b.draw, "01c": p01c.draw, "02": p02.draw, "02b": p02b.draw, "03": p03.draw}
