from logokit import *

concept("Reading room seal", "emblem", "A stamp for the inside of a book: moon over water, the name around it.")
palette(ink="#7A2E2A", accent="#7A2E2A", paper="#FBF6EC", dark="#2B1513", light="#F3DFC1")

edge = ring(500, 500, 480, 18) + ring(500, 500, 330, 10)
name = text_on_circle("NILA BOOKS", 500, 500, 362, font="Marcellus", size=112, tracking=110)
foot = text_on_circle("READING ROOM", 500, 500, 362, font="Marcellus", size=74, tracking=150, side="bottom")
dots = circle(95, 520, 12) + circle(905, 520, 12)
inner = circle(500, 500, 296)
moon = circle(500, 430, 130)
water = union([rect(500 - w, y, 2 * w, 22, 11) for y, w in ((590, 230), (636, 180), (682, 122), (728, 60))])
horizon = rect(200, 548, 600, 16) & inner
picture = moon + water + horizon
mark(edge + name + foot + dots + picture)
icon(ring(500, 500, 330, 24) + picture)
avatar(bg="ink", scale=0.86)
