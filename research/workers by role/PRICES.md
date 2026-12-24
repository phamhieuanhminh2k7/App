# How the price of a Claude call is made (official pages, read 24 December 2026)

## In 12 lines
1. You pay per **token** (a piece of a word; 100,000 tokens is about 55,000 words): what you SEND (input) and what comes BACK (output, 5 times dearer).
2. Haiku 5.5 is $0.10 in / $0.50 out per million. Sonnet 5.6 is $2 / $10, 20 times more. Opus 5.6 is $4 / $20.
3. **Your 5x claim is TRUE, for Haiku 5.5 only:** a prompt over 100,000 tokens costs 5 times more, in AND out, on the whole call, not only on the part above.
4. **Cache read** = text sent before comes back almost free (10 times cheaper on Haiku, 20 times on Sonnet). Putting it there costs a bit extra once.
5. **Batch** = half price, but the answer mostly comes within 1 hour, sometimes up to 24. Not for a waiting user. The `claude` program does not use it.
6. A model remembers nothing: an agent with tools sends its whole talk again at every turn. Ten turns cost 3 to 8 times one answer.
7. Thinking is paid as output, even when you never see it.
8. In a job of 1 Sonnet manager and 8 Haiku workers (my sizes), the manager is about 88% of the money: $0.11 of $0.13.
9. So save on the manager first: let it read a short summary, write little, never check worker by worker. Redoing a Haiku is cheaper than Sonnet looking at it.
10. Run plain, `claude -p` adds about 43,000 tokens of its own to every call. Stripped down it adds about 700 (measured here).
11. The shared sheet is read from cache only if it sits in the **system prompt**, the same for all workers (measured here: 4 times cheaper).
12. 50 Haiku calls at once fit the normal API limits; a brand new account or a sudden burst can still be refused for a moment. Your plan has its own limits.

## 1. Price per million tokens (dollars)
Source: https://platform.claude.com/docs/en/about-claude/pricing

| Model (exact id) | In | Cache write 5 min | Cache write 1 h | Cache read | Out | Batch in / out |
|---|---|---|---|---|---|---|
| `claude-haiku-5-5`, prompt up to 100k | 0.10 | 0.125 | 0.20 | 0.01 | 0.50 | 0.05 / 0.25 |
| `claude-haiku-5-5`, prompt over 100k | 0.50 | 0.625 | 1.00 | 0.05 | 2.50 | 0.25 / 1.25 |
| `claude-sonnet-5-6` | 2 | 2.50 | 4 | 0.10 | 10 | 1 / 5 |
| `claude-opus-5-6` | 4 | 5 | 8 | 0.20 | 20 | 2 / 10 |

Example, one call with 4,000 tokens in and 3,000 out: Haiku $0.0019, Sonnet $0.038, Opus $0.076.

## 2. Prompt caching
Source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- **Written:** the start of a request up to a marked point, in the order tools, then system prompt, then messages. **Read:** a later request whose start is exactly the same, letter for letter.
- **Price:** write 1.25x input (5 minutes) or 2x (1 hour); read 0.1x (Haiku), 0.05x (Sonnet, Opus 5.6). 5 minutes pays off after 1 read, 1 hour after 2.
- **Life:** 5 minutes by default, or 1 hour; each use restarts the clock. The clock starts when the request starts.
- **Smallest size:** 512 tokens for all three. Below that nothing is cached and no error is shown.
- **Parallel calls:** a cache exists only once the first answer has STARTED. Eight calls fired together all pay full.
- **What breaks it:** any change at or before the marked point (a date, a name, one letter); another model; changed tools; changed JSON schema (`output_config.format`, https://platform.claude.com/docs/en/build-with-claude/structured-outputs); fast mode on/off; web search on/off; changed effort or thinking settings (partly, depends on model); adding pictures (breaks the messages part).
- **Order for most cache:** what never changes first (tools, rules, shared sheet), what differs per call last. The mark belongs at the END of the identical part; a mark after changing text never gets a read.
- Example (Haiku, 8 calls, 3,000-token sheet): without cache $0.0024; one write plus 7 reads $0.0006.

## 3. Batch
Source: https://platform.claude.com/docs/en/build-with-claude/batch-processing
- Half price on everything. "Most batches" finish within 1 hour; up to 24 hours, then what is unfinished expires (not billed).
- Combines with caching (the discounts multiply), but cache hits are best effort: typically 30% to 98%.
- While a user waits: **no.** Manager, then workers, then manager would be three batches one after another. Good for overnight tests and re-runs.
- It is a separate API door. I found nothing offering it through the `claude` program.
- Example: the job in the limits below, $0.128 normal, about $0.064 in batch.

## 4. Long prompts, window, output
Sources: pricing page ("Long context pricing"), https://platform.claude.com/docs/en/models/overview
| | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
|---|---|---|---|
| Higher price above a size | **yes, above 100,000** | no | no |
| Context window (all it can hold) | 1M | 1M | 1M |
| Largest answer | 128K (300K in batch, beta) | 128K | 128K |
- There is no "above 200k" price on any of the three: Sonnet and Opus bill a 900k request at the same rate as a 9k one.
- The 100k counts ALL input, cache reads and writes included. Each request is judged alone.
- Example: 90,000 in + 3,000 out = $0.0105. 101,000 in + 3,000 out = $0.058. **11,000 more tokens, 5.5 times the bill.**

## 5. Why many turns cost so much
Source: https://platform.claude.com/docs/en/build-with-claude/working-with-messages ("stateless": the full history is sent with each request); https://code.claude.com/docs/en/costs ("another request" for each batch of tool results).
Turn 10 pays again for turns 1 to 9. Example (my sizes: starts at 4,000 tokens, grows 2,000 a turn, 10 turns, 500 out each, Haiku):

| Worker | One | Eight |
|---|---|---|
| Answers once (3,000 out) | $0.0019 | $0.015 |
| Tools, 10 turns, cached | $0.0063 | $0.051 |
| Tools, 10 turns, not cached | $0.0155 | $0.124 |

Tools also add their own text: 286 tokens for the tool instructions on Haiku 5.5 plus every tool's description (pricing page, "Tool use pricing").

## 6. Output, thinking, faster tiers
Sources: https://platform.claude.com/docs/en/build-with-claude/thinking/pricing , .../thinking/reference/configuration , .../effort , .../fast-mode , https://platform.claude.com/docs/en/api/service-tiers
- `max_tokens` is the hard ceiling for thinking AND text together.
- Thinking is billed as output. Kept thinking of earlier turns is billed again as input. "Extended thinking" (a token budget) is not accepted on these three; they use "adaptive" (the model decides), steered by **effort** (low, medium = default, high, xhigh, max).
- Thinking can be switched OFF on Haiku 5.5 (at high effort or lower); not on Sonnet 5.6 or Opus 5.6.
- Example: 3,000 thinking tokens cost $0.0015 on Haiku (the worker's price almost doubles), $0.03 on Sonnet.
- Fast mode: none for Haiku or Sonnet. Opus 5.6: $8 / $40, but on the Claude API it is not offered, only on Google Cloud (corrects this morning's note).
- Priority tier: legacy, no longer sold, not for these three models. US-only processing: 1.1x.

## 7. Rate limits (API account)
Source: https://platform.claude.com/docs/en/api/rate-limits

| Haiku 5.5 | Requests / min | Input tokens / min | Output tokens / min | Monthly spend cap |
|---|---|---|---|---|
| Start | 4,000 | 2,000,000 | 400,000 | $500 |
| Build | 10,000 | 5,000,000 | 1,000,000 | $1,000 |
| Scale | 13,000 | 10,000,000 | 2,000,000 | $200,000 |

- 50 calls of 4,000 in and 3,000 out = 200,000 in, 150,000 out: fits Start. Sonnet 5.6 has the same Start numbers.
- Can still be refused (error 429): a new account may start in an "Evaluation" tier with lower, unpublished limits; "ramp limits" refuse a sharp rise, even a burst within seconds. Code must wait and retry.
- Cache reads do not count against input tokens per minute.
- Example: those 50 calls cost 50 x $0.0019 = $0.095; the $500 Start cap is about 260,000 of them.

## 8. Your subscription through `claude -p`
Sources: https://code.claude.com/docs/en/prompt-caching , https://code.claude.com/docs/en/costs , https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work , https://support.claude.com/en/articles/19096155-holiday-2026-usage-promotion
- No money per call inside the plan: a 5-hour limit and a weekly limit, shared with claude.ai. The dollar figure the program prints is an estimate at API prices, not your bill.
- What eats the limit, as written: length of the talk, model, effort, tools. **No formula is published**, also none for cache reads.
- `-p` calls get the 1-hour cache (write 2x); subagents get 5 minutes. Past the plan limit (paid credits) it drops to 5 minutes.
- Two sessions share a cache only with the same model and the same start. Run plain, the start names the folder and the git state.
- Holiday offer: until 3 January 2027, 4pm Pacific, usage counts half (Pro, Max, Ultra, Team); not for the API. **Do not set normal limits from what you see this week.**
- Example: one stripped Haiku "ok" shows as $0.00014, the same call run plain as $0.0061: the plan is used by what is sent, so stripping matters there too (how much of the limit each takes is not published).

## Measured here (Haiku and Sonnet, through `tools/role_run.py`)
Folders `tool check/fixed` (made by another worker today) and `prices check` (mine, 5 calls, under $0.003).

| One "say ok" call | Tokens of prompt | Haiku | Sonnet |
|---|---|---|---|
| `claude -p` as it comes, first | 43,000 to 48,000 | $0.0061 | $0.104 |
| as it comes, repeated | 43,000 to 44,000 | $0.0028 | $0.0044 |
| stripped (own system prompt, no tools, no settings), first | about 700 | $0.00014 | $0.0028 |
| stripped, repeated | about 700 | $0.00001 | $0.0001 |

| Shared sheet of about 2,700 tokens | 2nd worker reads from cache | Its cost |
|---|---|---|
| in the system prompt | 2,728 tokens (also from another run folder) | $0.00016 |
| at the top of the message | nothing | $0.00068 |

## LIMITS FOR A WORKER
**The one job used below** (sizes are my guess, not measured; API prices, no thinking unless said):
manager call 1 (2,000 in, 4,000 out: roles and sheet) $0.044; 8 roles (3,000 sheet + 1,000 own in, 3,000 out) $0.0152; manager call 2 (27,000 in: all files, 1,500 out) $0.069. **Job $0.128.**

| # | Rule | Saving in this job |
|---|---|---|
| 1 | **The manager reads a summary made by code** (about 6,000 tokens), not the eight files. | $0.042 of $0.128 (a third) |
| 2 | **The manager writes short:** sheet and role list within 2,000 tokens, verdict within 500, effort no higher than medium. | $0.030 |
| 3 | **The manager is called twice, never once per worker.** One Sonnet look at one 3,000-token file ($0.011) costs as much as 6 Haiku roles. A doubtful role is better redone ($0.002), with code to compare. | 8 reviews avoided: $0.088 |
| 4 | **Every call stripped:** own system prompt, no tools, no MCP, no settings, no CLAUDE.md. | about $0.03 (all warm) to $0.13 (manager cold) |
| 5 | **A role answers in one turn, no tools.** Code gives it what it needs and writes its file. | $0.035 against cached 10-turn workers; $0.11 against uncached |
| 6 | **The shared sheet goes in the system prompt, byte for byte the same for all roles;** no date, run name or role name in it. What differs goes in the message. | through `claude` $0.004 (measured pattern); small money, more with a longer sheet |
| 7 | **Send one role first, start the other seven when it has answered** (or after a few seconds). Otherwise all eight pay the write. | the same $0.004 as rule 6, lost without this |
| 8 | **All roles: same model, same effort, same (or no) JSON schema.** Each difference can make its own cache. | protects rules 6 and 7 |
| 9 | **A role's prompt stays under 30,000 tokens; code refuses above 60,000.** Never near 100,000: earlier turns, thinking and the program's own text count too. | one role over the line costs $0.058 instead of about $0.002; all eight: $0.46 |
| 10 | **A role's file stays under 3,000 tokens;** ask for data, not prose. Halving it halves the output. | $0.006, and $0.024 less for the manager if it reads the files |
| 11 | **Workers think only when a test shows it helps** (Haiku: thinking off or low effort). | 3,000 thinking tokens each = $0.012 more per job |
| 12 | **A fix goes to the named role and those that depend on it; code names them.** Old file in, new file out, $0.0022 each. | 2 roles: $0.004 instead of $0.128; with a Sonnet to decide who, $0.015 |
| 13 | **Batch only when nobody waits** (tests, night re-runs). | $0.064 |
| 14 | **Do not keep a cache warm for a later fix.** Writing the sheet again costs $0.0006. | nothing to gain |

**What this means for the target.** Even the unimproved job is $0.13; with rules 1 and 2 about $0.06. If one job were 20 seconds of video (my guess), that is $0.18 to $0.38 a minute, well under $1. The real risks to the price are tool loops, the unstripped program, thinking, and the manager reading everything.

## What I could not settle
- How cache reads count against the subscription limit: not published.
- Where the `claude` program sets its cache marks: not published for `--system-prompt`; the table above is one small measurement, repeat it with real sheets.
- The limits of the "Evaluation" tier and the size of ramp steps: not published.
- Effect of these limits on QUALITY: not touched here. All sizes of the example job are guesses until the ledgers of the test runs say.
- `tools/role_run.py` starts its calls together (`call_many`): rule 7 needs one call first there (I did not change it).
