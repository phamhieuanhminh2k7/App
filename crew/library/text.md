---
title: Words on screen (kinetic typography)
for: text_anim, text_over, title
---
## L1
A text part: {"id":"<id>","kind":"text","style":"<style>","text":"WORDS","place":{"x":540,"y":800},"start":time,"end":time}. Styles of this video: headline (big, bold), body, label (on a dark box), caption (small). "size" overrides the style's size; "\n" breaks a line; "align": center|left|right.
## L2
RECIPES (change ids, words and numbers)
- Word by word: one text part per word, each with "start":"marker(<beat>) + k*0.18", "enter":{"how":"pop","length":0.15}, on one line or stacked, 30 px apart; all end together.
- Slide in: start it 300 px to the side with opacity 0, then "changes":[{"at":"<its start>","over":0.25,"ease":"smooth","set":{"x":540,"opacity":1}}].
- Emphasis on one word: that word bigger (size x1.4) and "changes":[{"at":"marker(<beat>)","over":0.12,"ease":"pop","set":{"scale":1.15}},{"at":"marker(<beat>) + 0.12","over":0.12,"set":{"scale":1}}]. Only ONE emphasised word per beat.
- Typewriter: the same text cut into growing pieces ("C", "Ca", "Cat") at the same place, each a part of its own lasting 0.06 s, the last one staying.
- Out: "exit":{"how":"fade","length":0.15} or a change to opacity 0 before the next beat.
- A big number: size 220-300, alone in the middle, a short pop.
## L3
Exact numbers: headline 90-120 px, body 60-70, caption 40-48; at most 22 characters on a line at 100 px; at most 3 lines on screen at once; words of one beat appear within 0.6 s of its marker and stay at least 1 s; the block's middle at y 700-1100; keep 120 px between blocks.
Do the text of a beat in one go: all its parts in one `add` list. Every word of the beat's text must be on screen, spelled exactly as given.
