from logokit import *

concept("River N", "lettermark", "An N whose diagonal is a river between two banks.")
palette(ink="#0F4C5C", accent="#2A9D8F", dark="#0B3640", light="#F4F7F5", accent_dark="#5CC8BA")

frame = rect(140, 140, 720, 720, 150)
left, right = rect(140, 140, 190, 720), rect(670, 140, 190, 720)
# the river: one curve from corner to corner, the same curve shifted closes it
stream = path("M140 140 L360 140 C640 260 460 740 860 860 L640 860 C360 740 540 260 140 140 Z")
mark((left - stream.grow(26)) & frame, (right - stream.grow(26)) & frame, (stream & frame, "accent"))
word("nila", font="Outfit", weight=600, tracking=-10)
lockup("horizontal", scale=1.45, gap=0.4)
avatar(bg="paper", scale=0.66)
