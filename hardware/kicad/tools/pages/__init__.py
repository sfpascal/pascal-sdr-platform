"""Drawn schematic pages: page key -> draw(sheet, inst_path)."""
from . import (p01, p01b, p01c, p02, p02b, p03, p04, p05, p05b, p06, p07, p08, p09, p10,
               p11, p12, p13, p14)

DRAWN = {"01": p01.draw, "01b": p01b.draw, "01c": p01c.draw, "02": p02.draw, "02b": p02b.draw, "03": p03.draw,
         "04": p04.draw, "05": p05.draw, "05b": p05b.draw, "06": p06.draw, "07": p07.draw, "08": p08.draw,
         "09": p09.draw, "10": p10.draw, "11": p11.draw, "12": p12.draw, "13": p13.draw, "14": p14.draw}
