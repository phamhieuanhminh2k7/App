# Templates: one screen each. Change the words, keep sizes and gaps. `2000` = as wide as the zone, without the ceiling of "fill"
Look for all: {"font": "impact", "colours": {"paper": "#F2EEE6", "ink": "#16161A", "accent": "#E5391C", "night": "#12131A", "hot": "#FF5A36"}}

## 1. FULL PILE
When: a rule or a sum-up; every word matters.
```json
{"align": "left", "gap": 26, "lines": [{"say": "Every fold", "size": 2000}, {"say": "*doubles*", "size": 2000}, {"say": "everything", "size": 2000}, {"say": "before it", "size": 2000}]}
```

## 2. SMALL, GIANT
When: the usual one: a quiet lead-in, then one or two words that hit.
```json
{"align": "left", "gap": 28, "lines": [{"say": "The paper", "size": 120}, {"say": "*fights*", "size": 2000}, {"say": "*back.*", "size": 2000}]}
```

## 3. POSTER NUMBER
When: a number, or the first picture of the video: the giant word comes FIRST.
```json
{"align": "left", "gap": 40, "lines": [{"say": "*Ten*", "size": 2000}, {"say": "as wide as", "size": 130}, {"say": "your hand.", "size": 130}]}
```

## 4. CROPPED
When: too big for the picture; the word has 5 or more letters, only the outer two are cut.
```json
{"camera": [{"at": "start", "zoom": 1, "over": 0}], "align": "left", "gap": 0, "lines": [{"say": "Here your", "size": 130}, {"row": "space", "h": 490}, {"say": "*hands*", "size": 465, "xy": [540, 864]}, {"say": "give up.", "size": 130}]}
```

## 5. ALONE
When: small, nothing, silence; once or twice in a video, after something big.
```json
{"lines": [{"say": "It is nothing.", "size": 100}]}
```

## 6. TOWER
When: height, or anything long; the turned word is spoken before the small ones.
```json
{"camera": [{"at": "start", "zoom": 1, "over": 0}], "zone": [545, 288, 950, 1440], "align": "left", "place": "bottom", "gap": 24, "lines": [{"say": "*taller*", "size": 600, "turn": -90, "xy": [262, 960]}, {"say": "than the", "size": 120}, {"say": "tallest", "size": 120}, {"say": "building", "size": 120}, {"say": "on Earth.", "size": 120}]}
```

## 7. TILTED PILE
When: fight, trouble, anger; once in a video.
```json
{"zone": [150, 288, 930, 1440], "gap": 24, "camera": [{"at": "start", "turn": -7, "over": 0}], "lines": [{"say": "The paper", "size": 2000}, {"say": "*fights*", "size": 2000}, {"say": "back.", "size": 2000}]}
```

## 8. GROWING DOWN
When: a word said again and again, or something that grows.
```json
{"align": "left", "gap": 26, "lines": [{"say": "nothing,", "size": 90}, {"say": "nothing,", "size": 170}, {"say": "nothing.", "size": 280}, {"say": "*everything.*", "size": 2000, "gap": 70}]}
```

## 9. HIGH AND LOW
When: a contrast: but, yet; the gap is the pause.
```json
{"align": "left", "gap": 30, "lines": [{"say": "But numbers", "size": 130}, {"row": "space", "h": 420}, {"say": "never get", "size": 130}, {"say": "*tired.*", "size": 2000}]}
```

## 10. HORIZON
When: arriving somewhere; the last word stands in a new colour.
```json
{"ground": "night", "text": "paper", "align": "left", "gap": 40, "place": "bottom", "shapes": [{"kind": "rect", "x": 540, "y": 1512, "w": 1080, "h": 816, "colour": "accent", "in": "cut"}], "lines": [{"say": "Thirty:", "size": 130}, {"say": "you are in", "size": 130}, {"say": "*space.*", "size": 2000, "gap": 130, "colour": "paper"}]}
```
