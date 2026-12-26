# Hiding private details

`SC hide FILE` finds by pattern: mail addresses, phone numbers, UPI IDs, Aadhaar, PAN, card and account numbers, keys, tokens, passwords, and logins inside database addresses. It covers them, reads the result again, and repeats until nothing is found.

**It cannot know** that these are private. Look for each one yourself:

- names of people, customers, companies, schools
- faces and profile pictures
- street addresses, order and ticket numbers, booking codes
- balances, salaries, amounts that were not meant to be public
- internal links, project names, server names, other browser tabs, notifications
- QR codes and bar codes
- the same detail a second time, small, in a corner

```bash
SC hide shot.png --also "Asha Example" --also "Orbit Desk" --box 24 20 48 48
SC hide shot.png --keep "help@company.com"      # a public address may stay
SC hide config.py                               # letters become dots, lines stay in place
```

Run it again on the **original** with everything you want covered; the safe copy is written new each time. `--colour "#333333"` changes the bars. An error from `make` names the detail that is still showing. To allow a public one there, put `data-keep="help@company.com"` on that element or on `<html>`.

Why no blur or mosaic: the letters can be worked out again. A bar with a flat colour holds nothing.

The finished page holds only the cropped, covered pixels. The original and the uncropped part are not in it. File details such as the place of a phone photo are not copied.

A key that was already posted somewhere is not saved by a bar. Tell the user to replace that key.

The reading software would report usage to its maker by default; the scripts turn that off before it starts.
