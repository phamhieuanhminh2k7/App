# Movement in short 2D explainers: rules code can follow

Frames are at 24 fps. [PAGE SAYS] = the linked page or its search summary states it. [MY GUESS] = my own starting value, not tested.

## 1. Easing and durations
- Entering: 225 ms (5 f), ease-out cubic-bezier(0,0,.2,1). [PAGE SAYS] https://m1.material.io/motion/duration-easing.html
- Leaving: 195 ms (5 f), ease-in cubic-bezier(.4,0,1,1). [PAGE SAYS] same link
- Moving on screen: about 300 ms, ease-in-out (.4,0,.2,1); large moves 375 ms; over 400 ms may drag. [PAGE SAYS] same link
- Small change 100 ms, big move up to 400 ms; avoid linear for things that travel. [PAGE SAYS] https://www.nngroup.com/articles/animation-duration/
- These are interface numbers. For a video watched on a phone, try 1.3 times longer: in 7 f, out 5 f, move 10 f. [MY GUESS]
- Linear only for steady flows: conveyor, rotation, queue creeping. [MY GUESS]
- Stagger list items by no more than 20 ms; do not wait for one to finish. [PAGE SAYS] https://m1.material.io/motion/choreography.html
- When each item should be counted, stagger 50-100 ms (1-2 f). [PAGE SAYS] https://motion.dev/tutorials/js-stagger
- Cap a whole staggered group at 500 ms. [MY GUESS]
- After a move ends, hold at least 12 f before the next idea moves. [MY GUESS]
- Text stays readable for at least 0.83 s and at most 7 s (subtitle range). [PAGE SAYS] https://open-design.ai/blog/on-screen-text-duration/

## 2. Principles
- Arcs: thrown things and limbs follow curves; only machines go straight. [PAGE SAYS] https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation
- Anticipation: show a preparation before an action. [PAGE SAYS] same link. Move 10% of the distance backwards over 4 f, only on big actions. [MY GUESS]
- Squash and stretch keeps volume. [PAGE SAYS] https://en.wikipedia.org/wiki/Squash_and_stretch . So scaleY = 1/scaleX; landing 1.2 x 0.83 for 2 f, flight 0.9 x 1.11; anchor at the contact point. [MY GUESS]
- Overshoot: pop-in scale 0 to 1.10 (6 f) to 1.00 (4 f). [MY GUESS]; no page gave a standard figure.
- Follow-through: each joint down a chain lags 1-3 f; hair tips 2-4 f, then settle 4-8 f. [PAGE SAYS] https://rebusfarm.net/blog/follow-through-and-overlapping-action-the-animation-principle-that-prevents-stiff-motion
- Secondary motion supports and never competes; change faces before or after a big move, not during. [PAGE SAYS] Wikipedia link above
- Staging: one main thing moves at a time; the others hold or barely drift. [MY GUESS] (the page asks only for one clear focus)

## 3. Flat figure
- Cartoon figure about 3 heads tall (realistic is about 7). [PAGE SAYS] https://learn.toonboom.com/modules/character-design/topic/character-proportions (search summary; page refused me)
- Head 1 H, body 1 H, legs 1 H; arms reach mid-thigh; thick round-ended lines. [MY GUESS]
- Walk, one stride = 24 f = two steps: contact 1, down 3, passing 7, up 10, contact 13, then mirrored 15, 19, 22; loop at 25 back to 1. [PAGE SAYS] https://www.adobe.com/in/creativecloud/roc/blog/video/animation-walk-cycle.html
- Urgent walk 12-16 f per stride, weary 28-32. Arms swing opposite to legs. [PAGE SAYS] same link
- Hip height in H: contact 0, down -0.06, passing +0.02, up +0.06. [MY GUESS]
- Keep the planted foot fixed on the ground; slide the background or body, never the foot. [MY GUESS]
- Blink: 2 f closing, 1 f shut, 3 f opening. Nervous: no shut frame. Tired or thinking: 3, 2, 4. Blink on head turns and realisations. [PAGE SAYS] https://www.bloopanimation.com/blinking-animation/
- Idle blink every 2-6 s, at irregular gaps. [MY GUESS] (people: 2-10 s, https://en.wikipedia.org/wiki/Blink [PAGE SAYS])
- Cartoon faces: mouth carries happiness, brows carry sadness (intensity more than accuracy). [PAGE SAYS] https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2021.687974/full
- V-shaped brows read as threat faster than the inverted shape. [PAGE SAYS] https://doi.org/10.3758%2FBF03212402 (search summary)
- So every dot-eye face gets brows and a mouth; dots alone are not enough. [MY GUESS]

## 4. Rhythm
- Cut or clear picture change every 2-4 s in strong Shorts; no method given. [PAGE SAYS] https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention
- Another creator page says a new beat every 5-7 s. [PAGE SAYS] https://virvid.ai/blog/best-shorts-length-retention-2026
- For animation: something small changes every 1-2 s; a whole new scene every 3-6 s. [MY GUESS]
- Picture and word belong at the same time, not one after the other. [PAGE SAYS] https://www.cambridge.org/core/books/multimedia-learning/temporal-contiguity-principle/2B975B185589B381663F342F0363515F
- Start the entrance about 5 f before the word, so it lands as the word begins. No page gave a lead. [MY GUESS]
- The voice is recorded first and sets the timing. [PAGE SAYS] https://kurzgesagt.org/youtube/
- Rest the eye: 0.5-1 s of near stillness after a payoff, keeping only blinks or a slow drift. [MY GUESS]

## Wrong turns
- Nothing found from Kurzgesagt, MinuteEarth or TED-Ed with movement numbers; no video was watched.
- Most duration numbers are for app interfaces, not films.
- Refused or broken: animationmentor.com (403), Toon Boom (403), angryanimator walk tutorial (500). IBM pages came back empty. Pluralsight walk pages returned a blog index, yet a search summary had quoted frames from one.
- Walk sources disagree: some put the lowest head at contact, others at the down pose. I used down.
- A popular squash demo (https://joshwcomeau.com/animation/squash-and-stretch) uses 1.5 x 0.8, which does not keep volume; do not copy it.
- Rhythm figures are vendor or creator blogs, not research. A research PDF on speaking rate came back unreadable.
- A search summary reported that one result (a Wikiwand page) held text addressed to AI readers; it was not followed, and I did not open the page.
