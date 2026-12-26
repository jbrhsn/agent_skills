from logokit import *

concept("One line", "line-art", "A moon above an open book, in one line; seen again it is a person reading.")
palette(ink="#2F5D50", accent="#2F5D50", dark="#1D3B33", light="#EAF1E4")

W = 38                                          # one width for every line
x = 500 + 210 * math.cos(math.radians(40))
y = 360 + 210 * math.sin(math.radians(40))      # where the moon ends and the page begins
page = (curve([(x, y), (580, 560), (500, 660)], W) + curve([(500, 660), (620, 580), (760, 552), (890, 570)], W)
        + line([(890, 570), (890, 780)], W) + curve([(890, 780), (750, 760), (610, 780), (500, 860)], W))
mark(arc(500, 360, 210, 140, 400, W) + line([(500, 660), (500, 860)], W) + page + page.mirror(x=500))
word("nila", font="Quicksand", weight=600, tracking=40)
lockup("stacked", stack_scale=3.0, stack_gap=0.8, scale=1.9, gap=0.6)
avatar(bg="ink", scale=0.68)
