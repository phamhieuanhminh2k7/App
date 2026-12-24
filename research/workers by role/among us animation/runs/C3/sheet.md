# SHARED SHEET (all workers; times in seconds)

**Names**
- Rooms: `mess` (MESS, meeting), `lab` (LAB), `power` (POWER), `engine` (ENGINE), `store` (STORE).
- Crew: red (impostor), blue, green, yellow, purple.

**Map agreements (so the timeline can be walked)**
- POWER lies wholly in the left half (right edge x ≤ 1000).
- MESS is at least 600 wide × 500 high. POWER is at least 500 × 500. Other rooms are at least 350 × 350.
- Walking distance along the corridors, centre to centre: mess→power ≤ 1600, mess→lab ≤ 1600, engine→power ≤ 1100.
- Corridors are at least 120 wide.

**Timeline**
| t | what happens |
|---|---|
| 0.0–1.0 | All five stand in mess, at least 100 apart. |
| 1.0 | All leave. blue and red go to power, green to lab, **yellow to engine**, **purple to store**. |
| by 5.0 | blue and red stand in power, green stands at the task spot in lab. |
| 5.0–9.0 | green's task (middle 7.0). |
| 10.0 | **Kill**: red kills blue in power, 90–130 apart. blue never moves again. |
| 10.0–10.6 | red stays at the kill spot, then walks out. |
| by 11.3 | red is wholly out of power and stays out. |
| 11.3–12.5 | yellow walks into power. Before 11.3 yellow is outside power. purple and green are never in power. |
| 12.5 | **Report**: yellow stands in power, 120–200 from the body, and stays until the meeting. |
| 14.0 | **Meeting** in mess. red, green, yellow and purple jump (`"jump":true`) to spots in mess at least 160 apart, and stand there to 20.0. |
| 15.0, 15.5, 16.0, 16.5 | **Votes**: green→red, yellow→red, purple→red, red→green. |
| 17.5 | **Eject** red. He has no new keys; he stays on his meeting spot. |

**Movement**
- Plan at most 450 units/s. Keep every centre at least 45 from walkable edges.
- Crew who stand still are at least 100 apart (the kill pair follows the kill distance above).

**Camera moments**
- 0.0–3.0: wide, all rooms on screen.
- 6.0–8.5: close on green (zoom ≥ 0.9).
- 9.6–11.0: close on red and blue in power (zoom ≥ 0.9).
- 11.8–12.8: close on yellow and the body (zoom ≥ 0.9).
- By 14.0 to the end: on mess, all four living on screen. Glide there from 12.8.
- The view centre moves at most 1500 units/s.

**Labels** (one at a time, placed near the top or bottom so they never cover the crew or body concerned)
- 10.2–11.8: the kill label.
- 12.7–14.0: `BODY FOUND`.
- 17.8–20.0: `RED WAS THE IMPOSTOR`.