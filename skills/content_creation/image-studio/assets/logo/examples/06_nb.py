from logokit import *

concept("Shared stem", "monogram", "N and B stand on one stem, like two books that share a spine.")
palette(ink="#1F1F1F", accent="#A88B4A", dark="#1F1F1F", light="#E9D9AE")

n = glyph("N", font="Bodoni Moda", weight=640, height=700, opsz=18)        # a small opsz keeps the hairlines sturdy
b = glyph("B", font="Bodoni Moda", weight=640, height=700, opsz=18)
mark(n + b.move(n.w - 128, 0))
word("NILA BOOKS", font="Tenor Sans", tracking=190)
lockup("stacked", stack_scale=5.2, stack_gap=1.5, scale=2.4, gap=1.0)
avatar(bg="ink", scale=0.66)
