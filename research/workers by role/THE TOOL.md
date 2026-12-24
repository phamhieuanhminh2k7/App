# The measuring tool: `tools/role_run.py` (24 December 2026)

## How to call it (from the app's folder, relative paths only)
- One call: `python tools/role_run.py --run "R" --role movement --model haiku --prompt-file p.txt --out answer.json`
  More: `--system-file f` (your own short system prompt), `--effort low`, `--think`, `--cache`, `--timeout 600`.
- The bill: `python tools/role_run.py --sum "R" --video-seconds 60`
- From Python (put `tools` on `sys.path`): `from role_run import call, call_many`
  `call_many([{"role":..., "model":..., "prompt": THE TEXT, "out": file}, ...], run="R", at_once=6)`
  Gives back, in order: ok, text, out, error, dollars, seconds, try. A failed call does not raise: look at `ok`.
- Every try is one line in `R/ledger.jsonl`. A failed call is tried once more. `--out` is written only when ok.
- The worker has no tools, no MCP, no CLAUDE.md, stands in the empty `R/scratch`. It saves nothing itself.

## Which models answered
`haiku` = `claude-haiku-5-5`, `sonnet` = `claude-sonnet-5-6`.

## The fixed cost of one empty call (measured: "Reply with the single word ok.")
| | tokens in | dollars haiku | dollars sonnet |
|---|---|---|---|
| with the flags (the default) | 714 haiku, 693 sonnet | 0.00007 | 0.0014 |
| without the flags, first call | 43,000 to 48,000 | 0.0061 | 0.104 |
| without the flags, again (cached) | 43,000 | 0.0028 | 0.0044 |

- With `--cache`: first call 0.00014 / 0.0028, the same prompt again 0.00001 / 0.0001. The cache costs double to
  write, so it is OFF by default; it pays only when the very same text is sent again.
- Price per million tokens that these numbers imply (worked out): haiku 0.10 in, 0.50 out; sonnet 2 in, 10 out.
- So the words the roles write and read are the bill, not the fixed cost. One sonnet manager look (1,057 in,
  188 out) cost 0.004; three haiku roles together cost 0.0006.

## Time and side by side
- Shortest call: about 1.2 seconds. A small role answer: 2 to 3 seconds.
- 12 haiku calls at once: all 12 ok, 5.3 seconds on the clock (51 seconds of model work). More was not tried.
  Each call is a program of its own, so keep `at_once` at 6 on this PC unless there is a reason.

## Traps
- **The twin folder:** Claude's Write tool, given the full path, put this very tool into OneDrive's other folder.
  Write files with relative paths from the shell, then check with `ls`.
- **Haiku writes hidden tokens** (about 300 for a small calculation whose answer is 11 letters) and no switch tried
  stopped it (thinking off, adaptive off, effort low). They are billed. Sonnet did not on that question.
- A call ended by the timeout is written with 0 tokens and 0 dollars, though the service may have counted some.
- The program still shows the worker the account's e-mail address, the date and the folder. It cannot be switched
  off here; CLAUDE.md is not among it (the worker was asked, and the count stays at about 700).
- Printing a worker's answer in Python on Windows can crash on signs like a long minus: first
  `sys.stdout.reconfigure(encoding="utf-8")`.
- The answer is raw text: a worker may wrap JSON in ``` fences. Strip them before reading it.
- `dollars` is what the program reports for API prices; on the owner's subscription nothing is charged per call.
