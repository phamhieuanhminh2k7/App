**SHARED SHEET** (seconds; names exactly as given; red is the impostor)

**Layout facts (map builds to these; route relies on them)**
1. `power` is at the TOP-LEFT, with no walkable area above it, and is at least 550×500. `store` is directly below it.
2. The corridor `"door"` is the straight link from store to power. The store-middle to power-middle walk is at most 850.
3. `mess` is top/middle right. mess-middle to power-middle is at most 1100, and lab-middle to power-middle is at most 1200.
4. Walks from mess: to lab at most 1200, to power at most 1800, to store (not passing through power) at most 1700. `engine` holds the other vent.
5. Power vent: about 180 above the power room's middle. mess must fit five seated crew.

**Timeline (fixed)**

| Second | What happens |
|---|---|
| 0.0–0.8 | All five stand in mess |
| 0.8 | All leave. green → lab (arrive by 3.4). yellow and purple → store together (arrive by 4.5). red and blue → power (arrive by 5.0) |
| 3.6–6.8 | green's task (middle is 5.2) |
| 7.8–11.0 | Door shut |
| 9.0 | Kill: red kills blue in power |
| 9.3–10.1 | red walks to the power vent |
| 10.6 | red jumps to engine (vent move) and stays there until the meeting |
| 11.0–12.7 | yellow and purple leave store and walk into power (not before 11.0) |
| 13.0 | yellow reports |
| 14.5 | Meeting in mess (the jump). Living: red, green, yellow, purple |
| 15.2, 15.6, 16.0, 16.4 | Votes: green→red, yellow→red, purple→red, red→green |
| 17.4 | red ejected |

**Stopping spots in power (dx,dy from the middle)**
- blue (−80, 0), red (+30, 0), yellow (+90, 0), purple (+90, +150).
- In store, yellow and purple stand 130 apart. They share the same leave and arrive times, so purple stays 80–300 from yellow from second 4 on.

**Camera moments**
- 0: `all`, holding until about 2.5.
- About 4.0–6.2: close on green, zoom 1.2.
- By 7.0 until 10.6: red stays on screen (look at red and blue), zoom 1.1. After the kill, keep both in frame.
- About 12.2–13.2: yellow and blue (body), zoom 1.1.
- Arrive by 14.5, hold to 20: look at red, green, yellow, purple, zoom 1.1. After 17.4, hold the same view.
- Glide no faster than 1500 units a second.

**Words (all at y=180, so they stay clear of crew near screen centre)**
- Kill label: 9.1–10.6.
- `BODY FOUND`: 13.1–14.4.
- `RED WAS THE IMPOSTOR`: 17.7–19.8, size small enough that width is at most 1040.
- No other labels.