# Sizes for channel pictures

Read from the platforms' own help pages on 26 December 2026. They change; when a page looks different, trust the page. Sizes in px.

| Where | Size | Keep in mind | Source |
|---|---|---|---|
| YouTube banner | 2560x1440, at least 2048x1152, up to 6 MB | words and logo only in the middle **1235x338 of a 2048x1152** picture (about 1544x422 at 2560x1440). Televisions show all of it, phones only the middle | [YouTube Help](https://support.google.com/youtube/answer/12950272?hl=en) |
| YouTube profile picture | upload `logo/avatar.png`; shown at 98x98 and smaller | square or round, no animation, up to 15 MB | [YouTube Help](https://support.google.com/youtube/answer/12950272?hl=en) |
| LinkedIn background (person) | 1584x396 | the profile photo covers the lower left | [LinkedIn Help](https://www.linkedin.com/help/linkedin/answer/a549049) |
| LinkedIn profile photo | at least 400x400, up to 8 MB | a face usually works better than a logo | same page |
| Medium picture in a story | 1192 wide or more | wide pictures work best as preview | [Medium Help](https://help.medium.com/hc/en-us/articles/215679797-Using-images) |
| Medium publication background | 1500 wide or more, about 8:1 | | [Medium Help](https://help.medium.com/hc/en-us/articles/34508714374679-Info-Homepage-Customizing-your-publication-settings-and-layout) |

| Paper, A4 | page with `data-size="1240x1754"`, then `bk.py picture PAGE.html --pdf` | light ground and dark ink: a full coloured page eats toner and dries wavy. Text 28 px (about 13 pt) or more, 60 px margin. Colours print duller; a print shop that wants CMYK converts the PDF | own measure |

**Usual, not confirmed** on an official page: Instagram posts and carousels 1080x1350, with the middle 1080x1080 free of cuts in the profile grid; Stories 1080x1920, with 250 px free above and below.

**Not confirmed** on an official page: LinkedIn company page cover and logo (guides disagree), LinkedIn feed pictures, YouTube watermark. Check there before making them.

## A banner that works

Build it as a page at 2560x1440 with `brand.css`. Let the picture or the signature colour run over the whole area, and put the promise ("Plain stories about data, every Sunday") inside the safe middle. Do not repeat the channel name in huge letters; it stands right below. View it once cut to the middle strip: that is what a phone shows.
