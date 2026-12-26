from logokit import *

concept("Moonrise", "negative-space", "The moon rises out of an open book: the pages are cut out of the disc.")
palette(ink="#1B2A49", accent="#DD9F2E", dark="#131E36", light="#F6F1E4", paper="#FFFFFF")

moon = circle(500, 470, 330)
# one page: its upper edge is a soft curve that dips to the spine; the other page is its mirror
page = path("M500 640 C430 560 300 540 130 570 L130 800 C300 770 430 790 500 860 Z")
book = page + page.mirror(x=500)
spine = rect(488, 600, 24, 300)
mark((moon - book.grow(26), "accent"), book - spine)
mono(moon - book.grow(26), book - spine)
word("Nila", font="Young Serif", tracking=-5)
lockup("horizontal", scale=1.75, gap=0.42)
avatar(bg="ink", scale=0.68)
