- 25 Dec: looked: Codex is not installed on this PC (no `codex`, not in npm, no `.codex` folder). Nothing was installed or signed in.
- 25 Dec: read OpenAI's pages on `codex exec`, models, prices, settings, and the form of its answers in its public code.
- 25 Dec: `engine/supplier.py`, `engine/gpt_models.json`, the small lines in the shared files.
- 25 Dec: `tools/test_supplier.py`: 34 passed, 0 failed.
- 25 Dec: other checks. As they are, on the PC with three games and the other leads' work: `test_flow` red twice (3 or 4 cases in the first run, 4 in the second, and it broke off both times), `test_runs` 77 passed, 4 failed. Not the same cases each time.
  Saving one small file took 0.4 s (up to 1.6 s) then, and these checks wait 8 s. In the first `test_flow` run `flow_work.py` was also being changed by another lead.
- 25 Dec: the same checks with only the wait for the disk taken out (`os.fsync` does nothing, set from outside, no check changed): `test_flow` 267 passed, 0 failed (one part skipped: no voice takes on this PC); `test_runs` 81 passed, 0 failed.
  NOT done: a green run of these two in the ordinary way, alone on a quiet PC. To do before the commit.
- 25 Dec, in the ordinary way: `test_desk` 85, `test_skills` 66, `test_tools` 15, `test_grow` 69, `test_supplier` 34, none failed.
- Open: Codex installed and signed in by the owner, then one real question.
