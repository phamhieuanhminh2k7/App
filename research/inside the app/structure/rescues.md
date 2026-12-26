# Why Sonnet had to rescue Haiku in step 3 (looked up 26 December 2026, on the owner's question)

Out of `projects/<video>/flow/ledger.jsonl` (tokens, credits, the reason of every call) and `talk.jsonl` (what each worker was told, with the faults). Credits; 1000 = 1 dollar.

| Talk | Below the top | Sonnet, first call | Sonnet, called AGAIN for a later version | Sonnet rescue (calls, tokens in / out) | Sonnet retry | All Haiku |
|---|---|---|---|---|---|---|
| A | 1,481 | 443 | 435 | 348 (12; 93,989 / 16,042) | 21 | 233 |
| B | 1,723 | 479 | 685 | 225 (8; 62,699 / 9,984) | 33 | 301 |
| C | 1,788 | 540 | 514 | 319 (12; 78,073 / 16,286) | 146 | 270 |
| D | 2,145 | 525 | 706 | 464 (18; 108,535 / 24,665) | 139 | 311 |

Haiku: 27 to 36 first calls a video, and 31 to 50 RETRIES: it failed the code check more often than it passed at once.

## Who was rescued
The two workers of the words, in every video: `spots` (where the words stand) and `lines` (how they are broken). Then single scene workers (`standing`, `landing`, `hanging`, `beside_him`, `on_map`).

## Why they failed: the hand-over, not Haiku
1. **The manager's order and the code check contradict each other.** The Sonnet manager says "write Hague, not Haag", "write the year as 2013", "leave out dream"; the check demands every spoken word exactly as heard. Haiku cannot pass both.
2. **Haiku is asked for numbers.** `spots` must give places in percent; code then measures that the words lie on a chair, a face or outside the picture. Haiku never gets the free areas as numbers; the manager describes them in words. (Known since 24 December: code must work out every number.)
3. **Orders that cannot be filled.** Moment 19 of talk A: the map covers nearly the whole picture; no place is free; Sonnet's rescue failed on it too.
4. **One worker gets all moments at once** (`lines` and `spots`: 11 or 12 moments in one call).
5. **The worker is not told the list it must keep to.** "nobody asked for it" (it adds a thing the manager did not assign); "there is no verb 'draws'" (the allowed verbs are told only after the fault).

## Not separated
"Again" = managers and reviewers called once more for a later version of the film. How much of it came from the owner-like notes and how much from Claude's repairs of the app in the middle was not separated.
