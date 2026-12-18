---
title: Words on screen (kinetic typography)
for: text_anim, text_over, title
---
## L1
A text part: {"id":"<id>","kind":"text","style":"<style>","text":"WORDS","place":{"x":540,"y":800},"start":time,"end":time}. Styles of this video: headline (big, bold), body, label (on a dark box), caption (small). "size" overrides the style's size; "\n" breaks a line; "align": center|left|right.
Words that come in by themselves are ONE text with "reveal": typed letter by letter {"how":"letters","length":1.0}; word by word {"how":"words","length":1.2} (with a voice: {"how":"words","with":"<voice line>"}); a number counting up {"how":"count","length":1.5} ("text":"1,000,000 views"). Never fake it with several texts: the checker looks for the real property.
## L2
RECIPES (change ids, words and numbers)
- Word by word: ONE text part with all the words, "start":"marker(<beat>)", "reveal":{"how":"words","length":1.2}.
- Slide in: "enter":{"how":"slide","from":"left","length":0.3} on the text (it comes from outside that side and stops at its place).
- On a plate (a caption bubble, a chat strip): a style with "label_box":{"color":[255,255,255],"corners":34}; the plate fits the text by itself.
- Emphasis on one word: that word bigger (size x1.4) and "changes":[{"at":"marker(<beat>)","over":0.12,"ease":"pop","set":{"scale":1.15}},{"at":"marker(<beat>) + 0.12","over":0.12,"set":{"scale":1}}]. Only ONE emphasised word per beat.
- Typed: ONE text part, "reveal":{"how":"letters","length":1.0} (about 0.08 s a letter).
- Count up: ONE text part with the final number, "reveal":{"how":"count","length":1.5}.
- Count down (6, 5, 4...): ONE text part with the LAST number, "text":"1", "reveal":{"how":"count","from":6,"length":2.5,"ease":"straight"}.
- Out: "exit":{"how":"fade","length":0.15} or a change to opacity 0 before the next beat.
- A big number: size 220-300, alone in the middle, a short pop.
## L3
Exact numbers: headline 90-120 px, body 60-70, caption 40-48; at most 22 characters on a line at 100 px; at most 3 lines on screen at once; words of one beat appear within 0.6 s of its marker and stay at least 1 s; the block's middle at y 700-1100; keep 120 px between blocks.
Do the text of a beat in one go: all its parts in one `add` list. Every word of the beat's text must be on screen, spelled exactly as given, ONCE: one text for one quoted text, never a second copy and never pieces.
