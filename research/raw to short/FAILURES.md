# Wrong turns, as types (collecting and reading raw videos, 24 December 2026)
Each: what happened | how it was noticed | cost | what would prevent it.

1. **A made-up example was used as if it were real.** A helper called the downloader with video numbers it had invented as placeholders; TikTok answered "Your IP address is blocked from accessing this post", and the shared stop closed TikTok for all | the helper said so itself | TikTok lost at about 2 videos a person, four helpers idle | the tool accepts only numbers it has listed itself before. Whether it was a true block or only the answer to a number that does not exist is NOT known: it was not tried again, because the rule says stop.
2. **One shared stop, many hands.** The stop worked as meant, but the clumsiest of four helpers decided for all | their reports | as above | one helper alone per site; the good ids are fetched first.
3. **"Downloaded" was believed without looking for the sound.** All seven videos of `joel`, the best raw storyteller, came without a sound track (the server keeps it apart, the request took the first fitting file) | only when his numbers were all empty | he is lost as test material; downloads are closed | after each download: picture AND sound there? else fetch the sound too. **`tool/peertube.py` still has this fault.**
4. **All programs at once on somebody else's PC.** Several speech-to-text lanes ran beside downloads and another lead's work; the CPU stood at 100% and the owner's brother switched the PC off | the PC went off | an interrupted night | one heavy program at a time, few threads, low priority. `tool/analyse.py` is not yet limited by itself (it takes 3 threads for the ear and all for ffmpeg).
5. **A reading was taken for a fact.** The face finder sees no face in a 37-minute film with a man in it; the cut counter takes a vanishing caption, a laser flash or a hand for a cut and misses soft fades; the ear writes "Thanks for watching" into a silent film | the watchers opened the pictures | little | numbers only point; a still decides.
6. **The source shapes the result.** People were taken from where downloading is open, so makers and computer people are too many | when sorting | whole worlds are missing (`CATEGORIES.md`, end) | write the wished worlds first and count against them.
7. **"Raw" was read off the title.** "Authentic, no script" and posted long videos still hold cuts, filters, banners, burnt-in words | on the sheets | passages had to be chosen around them | truly raw footage only comes from a person who gives his own clips.
8. **A part changed under us.** The speech program could no longer open files itself | an error on the first four videos | minutes | give it the sound as numbers, the way `engine/measure.py` does.
9. **A good search word is not a good person.** Of 55 channels with many shorts and long videos most were copies of other people's videos, music or trailers | reading the titles | half an hour | look at one still of each before choosing.

## Refused
| Site | Answer | Then |
|---|---|---|
| YouTube | "Sign in to confirm you're not a bot" at the first video | stopped |
| Vimeo | "blocked due to its TLS fingerprint" | stopped |
| TikTok | worked, then "Your IP address is blocked from accessing this post" (see 1) | stopped; the stop file `C:\Users\Quan\raw-work\STOP-tiktok.txt` is for the owner to lift |
| Wikimedia Commons | search "too busy", twice | left |
| PeerTube (open servers) | no refusal; one file missing (404) | the main source |
