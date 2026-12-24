# Can a skill that Claude wrote be used by another maker's model?

**The answer: yes. You were right.** A skill is a text, with files and small programs beside it. Any model that reads text can follow it. Three things to know:

1. **The text carries over whole. The quality does not carry over by itself.** The same skill gives a different result on each model, and a skill polished on one model helps another one less than a version corrected for it. So: one skill, tried on each model, with a few lines changed for each.
2. **A cheap model can follow skills very well.** In an outside test of December 2026 on exactly this (do a task with a skill file beside you), the cheap Chinese DeepSeek V4.1 Flash came **first of 39 with 69.8 %; Sonnet 5.6 had 55.6 %, Opus 5.6 had 61.2 %**. It cost 9 cents a task against 2.71 dollars. They were computer tasks, not videos. Another cheap one, GLM 5.3 Flash, had only 40 %. So "cheap" says nothing; each model has to be tried.
3. **In our app one part is tied to Claude: the piece that starts the agent.** The rest is not. What an agent is told and the form of its answer are plain text.

**What it takes:** a second "worker" in the app that sends the same text and pictures to another maker and brings the answer back, a way to choose it for an agent, its price in the price table, and a trial of each skill. No skill has to be written anew.

## How sure

| Claim | How sure |
|---|---|
| The text and the files work with other models | Several makers say so on their own pages |
| Skills help nearly every model, by different amounts | Two independent tests agree |
| DeepSeek first with skills | One tester (Vals AI, updated 21 December 2026), three tries each. The same tester has it 46th of 75 in long command-line work |
| What ties our app to Claude | Read in the code, 24 December |
| Our own skills on another maker's model | **Never tried** |

## 1. What a skill is, and what carries over

| Part of a skill | Carries over? | Why |
|---|---|---|
| The instructions (`SKILL.md`, plain English) | **Yes** | It is text |
| The card of the kit, examples, tables | **Yes** | Text |
| The kit itself (JavaScript, Python) | **Yes** | It runs on the PC, whoever wrote the file it reads |
| The check that refuses a wrong file | **Yes, and it is the most valuable part** | It holds a weak model to the form. Our own proof: after two more tests were put into the check, Haiku went from a poor explainer to a usable one |
| "Run this command, look at the picture, repair, run again" | Only with a program around the model that can run commands | Codex, Gemini's `agy`, Qwen Code, Kimi Code, OpenCode can. **Inside our app no agent does this today**, so nothing is lost there |
| Pictures the agent looks at | Only with a model that sees | DeepSeek V4 Pro does not see: it gets the words "[Unsupported Image]" instead, **without an error** |
| Claude Code's own extras in a skill's head (which model, which tools, hooks) | No | Others ignore them. Our skills have only a name and a description |
| How much of a long text it obeys | **Different for each model** | See 2 |
| Tool calls | The idea yes, the letter form no | Each maker writes a call its own way. A small translation, for the assistant only |

**The shared standards exist.** The `SKILL.md` form is an open standard ([agentskills.io](https://agentskills.io/)); 46 programs are listed as reading it, among them those of OpenAI, Google, Moonshot, Alibaba. They look in the folder `.agents/skills`; most do not look in `.claude/skills`. The plug for tools (MCP), which our tools already use, is taken by Anthropic, OpenAI and Google. Details and links: `skills across makers (evidence).md`.

**But inside our app that standard is not even needed.** The app does not let the `claude` program find skills: it puts the agent's text into the question itself.

## 2. How much is lost (others' measurements)

| Question | Finding | Source |
|---|---|---|
| Do skills help other models? | Yes, all 18 tested: 4 to 26 points more tasks done. The weaker ones often gained most, the very smallest almost nothing (4) | [SkillsBench, June 2026](https://arxiv.org/html/2602.12670v4), possibly stale |
| How do today's models do with skills? | DeepSeek V4.1 Flash 69.8, Opus 5.6 61.2, MiniMax M4 58.0, Gemini 3.8 Flash 58.0, Sonnet 5.6 55.6, Qwen 3.7 Plus 54.3, GLM 5.3 47.5, GLM 5.3 Flash 40.2 | [Vals AI](https://www.vals.ai/benchmarks/skillsbench), 21 December 2026. No Haiku 5.5, no GPT-6, no Gemini 4 |
| Skill made with one model, given to another | Unchanged it helped, corrected for the new model it helped more: DeepSeek 25 without, 47 with, 67 corrected. Kimi 28, 33, 58. Qwen 11, 19, 46 | [SkillRevise, September 2026](https://arxiv.org/html/2606.01139) |
| Many rules that must ALL hold | Every model fails often: best 48 % of answers with all rules kept | [ComplexIF, November 2026](https://arxiv.org/html/2611.29775), older models |
| Short or long skill? | Short, pointed ones gain about 20 points; very long ones under 1 | SkillsBench |

**What we saw ourselves, inside one maker** (Sonnet's or Opus's skills given to fresh Haiku 5.5, 23 and 24 December): words on screen 2 of 2 films usable; data story 2 of 2, with faults; screen tutorial 2 of 2, Sonnet's clearly better; map story 1 good enough, 1 failed, 1 usable after the check refused broken films; explainer 1 poor, 1 usable and plain. **What repaired it was never a longer text. It was a stricter check.** That is the best hint for other makers too.

## 3. What ties our app to Claude today

| Place | What is Claude's | Has to change? |
|---|---|---|
| `engine/crew.py`, the class `Worker` | It starts the program `claude` for every agent, with its own switches; reads its stream of messages, its cost, its tokens | **Yes: this is the one real knot.** Everything else speaks to it through four things: ask (text, pictures), what it cost, what it used, close |
| `engine/flow_app.py`, `worker()` | Makes that Worker | One line: which kind of worker |
| `engine/flow_skill.py`, the list of models | opus, sonnet, haiku | Add names |
| `engine/diary.py`, prices | Claude's prices | Add rows, and the difference between new, stored and thinking text |
| `engine/safe.py`, "the limit is reached" | Knows the sentences of a Claude plan | Other makers' "too many at once", "no money left" |
| `engine/flow_work.py`: what an agent is told, how its answer is read | **Nothing.** Our own text, our own marks, our own check with one more try | No |
| `engine/flow_work.py`, effort | low, medium, high are Claude's words | A small translation for each maker |
| `engine/tools.py`, the tools | The open plug (MCP) | No for the tools; the new worker would need the loop "model asks for a tool, app does it, tells the result". Only the agents of the older Among Us workflow and the assistant need it |
| `engine/chat.py`, `engine/lead.py`: the chats, the assistant | Built closely around `claude` (resuming a talk, asking permission, shortening) | The dearest part to move. **Leave it on Claude** |

So for the agents of the new workflows the smallest useful step is: a worker that sends one question with text and pictures over the internet and keeps the talk in memory. Most cheap makers understand the same common letter form (OpenAI's), so **one** such worker reaches nearly all of them, also through a reseller such as OpenRouter.

**The shortcut, and why not to build on it.** DeepSeek, GLM, Kimi, Qwen, MiniMax and BytePlus offer an address that pretends to be Anthropic's, so the `claude` program could be pointed there without changing our code. Good for a trial. But Anthropic says it [does not support this](https://code.claude.com/docs/en/llm-gateway), and things vanish without a message (pictures with one DeepSeek model, the enforced answer form).

## 4. The finding that weighs more than the price: selling the app with `claude` inside

[Anthropic's page](https://code.claude.com/docs/en/legal-and-compliance), read 24 December 2026, opened twice, by two readers:
- A product may contain Claude Code only if **each end user signs in with their own key or their own Claude plan**. The seller "may not pay for, resell, or intermediate Claude usage" for them.
- So the plan "strangers pay us credits, we pay Claude" is **not allowed with the `claude` program inside**. It is allowed with Anthropic's plain API and one's own code.
- The page of the [Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) (the same program as a library) reads differently: it may "power products" for one's customers. The two pages do not say which one wins. **Ask Anthropic in writing.**

**What follows:** if you sell credits, the Worker has to be rebuilt anyway, for Claude itself. Building it then so that it can speak to several makers is little more.

## 5. The choices, each with its sacrifice (yours to make)

| Choice | You gain | You give up |
|---|---|---|
| Stay on Claude only, use Haiku where it is enough | Nothing to build: Haiku can be chosen for an agent since today (working copy). As cheap per token as the cheapest Chinese models. One set of terms | Haiku is the weakest at the dear work, the drawing |
| Claude, plus one cheap maker for the drawing work | The largest saving in the largest cost | A second worker, a second bill and set of data terms; every skill tried twice |
| Any model for any agent, chosen by the user | A selling point for power users | Each skill has to be checked on each model for ever; prices and models change monthly; who answers when a film is bad? |
| Customers bring their own Claude plan or key | You pay nothing for models; allowed today with the `claude` program | Only people who already have Claude; hard on the phone |

## Where sources disagree
- **Is DeepSeek Flash good with long instructions?** Vals AI: best with skills. Others: 46th of 75 in long terminal work, below the top 30 in votes on instruction following. They measure different things.
- **Do skills help small models?** SkillsBench: yes, except the smallest. A paper of October 2026 (read in a news summary only): a skill made one small model worse, mostly because it broke rules written in the skill.

## What could not be reached, what is missing
- A write-up of a team that moved a set of skills from Claude to another maker: not found.
- Haiku 5.5, GPT-6 and Gemini 4 with skills: not measured by anybody found.
- Anything on video work, anywhere. Only our own trial can tell: `HOW TO TEST IT LATER.md`.
