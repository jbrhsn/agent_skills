from logokit import *

concept("Night reader", "mascot", "An owl made of circles, with an open book as its wings.")
palette(ink="#2D2A4A", accent="#F2A541", dark="#1E1C33", light="#F5F0E6")

body = rect(220, 160, 560, 700, (120, 120, 280, 280))
ears = poly([(220, 330), (220, 90), (420, 190)], 26)
book_cut = rect(0, 690, 1000, 400)
eye = circle(368, 370, 122)
eyes = eye + eye.mirror(x=500)
pupils = circle(388, 370, 52) + circle(612, 370, 52)
shine = circle(406, 350, 16) + circle(594 + 36, 350, 16)
beak = poly([(500, 520), (456, 440), (544, 440)], 14)
wing = path("M500 640 C430 575 320 560 160 585 L160 800 C320 775 430 790 500 850 Z")
book = wing + wing.mirror(x=500) - rect(488, 600, 24, 300)
head = body + ears + ears.mirror(x=500) - (wing + wing.mirror(x=500)).grow(24) - book_cut      # nothing shows below the book
mark(head - eyes, pupils - shine, (beak, "accent"), (book, "accent"))
mono(head - eyes, pupils - shine, beak, book)
face = head - rect(0, 600, 1000, 400)
icon(face - eyes, pupils, (beak, "accent"))
mono(icon=(face - eyes - beak.grow(16)) + pupils + beak)
# white eyes must stay white: on dark the head gets a lighter colour, and in white alone only its outline
HEAD = "#8E84D8"
on_dark(mark=[(head - eyes, HEAD), (eyes - beak, "light"), (pupils - shine, "dark"), (beak, "accent"), (book, "accent")],
        icon=[(face - eyes, HEAD), (eyes - beak, "light"), (pupils, "dark"), (beak, "accent")],
        white=head.outline(20) + (eyes - pupils - beak.grow(16)) + shine + beak + book,
        icon_white=face.outline(26) + (eyes - pupils - beak.grow(16)) + beak)
word("nila", font="Fredoka", weight=600)
lockup("horizontal", scale=1.9, gap=0.4)
avatar(bg="paper", scale=0.78)
