# GPT models beside Claude in the app (25 December 2026)

**An agent of a workflow can now name a GPT model, and the engine then starts the Codex program instead of `claude`. Proven only with a stand-in
program: Codex is not installed on this PC, so no real GPT model has answered yet.**

## The road of one call
1. The skill's agent names a model. `opus`, `sonnet`, `haiku` go to Claude as before. A name that starts with `gpt-` goes to `engine/supplier.py`.
2. The app looks: is Codex there, is it signed in (`codex login status`)? If not, the agent stops with a plain sentence. The app never opens Codex's sign-in file.
3. The agent gets the same words as a Claude agent, its pictures as files, and only the app's own tools (edit, look). Shell, web and picture maker are switched off.
4. Its answer goes through the same reader, to the next agent, whichever supplier that one has.
5. Its tokens go into the same ledger. Credits are worked out from OpenAI's published prices; a ChatGPT plan is not billed by them, they only make GPT and Claude comparable.
   A model without a price costs 0 credits and its tokens stand with the step as `plan`.
6. Stop ends Codex and all it started. At the limit the agent stops with "the usage limit of your ChatGPT plan is reached; it is free again at 15:05"; what is made is kept, and Go on finishes the video (he presses it, as with Claude).

It covers an agent with one model, a crew (so also the watchers) and a reviewer. Sound stays refused for every model.
The models are a list anybody can change without code: `engine/gpt_models.json` (name, sees pictures or not, price).

## Checked, free (`python tools/test_supplier.py`, 34 checks)
A GPT agent handing work to a Claude agent, one ledger, pictures, a talk that goes on, the app's tools, a crew of three, a model without a price, Stop,
the limit and going on, and in plain words: no Codex, not signed in, signed in with a key, a blind model for work with pictures, a model not in the list.
The Claude side in these checks is played too. Other checks after the change: see `PROGRESS.md`.

## Assumed, not checked against a real Codex
Read in OpenAI's documentation and its public code on 25 December (sources below), through a page reader, never tried:
- The switches of `codex exec` and the form of its answers. That a ChatGPT sign-in accepts the app's own instructions in place of Codex's (`model_instructions_file`).
- That switching off shell, web and picture maker works by these names (`image_generation` was not found on the page), and that the app's tools are allowed without a question.
- That pictures given by `--image` arrive. Only GPT-6.1 Terra is described as good with pictures; for the other four `sees` is my assumption.
- That his plan gives him the five models in the list. The page says it depends on the plan.
- The words of the limit: put together from users' reports. Another wording would show as an ordinary error, not as the limit.
- That the tokens read again are counted inside the tokens read. If not, credits are too low.

## Weak spots
- **No page shows it yet** (pages were not to be changed). The builder's Model menu knows only Claude's three, so a GPT agent would look there like "Opus 5.6". The step's `plan` tokens are in what the engine sends, but no page draws them.
- The steps inside a block (`engine/flow_block.py`), the learner, the assistant and the chats stay on Claude.
- A stopped GPT call is counted by the letters it was given: Codex tells its tokens only at the end. A failed call without tokens counts nothing.
- While a GPT agent works, its single tool steps are not shown; one call may take 30 minutes at most.
- An agent asked again gets the whole talk so far again, but not what its tools had answered.

## What the owner has to do
1. Install: `npm install -g @openai/codex`, then close and open the app.
2. Sign in: type `codex login` and choose "Sign in with ChatGPT" (not an API key: the app refuses one, because each call would be billed).
3. Tell Claude it is done: then one real one-line question is asked and its answer, tokens and seconds are written here.

## The question of the terms, which he must read himself
OpenAI documents `codex exec` for scripts and lets it use a ChatGPT sign-in, but calls API keys "the right default" for automation. Its terms forbid making an
account available to anyone else. I found no sentence that says yes or no to a personal plan running inside an app of one's own. For his own use on his own PC I
found nothing against it; **for a product that other people use, his plan cannot be what runs it**. This is not legal advice: https://openai.com/policies/terms-of-use/

## Sources
[switches](https://learn.chatgpt.com/docs/developer-commands?surface=cli), [running without a window](https://learn.chatgpt.com/docs/non-interactive-mode.md),
[models](https://learn.chatgpt.com/docs/models.md), [prices and limits](https://learn.chatgpt.com/docs/pricing.md), [settings](https://learn.chatgpt.com/docs/config-file/config-reference),
[form of the answers](https://github.com/openai/codex/blob/main/codex-rs/exec/src/exec_events.rs), [sign-in status](https://github.com/openai/codex/blob/main/codex-rs/cli/src/login.rs)

## Lines changed in shared files
`flow_app.py` `worker` (who works an agent) and its import; `flow_skill.py` the two model checks and an import; `flow_work.py` import, `settle`, `talk`; `flow.py` the limit's sentence, `plan` in `view`;
`desk.py` six sentences in `WHY`; `programs.py` `run` (`given`, a variable taken away). New: `supplier.py`, `gpt_models.json`, `tools/test_supplier.py`.
