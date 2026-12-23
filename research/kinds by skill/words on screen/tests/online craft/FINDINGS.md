# Words on screen: rules for 1080x1920, 30 frames/s, 30-45 s

Labels: **M** measured. **E** official or expert rule. **B** blog or vendor. **G** my guess, test it.
"Onset" = frame where the voice starts the word.

## 1. Timing
- Word is readable from onset -3 frames to onset +1. Aim: start entrance at onset -2. **G**, built on **M**: viewers notice sound ahead of picture at about 45 ms, sound behind picture at about 125 ms. Early text is safer than late. This was tested on TV, not on words. [ITU BT.1359](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf)
- Subtitle practice: in at first audio frame, within 1-2 frames (at 24/s). Out at least 0.5 s after audio, if nothing follows. **E** [Netflix timing](https://partnerhelp.netflixstudios.com/hc/en-us/articles/360051554394-Timed-Text-Style-Guide-Subtitle-Timing-Guidelines)
- Every word stays 25 frames or more (0.83 s). **E**, same page and Netflix minimum. A phrase stays 15 frames or more after its last word. **E**. So words pile up into a phrase. They do not replace each other one by one. **G**
- Entrance: 4-8 frames. Large move: 12 at most. Exit: 2/3 of the entrance. **E** (100-500 ms, exits shorter) [NN/g](https://www.nngroup.com/articles/animation-duration/); frame choice **G**
- Reading: adults read 238 words/min silently (**M**, [Brysbaert](https://www.Gwern.net/doc/psychology/linguistics/2019-brysbaert.pdf)). One-word-at-a-time was fine at 250-350 and worse at 500 (**M**, from search summaries of [Di Nocera](https://iris.uniroma1.it/retrieve/e3835320-f382-15e8-e053-a505fe0a3de9/Di-Nocera_Rapid_2018.pdf) and others). Subtitle cap: 20 characters/s, 42 per line, 2 lines (**E**, [Netflix English](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-USA-Timed-Text-Style-Guide)).
- On screen at once: 7 words at most in the live phrase; 1-4 per line. Older words may stay if dimmed. **G**
- A voice pause of 0.3 s or more is where the screen clears or the camera moves. **G**

## 2. Movement
- Never linear. In: ease-out. Out: ease-in. **E** NN/g
- In: cubic-bezier(0.05,0.7,0.1,1). Out: (0.3,0,0.8,0.15). **E** [Material](https://github.com/material-components/material-components-android/blob/master/docs/theming/Motion.md)
- Overshoot: only on stressed words, 5-10 %. easeOutBack with 1.70158 gives about 10 %. **E** [UIZE](https://uize.com/reference/Uize.Curve.Rubber.html); limit **G**
- One new movement at a time. A word holds still 10 frames or more before anything moves it again. **G**
- Act the sense, **G**: fall = drop and land; shrink = scale to 40 %; split = halves part; wrong/no = line struck in 5 frames; repeat = copies 3 frames apart; numbers = count up in 15-20 frames, then hold 20; big = scale past the width. Use for 1 word in 6 at most.
- Camera: move over the poster inside one thought (10-20 frames, ease both ends). Cut for a new thought. No drifting while reading. **G**
- Motion blur helps fast moves (**E** [Adobe](https://helpx.adobe.com/after-effects/using/animating-text.html)). Blur only above 30 px/frame, half a frame long. **G**
- Looks cheap: linear moves, spin, many effect types, everything bouncing, constant wobble, glow plus shadow plus outline. **G**

## 3. Hierarchy and look (all G unless marked)
- Stressed word at least 1.8x the plain word. One stressed word per phrase.
- 1 font family, 2 weights (Bold, Black). No thin strokes.
- 1 background, 1 text colour, 1 accent. Accent only on stress.
- Big type tracking -0.01 to -0.03 em. Line height 0.9-1.0 in stacks. Check accents do not collide (Vietnamese needs more).
- Stack fills 70-100 % of the safe width and 30-60 % of safe height. Justify by scaling each line.
- Contrast: at least 4.5:1; 3:1 is allowed for large text (**E** [WCAG](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)). Aim for 7:1.

## 4. Phone
- No text under 60 px font size (3 % of height). Main words 120-260 px. **B** says minimum 48-55, normal 60-75 [blitzcut](https://blitzcutai.com/blog/best-caption-size-youtube-shorts-2026); main sizes **G**.
- **Code rule: all text inside x 120-888, y 288-1248.** This joins the strictest numbers below. **G** Background and shapes may fill everything.

| Source | top | bottom | left | right |
|---|---|---|---|---|
| YouTube, official, for vertical **ads** ([PDF](https://services.google.com/fh/files/misc/universalsafezones-youtube.pdf), no date seen) | 288 | 672 | 48 | 192 |
| Shorts unpaid, **B** ([AdManage](https://admanage.ai/youtube-shorts-safe-zone)) | 288 | 422 | 65 | 130 |
| TikTok, **B** measured template ([ManyPixels](https://www.manypixels.co/blog/social-media-design/tiktok-ad-specs)) | 240 | 660 | 120 | 120 |
| Reels, **B** quoting Meta ([Sirency](https://www.sirency.com/blog/instagram-reels-safe-zone)) | 269 | 672 | 65 | 65 |

TikTok says its zone changes with caption length ([page](https://ads.tiktok.com/resources/help/article/tiktok-auction-in-feed-ads)). **E**

## 5. Stay or leave
- Frame 1 already shows big words. No empty background, no logo intro. **G**
- The hook is complete within 3 s (90 frames). **B** [quoting TikTok](https://teleprompter.com/blog/tiktok-3-second-rule)
- Something changes every 1-3 s. **G**
- At least 4 layouts per video. Same layout or entrance twice in a row at most. **G**
- The end pays off the first line. No "watch my other video". **B** [Social Media Examiner](https://www.socialmediaexaminer.com/youtube-shorts-hooks-and-curiosity-loops-that-explode-your-views/) and others. Last frame can lead into the first. **G**
- Beginner faults, **G**: text moving while it must be read; gone too soon; every word equal; every word different; late words; text under app buttons.

## 6. Flashing
- At most 3 flashes in any 1 s. **E** [WCAG 2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html)
- A flash = a pair of opposite changes of 10 % or more in relative luminance, darker side below 0.80. It counts when the area is over 25 % of a 10-degree view (on a phone, assume any full picture). Saturated red (R/(R+G+B) >= 0.8) has its own rule.
- Broadcast uses the same count, over 25 % of the screen ([ITU BT.1702](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1702-3-202311-I!!PDF-E.pdf), search summary).
- **Code rule:** full-picture colour changes at least 15 frames apart. No red flashes. **G**

## What nobody could tell me
- How early written words may come before speech. No study found.
- Any tested value for words on screen, hold time per single word, size ratio, or rhythm in this kind.
- An official safe zone for unpaid Shorts, TikTok or Reels.
- What YouTube itself says keeps Shorts viewers. Only blogs turned up.
- Whether kinetic words are remembered better. One [eye-tracking study](https://documentserver.uhasselt.be/bitstream/1942/32698/1/impact-of-kinetic-typography-on-readers-attention.pdf) found attention differences; I did not read it in full.

## My own wrong turns
- I searched for text-before-speech research and got TV lip-sync only. I noticed because nothing mentioned text. So rule 1 is a guess.
- The ITU PDF came back unreadable. I noticed the saved file and read its pages, which also settled the sign direction.
- Safe-zone blogs contradicted each other. I noticed, and opened Google's own picture.
- I put two questions in one search (easing and staging). Only easing was answered, seen in the result.
- The BBC subtitle guide could not be fetched. The tool said so. I left it out.
- Search summaries blended many pages, so some advice had no clear source. I noticed when writing links, and marked those G.
