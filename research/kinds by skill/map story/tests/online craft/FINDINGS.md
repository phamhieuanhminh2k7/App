# Map story (vertical, 45-60 s): rules code can follow

Frame 1080x1920, 30 fps. [PAGE SAYS] = read on that page (many are tool vendors, not standards). [MY GUESS] = mine, to be tested.

## Story
- Hook spoken and on screen by 1-2 s; spoken 5-10 words, on-screen 3-7. [PAGE SAYS] [vidIQ](https://vidiq.com/blog/post/viral-video-hooks-youtube-shorts/)
- Frame 1 already shows the place with the odd thing lit; no title card. [MY GUESS]
- One new thing per beat (a place, a line, or a number), appearing on the word that names it, up to 0.2 s early. [MY GUESS]
- Order: where in the world, then zoom in. [PAGE SAYS] [Moshion](https://moshion.app/resources/how-to-make-animated-maps-for-youtube)
- Something changes every 2-4 s; 8-14 scenes per video. [MY GUESS]
- Narration 150-190 wpm for new places. Count words from the real voice: at 210 wpm, 50 s is 175 words. [MY GUESS]

## Camera
- Zoom-and-pan with d3.interpolateZoom (van Wijk and Nuij): it zooms out, travels, zooms in. Its `duration` property is the recommended ms; curvature default is 1.414. [PAGE SAYS] [d3](https://d3js.org/d3-interpolate/zoom), formula |S|*1000*rho/1.414 in [source](https://raw.githubusercontent.com/d3/d3-interpolate/main/src/zoom.js)
- MapLibre's flyTo defaults: curve 1.42, speed 1.2. [PAGE SAYS] [MapLibre](https://maplibre.org/maplibre-gl-js/docs/API/type-aliases/FlyToOptions/)
- Clamp each move to 1.2-5 s; ease in and out; longer jumps get split. [MY GUESS]
- Slow moves of 4-6 s with soft easing; tilt only on a scene's last move. [PAGE SAYS] [Animaps](https://animaps.ai/blog/vox-style-map-animation)
- Hold 2-3 s after a reveal. [PAGE SAYS] same page. Another says 5-8 s per map [Moshion](https://moshion.app/resources/how-to-make-animated-maps-for-youtube); for Shorts keep the camera still that long at most while things on the map change. [MY GUESS]
- One big move at a time (no spin + tilt + zoom). [PAGE SAYS, search summary] [Animaps](https://animaps.ai/blog/how-to-create-stunning-map-animations-for-youtube)
- North up, no rotation, no bounce. During a hold, drift at most 3% scale. [MY GUESS]

## Highlight and colour
- Order: arrive, trace border, then fill, then label. Darken the outside only after the trace. [PAGE SAYS] [Animaps](https://animaps.ai/blog/vox-style-map-animation)
- One accent colour; everything else muted; one meaning per colour all video. Fill about 40% opacity. [PAGE SAYS] same, and [highlight guide](https://animaps.ai/guide/country-highlight-animation)
- Subject differs from background mainly in lightness; land stands in front of water; blur a still and the subject must still stand out. [PAGE SAYS] [Axis Maps](https://axismaps.com/guide/visual-hierarchy)
- Start values: water darker and cool, land neutral, borders thin grey, accent warm; a second side gets blue against orange, never red against green. [MY GUESS]
- Route: draws on in 2-4 s with a moving head; width 8-12 px; 3 px dark outline. [MY GUESS]

## Detail and honesty
- Natural Earth: 1:110m for world views, 1:50m zoomed-out countries, 1:10m close up. [PAGE SAYS] [Natural Earth](https://www.naturalearthdata.com/?p=12) (search summary). Scales do not match each other when swapped in one zoom. [PAGE SAYS] [KDE](https://community.kde.org/Marble/NaturalEarth) (search summary). So pick per scene, swap only at a cut. [MY GUESS]
- No roads, rivers or cities the narrator does not name. [MY GUESS]
- Comparing sizes: use an equal-area projection (Equal Earth), not Web Mercator. [PAGE SAYS] [EarthSky](https://earthsky.org/earth/mercator-projection-vs-equal-earth-projection-map/) (search summary). World and continent: globe or Equal Earth; one region: flat. [MY GUESS]
- Disputed borders dashed, fill neutral. [PAGE SAYS] [MapTiler](https://docs.maptiler.com/guides/map-design/disputed-borders-on-your-maps/) (search summary)
- Old borders carry their year on screen; a source for the data is kept. [MY GUESS]

## Labels
- Names 1-3 words, only places the narrator says. [PAGE SAYS] [Animaps](https://animaps.ai/blog/vox-style-map-animation)
- Point label up-right of its dot first, same gap everywhere; area names UPPERCASE, spaced across the area; water names italic; never upside down; coastal names in the water; do not cross borders. [PAGE SAYS] [Penn State](https://courses.ems.psu.edu/geog486/node/557)
- Label fades in after the camera settles. [PAGE SAYS, search summary] [Animaps](https://animaps.ai/blog/how-to-create-stunning-map-animations-for-youtube)
- Labels stay the same pixel size while zooming: names 44-64 px, at most 4 at once, collision boxes checked every frame. [MY GUESS]

## Safe zone and subtitles
- Keep clear: top 288 px, bottom 480-672 px, sides 108-162 px. No official figure. [PAGE SAYS] [Reap](https://reap.video/blog/short-form-video-safe-zones)
- So labels and subtitles stay inside x 108-918, y 288-1248 (map bleeds to the edges); camera targets centre on about (515, 700). [MY GUESS]
- Subtitles: max 2 lines, 42 characters a line, 20 characters/s. [PAGE SAYS] [Netflix](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977) (for long-form, not Shorts)
- For Shorts: 3-5 words a chunk, 60-72 px, bottom edge at y 1230; map labels keep out of that band. [MY GUESS]

## Common mistakes
Fast or constant camera; reveal with no pause; shading before showing where it is; several accent colours or many things pulsing; labels too small for phones or nobody mentions them; bright fill over busy base labels; holds too short to read ([Animaps](https://animaps.ai/blog/vox-style-map-animation), [guide](https://animaps.ai/guide/country-highlight-animation)). Also [MY GUESS]: comparing sizes on Mercator; subtitles covering the place being talked about.

## My wrong turns
- Much of the numeric advice comes from tool sellers' blogs; several lines rest only on search summaries (marked).
- Vox's Earth Studio interview and the EU disputed-territories page refused (403). I opened no Johnny Harris, RealLifeLore or Wendover tutorial itself.
- Found no measured limit for motion sickness in video, and no words-per-minute figure from YouTube.
- Nothing here was tried: no frame drawn.
