from logokit import *

concept("Reflection", "abstract", "The full moon and its broken light on the river, in one disc.")
palette(ink="#26215B", accent="#26215B", dark="#171338", light="#EDEBFF")

moon = circle(500, 500, 400)
# gaps grow and stripes shrink on the way down, by the same steps
cuts, y = [], 500
for gap, stripe in ((32, 84), (40, 64), (48, 46), (56, 30)):
    cuts.append(rect(0, y, 1000, gap))
    y += gap + stripe
mark(moon - union(cuts))
word("Nila", font="Jost", weight=500, tracking=20)
tagline("BOOKS BY THE RIVER", font="Jost", weight=500, tracking=180, size=0.24)
lockup("stacked", stack_scale=2.7, stack_gap=0.7, scale=1.7, gap=0.5)
avatar(bg="ink", scale=0.66)
