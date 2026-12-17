# From a scaffolded stub to a blog-style chapter

Read this before drafting a complete chapter. It is an original, constructed example of the target shape: a `create-learning-repo` stub whose brief and levels become one conversational article that climbs from first contact to expert judgment, with examples, analogies, and short stories carrying every idea. Take its moves. Do not reuse its topic, people, stories, headings, or sentences.

## Contents

- Input stub
- Author's plan
- Finished `learning.md`
- An activity file in the same voice
- Why this works

## Input stub

The stub as the helper generated it, after the learner added a note. Frontmatter, the brief's own comment, and the navigation footer are omitted here; they stay unchanged.

```markdown
# Lists

> Python Basics › Collections · chapter 1 of 3
>
> **This chapter serves:** Writing programs that keep track of many things at once.

<!-- Write the chapter here, above the brief, as one flowing article that takes the reader from the first level in the brief to the last. The brief says what to cover and how deep; its levels and topics are not headings to fill. -->

## Brief

**Purpose:** Almost every program keeps a collection of things; lists are where that starts.

**Depth required:** From creating a list to predicting what a list operation costs and choosing another structure when a list is the wrong tool.

**Completion check:** Given a small program that is slow or buggy because of how it uses a list, find the cause and fix it.

**Topics to cover:**

1. **Lists** — indexing, slicing, changing, sorting
2. **References and copies** — aliasing, shallow copies
3. **Costs** — append, insert at the front, membership tests

**Levels to reach:**

1. **Junior** — You use it correctly when someone tells you to.
2. **Senior** — You choose it under real constraints and know what it costs.

## My notes

Is a Python list the same thing as an array?

## Sources

<!-- Links you actually read. -->
```

The topic, goal, depth, and levels are all supplied, so no clarification is needed. The two levels are a depth target: the article must reach Senior judgment, but no heading is called Junior or Senior. The learner's note is a question the article should answer.

## Author's plan

- **Hook:** Zara's to-do app works for her own ten tasks, then freezes when a friend imports 200,000. The reader can picture it and wants to know why.
- **Climb:** using lists (index, slice, change, sort) → what a list holds (references, aliasing, the grid trap) → what operations cost (over-allocation, the front of the list, membership) → choosing a better tool.
- **Carriers:** numbered boxes and box zero; a bookmark analogy for slices; name tags on balloons for references; a tic-tac-toe story for the grid trap; a restaurant table booked with spare seats for over-allocation; a queue where everyone steps back for the front.
- **Thread:** Zara's app opens and closes the article; the middle uses its own small stories.
- **Guesses:** what `b.append` does to `a`; what the cheating grid prints; which of two loops is slower.
- **Ending:** the import finishes almost instantly, and the learner's note gets its answer.
- **Timeline:** the import runs first; the fix comes later the same evening. The import times were measured on CPython 3.9 with a scaled-down copy and extrapolated, and the article says the run was "still going after a minute", which holds.

These notes belong to the authoring process, not the finished chapter.

## Finished `learning.md`

---

# Lists

> Python Basics › Collections · chapter 1 of 3
>
> **This chapter serves:** Writing programs that keep track of many things at once.

Zara's to-do app was her pride and joy. Type a task, press Enter, and it popped up at the top of the list, newest first. She had ten tasks in it, and it was instant.

Then her friend Leo tried it. He had an old export with 200,000 tasks from years of over-planning, and he pressed Import. The progress bar crawled. After a minute it was still going. "Your app's broken," he texted.

It wasn't broken, exactly. Every line of Zara's code did what she meant. The problem was a few small choices about *how* she used Python lists, and by the end of this chapter you'll be able to spot every one of them and fix the import so it finishes almost instantly. First, though, let's meet the list properly.

## A row of numbered boxes, starting at zero

A list is Python's way of keeping several things in order, under one name:

```python
tasks = ["buy milk", "call Gran", "finish essay"]
```

Picture a row of boxes, each with a number painted on the front. Python starts counting at **zero**, so `"buy milk"` is in box 0, `"call Gran"` in box 1, and `"finish essay"` in box 2. That number is the **index**, and square brackets fetch what's in a box:

```python
tasks[0]     # 'buy milk'
tasks[2]     # 'finish essay'
tasks[-1]    # 'finish essay'
```

That last one is a nice shortcut: negative numbers count from the end, so `-1` is always the last box, whatever the length. Ask for box 3 here, though, and Python stops with an `IndexError`, because there is no fourth box.

Why zero and not one? The index says how many steps you take from the start of the row. The first box is zero steps away.

## Grabbing a slice

Sometimes you want a run of boxes, not one. A **slice** does that: `tasks[0:2]` gives `['buy milk', 'call Gran']`.

The rule that trips everyone up the first time: the slice includes the start and stops *before* the end. Think of the numbers as bookmarks placed *between* the boxes, not on them. `0:2` means "from bookmark 0 to bookmark 2", which wraps the first two boxes. Leave a number out and it runs to that end of the list, so `tasks[:2]` is the first two and `tasks[1:]` is everything after the first.

## Lists change, and that's the point

Unlike a string, a list can change after you make it:

```python
tasks.append("water plants")   # add to the end
tasks[1] = "call Gran back"    # replace box 1
tasks.remove("buy milk")       # remove the first box holding this value
```

And you can sort it in place with `tasks.sort()`. Sorting gets more useful with `key`, which says what to sort *by*. Say Zara wants the shortest tasks first: `tasks.sort(key=len)` sorts by each task's length instead of alphabetically. When two items tie, Python keeps them in their original order, which is called a **stable** sort. It sounds minor until you sort by date and then by priority and want the dates to stay in order within each priority.

At this point you can use lists comfortably, and most beginner programs never need more. Zara didn't either, until Leo's import. To see what went wrong, we need to look at what a list actually *holds*, and that's where it gets interesting.

## The copy that wasn't a copy

Try this one in your head before you read on:

```python
a = [1, 2, 3]
b = a
b.append(4)
print(a)
```

Does `a` still say `[1, 2, 3]`?

It prints `[1, 2, 3, 4]`. The line `b = a` didn't copy anything. Here's the mental picture that makes it obvious: names in Python are **name tags**, and a list is a balloon. `a = [1, 2, 3]` blows up a balloon and ties the tag `a` to it. `b = a` ties a second tag to the *same* balloon. Pull on either string and you're pulling the same balloon. Two names for one object is called **aliasing**.

If you want a separate list, ask for one: `b = a.copy()` or `b = a[:]`. Now there are two balloons.

The same picture explains what's inside a list. The boxes don't hold the objects themselves. Each box holds a string tied to an object somewhere else. Programmers call that string a **reference**. That detail sounds academic, so here's what it does in practice.

## The tic-tac-toe board that cheated

Amira was building a tic-tac-toe game and needed a 3-by-3 board of zeros. She'd learned that `[0] * 3` makes `[0, 0, 0]`, so she did the obvious thing:

```python
board = [[0] * 3] * 3
board[0][0] = "X"
print(board)
```

Before you look: what do you expect to see?

```python
[['X', 0, 0], ['X', 0, 0], ['X', 0, 0]]
```

One move, and X appears in three rows at once. `* 3` copied the *references*, not the row, so all three boxes of `board` are tied to the same inner list. Change it through any of them and all three "rows" change, because there's only one row.

The fix builds a fresh row each time:

```python
board = [[0] * 3 for _ in range(3)]
```

That's a **list comprehension**: "make `[0] * 3`, once for each of three turns". Each turn makes a new balloon. (The inner `[0] * 3` is safe because numbers can't be changed in place; the trap only bites with things that can, like lists.)

One more consequence while we're here. `a.copy()` is a **shallow** copy: a new outer list whose boxes point at the *same* inner objects. For a list of numbers or strings that's all you need. For a list of lists, use `copy.deepcopy(a)` when you need the inner lists copied too.

## Why append is almost always fast

Now for costs, which is where Zara's problem lives.

Under the hood, CPython (the Python most people use) keeps a list's references in one continuous block of memory, like a row of seats. Fetching box 5,000 is instant, because Python can work out exactly where seat 5,000 is.

But a continuous row has a problem: what happens when it's full and you append? Python has to find a bigger block and move every reference across. If it did that on every append, building a big list would be painfully slow.

So it cheats, politely. When it grows a list, it books extra room, like reserving a table for eight when six friends have confirmed so latecomers can sit without everyone moving. You can watch it happen with `sys.getsizeof`, which reports the bytes the list itself uses:

```python
import sys
items = []
for n in range(1, 18):
    items.append(n)
    print(n, sys.getsizeof(items))
```

On 64-bit CPython 3.9 the size jumps only at certain lengths: 88 bytes at length 1 (room for 4), 120 at 5 (room for 8), 184 at 9 (room for 16), and 248 at 17 (room for 24). Between jumps, appending just fills a seat that was already booked. The spare room grows with the list, so the expensive moves get rarer and rarer. Averaged over many appends, each one costs a small, constant amount of work. That's what people mean by **amortised constant time**. (Exact sizes vary between Python versions and machines; the pattern of occasional jumps is what matters.)

## Why the front of the list is expensive

Appending is cheap because nothing has to move. Now think about Zara's "newest first" feature, which used `tasks.insert(0, task)`.

Picture a queue of 200,000 people and a newcomer who must go to the front. Everyone takes one step back. That's exactly what a list does: to open box 0, every reference in the list shifts one seat along. One insert into a big list is still quick, because shifting is fast. But Leo's import did it 200,000 times, each time to a longer list. The work grows with the *square* of the list's length.

Which of these do you think is slower, and by how much?

```python
for i in range(100_000):
    items.append(i)

for i in range(100_000):
    items.insert(0, i)
```

On one laptop running CPython 3.9, the append loop took about 2 milliseconds and the insert loop about 1.1 seconds: hundreds of times slower for the same number of items. Your numbers will differ, but the gap won't close.

## Asking "is it in there?" 200,000 times

Zara had one more line in her import, and it's the one people miss:

```python
if task not in tasks:
    tasks.insert(0, task)
```

Sensible: don't import duplicates. But how does `in` find out? It walks the boxes one by one, comparing, until it finds a match or reaches the end. For a new task, there's no match, so it checks *every* box. Do that for each of 200,000 tasks against a list that keeps growing, and you have billions of comparisons. That, plus the inserts, is why the progress bar crawled.

A **set** answers "is it in there?" differently. It files each item under a number computed from the item itself (its **hash**), like a library that shelves books by a code on the spine, so it goes straight to the right shelf instead of walking the aisle. Checking membership in a set takes about the same time whether it holds ten items or ten million. The catch: a set has no order and holds each item once, so it complements a list rather than replacing it.

## Fixing Zara's app

Here's the import with each cost named and removed. Python's `collections` module has a **deque** (say "deck"), a double-ended queue built so that adding at either end is cheap.

```python
from collections import deque

def import_tasks(rows):
    tasks = deque()
    seen = set()
    for task in rows:
        if task not in seen:          # set lookup: no walking the list
            seen.add(task)
            tasks.appendleft(task)    # cheap at the front, unlike list.insert(0, ...)
    return tasks
```

Walk through the reasoning. Newest-first needs cheap additions at the front, so a deque replaces `insert(0, ...)`. Skipping duplicates needs a fast "have I seen this?", so a set sits beside the deque. The order still lives in the deque, so the app shows the tasks exactly as before.

On the same laptop, a scaled-down version of Leo's import with 40,000 tasks went from about 4 seconds to under 4 milliseconds. At 200,000 the old version would take more than a minute. The new one finishes before Leo can lift his finger off the button.

The deque isn't free either: fetching a box from the middle of a deque is slower than from a list. Choosing a structure means choosing which operations you need to be cheap.

## Your turn: the arcade leaderboard

Ravi runs the high-score screen in an arcade game. His code keeps `scores` as a list of player names in the order they played. Every time a game ends, it runs `if name not in scores: scores.insert(0, name)` to show newcomers at the top. The screen only ever displays the 10 most recent new players. After a busy weekend, the list holds 500,000 names and the end-of-game screen has started to stutter.

You need paper or an editor and about fifteen minutes. Start by listing each operation the code performs per game and what each one costs as the list grows. Then propose a fix, and check it against Ravi's requirements: newcomers first, no duplicates, only 10 shown.

<details>
<summary>Check your reasoning</summary>

Two operations grow with the list: `name not in scores` walks the whole list, and `insert(0, ...)` shifts every reference. Both get slower every game.

A strong fix keeps a set of every name seen, for the duplicate check, and a `deque(maxlen=10)` for the screen. `appendleft` adds a newcomer at the front, and `maxlen=10` quietly drops the oldest from the other end, so the screen's structure never grows past 10. The set still grows with the number of players, but its lookups stay fast.

If you used a set alone, you lost the order. If you kept the list and only added the set, the duplicate check is fixed but the inserts still crawl. If you sliced `scores[:10]` for display, you fixed the screen but not the growing cost of updating the list.

</details>

## So is a list the same as an array?

Close, but not quite, and now you can see why. In many languages an **array** is a fixed-size row of boxes that all hold the same kind of value directly, such as raw numbers. A Python list is a *dynamic* array of references: it grows itself by booking spare room, and its boxes can point at anything, including other lists. When you need millions of plain numbers packed tightly, Python's `array` module, or the NumPy library you'll meet later, stores the values directly and uses far less memory.

## Back to the import button

That evening Zara shipped the fix. Leo pressed Import again, and his 200,000 tasks appeared, newest first, before the progress bar had time to draw. Next time a list feels slow, ask two questions: am I adding or removing at the front, and am I asking "is it in there?" over and over? Those two account for most of the trouble you'll meet.

*Zara, Leo, Amira, and Ravi are invented. Timings were measured once on CPython 3.9 on one laptop and are indicative only.*

## Brief

<details>
<summary>What this chapter was asked to cover</summary>

**Purpose:** Almost every program keeps a collection of things; lists are where that starts.

…the rest of the brief, unchanged…

</details>

## My notes

Is a Python list the same thing as an array?

## Sources

<!-- Links you actually read. -->

---

## An activity file in the same voice

A slot from the generated `practice.md`, before and after. The heading keeps its number and gains a title, the task becomes a small scene, and the learner fields stay empty.

Before:

```markdown
## Task 2

**Task:**

**Tier:** <!-- junior | senior -->

**What done looks like:**

**What I actually did:**

**What broke:**
```

After:

```markdown
## Task 2: The playlist that skips songs

**Task:** Your friend's music app removes songs she has already heard with `for song in playlist: if song in heard: playlist.remove(song)`. Some heard songs survive the loop, and nobody can work out why. Run it on a short playlist where two heard songs sit next to each other, explain what goes wrong, and fix it so every heard song is removed and the rest keep their order.

**Tier:** junior

**What done looks like:** an explanation of why the loop skips items, a fixed version, and a test case where two heard songs are adjacent.

**What I actually did:**

**What broke:**
```

## Why this works

- It opens on a person with a problem the reader wants solved, and the chapter's promise is that problem, not a list of learning outcomes.
- The levels from the brief shaped the climb (use it, then what it holds, then what it costs and what to choose instead) without a single heading named after a level.
- Each idea arrives with something concrete: boxes and box zero, bookmarks between boxes, balloons and name tags, the cheating board, the restaurant table, the queue stepping back.
- The middle uses its own short stories (Amira's board) while Zara's app opens and closes the article, so the thread holds without forcing every idea into one plot.
- The reader guesses three times before an answer, and one sentence marks the climb from "you can use lists" to "what a list holds".
- Measured numbers say where and how they were measured; nothing is presented as universal.
- The worked fix exposes its reasoning and names its own cost, and the attempt changes the conditions (a size limit, a different scale) so it can't be copied.
- The brief folds away below the article, the learner's note stays in `My notes` and gets an answer, and the activity file keeps its numbering, labels, and empty learner fields.
