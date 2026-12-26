from logokit import *

concept("Crescent i", "wordmark", "The dot of the i is a crescent moon; nothing else is touched.")
palette(ink="#232020", accent="#C8553D", dark="#232020", light="#F7F2EA", accent_dark="#F08A6B")

n, i, l, a = letters("nıla", font="Fraunces", weight=560, tracking=-8, SOFT=100, WONK=0)
x, top = i.center[0] - 8, i.bounds[1]
moon = circle(x, top - 175, 98) - circle(x + 52, top - 205, 84)
word(n, i, l, a, (moon, "accent"))
icon(i, (moon, "accent"))
avatar(bg="ink", scale=0.62)
