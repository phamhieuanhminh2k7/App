# A workflow in a test copy of the app: how (tried with the example beside this file)

A workflow = **resources** (what is read and given) + **agents** (who reads what and gives what). An agent never names another agent; the order comes from the resources. Kinds of agent: `one` (one model answers in text), `crew` (the same small job for many: only a crew SEES pictures), `tool` (your code, no model).

Your folder ("arm") holds:
- `flow.py`: `NAME`, `TITLE`, `GIVE` (the variable resources as text), `flow()` -> {"resources", "agents"}. Copy the form of `example/flow.py`; every key there is allowed, an unknown key is refused.
- `tools.py`: your code tools (`@tool("id", "about")`, called with `(job, maker)`) and checks (`CHECKS["id"] = f(job, out)` -> list of faults; sent back to the agent once). Copy the form of `example/tools.py`. Give the ids your own first letters.
- `answers.json` (only for the free rehearsal): what stand-in agents answer: `"<agent>.0"`: a text, or a list of answers one after the other. An agent's text answer has a marker line `=== <resource id> ===` before each resource. `"real"` lists the tools that really run. Like `example/answers.json`.

`python "research/directions/new kind/harness/app_copy.py" "<arm folder>" "<arm folder>/big" <do>`
| do | |
|---|---|
| `check` | does the app take the workflow; are all tools and checks there |
| `rehearse` | the whole run with stand-ins, free; do this to the very end before the real one |
| `real` | the run with real models (costs credits). `result/` then holds every resource, `result/video.mp4`, `result/run.json` (credits and seconds per step); `run log.txt` tells it step by step |
| `go_on` | after a break: your changed tools and the same video, what is paid stays. (A changed workflow or agent's text: a new `real` run is the sure way) |
| `state`, `say <resource id>`, `stop` | the run as data; the newest text of a resource; ends the copy |

Good to know
- An agent gets its `instructions`, its `fixed` texts (knowledge: a card of what your drawing tool can do, an example) and the text of what it reads. It cannot run code and cannot see. Whoever must see is a crew with the rule `one subagent per given picture`; pictures come from a resource of kind `list` whose content has `files`.
- A judge has `finds`: `send_back` with `back: [agent ids]` (its remarks go to them, they answer again, tools after them run again), or `tell_me`. It needs a resource of kind `list` to give.
- A crew can also make many things: rule `one subagent per line of <resource name>` or, when a text has headings `## Shot 1`, `one subagent per shot`; its answers are put together in order.
- The app sends an answer back ONCE when your check finds faults; after that a tool must cope: leave the faulty piece out and name it, or `raise Broke("plain words")`.
- A tool gives files by path; the voice and `times.json` can be read by your tools by their full path in the arm's `../given/`.
- Run a program with `programs.run([...], seconds, "what", job)`; it returns returncode, stdout, stderr. In a path given to Node or Chrome use forward slashes; big files belong into your arm folder, not into the app.
- Four models work at the same time. 1000 credits = 1 dollar.
- More of the engine, if you need it: the heads of `engine/flow_skill.py`, `engine/flow_work.py`, and `engine/flow_tools.py`.
