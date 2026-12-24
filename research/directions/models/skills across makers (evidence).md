# Can a skill written for Claude be used by another maker's model? What is lost?

**The answer.** Yes, the folder moves: a `SKILL.md` with its files and code is an open format, and programs from OpenAI, Google, Moonshot (Kimi), Alibaba (Qwen) and many others say they read it. Moving the folder is easy. Keeping the quality is not automatic.

What can be lost:

1. **Claude-only extras.** Header fields and tricks of Claude Code (run in a side agent, choose the model, run a command inside the text, hooks) are not part of the standard.
2. **Some quality, by an amount nobody has measured for today's models.** On mid-2026 models, good skills helped every model tested, but by very different amounts, and the scores with the same skills still ranged from 20% to 67%. A skill made with a strong model helped weak models much less than a version rewritten for them.
3. **Strict answer forms and tool details.** Each maker enforces different parts of a form, or none.
4. **Things that vanish silently** when the `claude` program is pointed at another maker: for one DeepSeek model, pictures are replaced by a placeholder text. Anthropic does not support this way at all.

## How sure

| Claim | How sure |
|---|---|
| The folder and text format move | High (makers' own pages) |
| Claude-only extras are lost | High |
| Protocol and form differences | High where a page was opened; less for Gemini |
| How much quality a given current model loses | **Low.** No measurement found for Claude 5.6, GPT-6.x, Gemini 4, Kimi K3.x or GLM 5.4 on skills |
| Running `claude` on other models works in practice | Medium. Nothing was run here |

## 1. The skill format itself

| Fact | Source (read 24 Dec 2026) |
|---|---|
| Made by Anthropic, then released as an open standard | [agentskills.io](https://agentskills.io/) |
| Donated to the Agentic AI Foundation (Linux Foundation), announced 22 Oct 2026. Seen in search results only; no primary announcement opened. The home page still does not say this | [AI Compass](https://ashutoshai.com/ai-compass/2026/10/22/anthropic-agent-skills-aaif/), [powerdrill](https://powerdrill.ai/blog/agent-skills-agentic-ai-foundation) |
| Required: `name`, `description`. Optional: `license`, `compatibility`, `metadata`, `allowed-tools` (experimental). Advised: under 500 lines, under 5,000 tokens. Which script languages run "depends on the agent" | [specification](https://agentskills.io/specification.md) |
| 46 programs are listed as reading it | [list data on GitHub](https://raw.githubusercontent.com/agentskills/agentskills/main/docs/snippets/clients.jsx) |

The app's skills of 1,000 to 2,500 words fit well inside the advised size.

| Program (maker) | Maker's own page | Where it looks / note |
|---|---|---|
| Claude Code, Claude API (Anthropic) | [page](https://code.claude.com/docs/en/skills) | `.claude/skills`; adds its own fields |
| Codex, ChatGPT (OpenAI) | [page, opened](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills`. Since Codex CLI 0.176.0 the model first sees only names and places, not descriptions, unless switched on |
| Gemini CLI (Google) | [page, opened](https://geminicli.com/docs/cli/skills/) | `.gemini/skills`, `.agents/skills`; asks the user before loading |
| Antigravity CLI (Google, successor of Gemini CLI) | [Google blog, search only](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/) | keeps Agent Skills |
| Qwen Code (Alibaba) | [page, opened](https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/) | `.qwen/skills`, `.agents/skills`; ignores `allowed-tools` written for others (it uses `allowedTools`) |
| Kimi Code (Moonshot) | [page, search only](https://moonshotai.github.io/kimi-code/en/customization/skills) | `.kimi-code/skills`, `.agents/skills` |
| OpenCode (open source) | [page, opened](https://opencode.ai/docs/skills/) | also reads `.claude/skills`; does not check names or lengths |
| GitHub Copilot, VS Code (Microsoft) | [Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills), [VS Code](https://code.visualstudio.com/docs/copilot/customization/agent-skills) | listed, not opened |
| Cursor, goose, pi, Mistral Vibe | [Cursor](https://cursor.com/docs/context/skills), [goose](https://block.github.io/goose/docs/guides/context-engineering/using-skills/), [pi](https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/skills.md), [Vibe](https://github.com/mistralai/mistral-vibe) | listed, not opened |

**Claude Code's own extras** ([page](https://code.claude.com/docs/en/skills.md)): `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `disallowed-tools`, `model`, `effort`, `context`, `agent`, `background`, `hooks`, `paths`, `shell`; commands run inside the text before the model reads it; `$ARGUMENTS` and `${CLAUDE_SKILL_DIR}`. Other programs may ignore them; Anthropic's own non-Claude-Code uploads refuse unknown fields.

## 2. Tools and strict answers

**MCP** (the common plug for tools) is governed by the same foundation; current version 2026-07-28 (search only: [timeline](https://hidekazu-konishi.com/entry/mcp_specification_version_timeline.html)). Used by Anthropic, [OpenAI](https://developers.openai.com/api/docs/guides/tools-connectors-mcp) and the [Gemini API](https://ai.google.dev/gemini-api/docs/function-calling) (Gemini: only one of the two transport kinds; seen in search only). So tool servers move. The message format around them does not.

| Difference | Detail | Source |
|---|---|---|
| Claude, forms | No number limits (min/max); list length only "at least 0 or 1"; text length accepted but not enforced | [schema rules](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules) |
| DeepSeek, strict tools | Beta, separate address; every field required; number limits work; text and list length limits do not | [tool calls](https://api-docs.deepseek.com/guides/tool_calls) |
| DeepSeek via Claude-style address | Only "effort" of the output settings is supported, so **no enforced answer form**; forcing a tool fails with thinking on | [compatibility](https://api-docs.deepseek.com/guides/anthropic_api) |
| Claude via OpenAI-style address | "strict" ignored, no prompt caching; Anthropic calls this layer for testing, not for production | [page](https://platform.claude.com/docs/en/cli-sdks-libraries/libraries/openai-sdk) |
| Gemini 3 and 4 | Hidden "thought signatures" must be sent back with tool calls or the request errors (search only) | [page](https://ai.google.dev/gemini-api/docs/generate-content/thought-signatures) |
| Gemini via OpenAI-style address | Still beta; unknown settings silently ignored; thinking cannot be switched off on Gemini 3/4 | [page](https://aistudio.google.com/docs/openai) |

## 3. Measurements of skills across models

**SkillsBench** ([paper, v4, 14 Jun 2026](https://arxiv.org/html/2602.12670v4), possibly stale). 87 computer tasks checked by program, same skills, many models. Pass rate:

| Model (program) | No skill | With skill | Gain (points) |
|---|---|---|---|
| GPT-5.5 (OpenHands) | 51.5 | 67.3 | +15.8 |
| GPT-5.5 (Codex) | 46.8 | 66.5 | +19.7 |
| Claude Opus 4.7 (Claude Code) | 43.0 | 61.2 | +18.2 |
| Gemini 3.1 Pro (Gemini CLI) | 36.0 | 60.8 | +24.8 |
| GLM 5.1 | 32.7 | 58.4 | +25.7 |
| Claude Opus 4.8 | 45.7 | 54.1 | +8.4 |
| Kimi K2.6 | 33.4 | 54.0 | +20.6 |
| MiniMax M3 | 29.7 | 53.0 | +23.3 |
| Claude Opus 4.7 (OpenHands) | 42.1 | 53.1 | +11.1 |
| Gemini 3.1 Pro (OpenHands) | 33.8 | 52.8 | +19.0 |
| DeepSeek V4 Pro | 26.9 | 50.1 | +23.2 |
| Gemini 3.5 Flash | 41.1 | 48.2 | +7.1 |
| Claude Sonnet 4.6 | 33.5 | 47.2 | +13.6 |
| DeepSeek V4 Flash | 27.5 | 44.7 | +17.2 |
| Grok 4.3 | 22.8 | 41.7 | +18.8 |
| GPT-5.4 Mini | 29.9 | 41.4 | +11.5 |
| MiniMax M2.7 | 18.1 | 34.9 | +16.8 |
| Gemini 3.1 Flash Lite | 16.0 | 20.1 | +4.1 |

(Rows without a program name ran in OpenHands.)

- The program around the model matters too: Gemini 3.1 Pro got 60.8 in its maker's program and 52.8 in another.
- Short, focused skills gained about 19 to 22 points; very long documentation gained 0.7.
- Skills the model wrote for itself made results worse (8 to 12 points down).
- These are coding and file tasks. None is a video task.

**Skill made with one model, given to others** ([SkillRevise, v4, 3 Sep 2026](https://arxiv.org/html/2606.01139), Table 8; 57 tasks picked because GPT-5.5 succeeded on them):

| Runs the skill | No skill | GPT-5.5's skill as it is | Skill revised for this model |
|---|---|---|---|
| Claude Opus 4.7 | 28% | 58% | 72% |
| DeepSeek V4 Pro | 25% | 47% | 67% |
| Kimi 2.6 | 28% | 33% | 58% |
| Qwen 3.6 Plus | 11% | 19% | 46% |

This is the clearest "what is lost": a borrowed skill helps, a fitted one helps much more.

**Small models.** Gains are not sure.
- A [29 Oct 2026 paper (arXiv 2610.33024)](https://news.hamidun.com/en/news/14870/skills-for-ai-agents-aren-t-universal-weak-models-need-their), read only through a news summary: with a skill GPT-5.6-luna gained 31.1 points while a small Gemma lost 8.8; in 86% of the weak model's failures it broke a rule written in the skill; rewriting for weak models won back 5 to 14 points.
- [Skill Transfer (2611.18624)](https://arxiv.org/pdf/2611.18624), search only: a skill adapted to the model itself scored 5 to 8 points over one adapted to another.
- [Utility study (2610.08875, Oct 2026)](https://arxiv.org/abs/2610.08875): skills helped some setups and hurt others on 37% of tasks.
- Format: one compiled skill format clearly helped Kimi K2.5 and did nothing for GLM 5.1 or DeepSeek V4 Flash ([SkCC, Jun 2026](https://arxiv.org/html/2605.03353), possibly stale).

**Added by the editor of this folder: there IS a December measurement.** [Vals AI runs SkillsBench itself](https://www.vals.ai/benchmarks/skillsbench), updated 21 December 2026, three tries each, all in the same program (OpenHands). Not video work. With skills, share of tasks passed / dollars a task:

| Model | Passed | $ a task |
|---|---|---|
| DeepSeek V4.1 Flash | 69.8% (1st of 39) | 0.09 |
| Claude Opus 5.6 | 61.2% | 3.21 |
| MiniMax M4 | 58.0% | 0.40 |
| Gemini 3.8 Flash | 58.0% | 2.34 |
| Claude Sonnet 5.6 | 55.6% (16th) | 2.71 |
| Qwen 3.7 Plus | 54.3% | 0.14 |
| GLM 5.3 | 47.5% | 0.71 |
| GLM 5.3 Flash | 40.2% | 0.08 |

Not in the table: Haiku 5.5, GPT-6 models, Gemini 4, Kimi K3, Qwen4. So the sentences on this page that say "no measurement for today's models" hold for those, not for Sonnet 5.6, Opus 5.6, DeepSeek Flash and MiniMax M4.

## 4. Keeping to many instructions at once

| Study | What it found | Limit of the study |
|---|---|---|
| [IFScale](https://arxiv.org/pdf/2507.11538) (2025, stale) | best models 68% at 500 instructions; they mostly leave things out | "instruction" = include a word |
| [Arize re-run](https://arize.com/blog/llm-instruction-following-benchmark-2026.md) (May, updated 25 Sep 2026) | GPT-5.5 about 99% up to 5,000; Gemini 3.1 Pro strong to 5,000; Claude Opus 4.7 about half at 5,000; DeepSeek V4 Pro drops from about 750 | same: words to include. A company blog, not reviewed |
| [ComplexIF](https://arxiv.org/html/2611.29775) (22 Nov 2026) | ALL checked rules met: Gemini 3.1 Pro 48%, 3.5 Flash 36%, Claude Opus 4.6 32%, Qwen3.6 27B 29%, Sonnet 4.6 26%, GPT-OSS 120B 18%. Judged by AI graders instead, Claude Opus 4.6 leads (77%) | older Claude; no Kimi, GLM, DeepSeek |
| [Constraint saturation](https://arxiv.org/html/2608.12426v1) (Aug 2026, search only) | under half of answers pass at 7 rules even for the best of 15 models | model names not checked |

For a skill: every extra hard rule that must ALL hold lowers the pass rate, on every model. A program that checks the answer and asks again is needed with any maker.

## 5. What people and makers say to change

| Who | What to change or what broke |
|---|---|
| Anthropic ([skill guide](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)) | Test with every model you will use; "What works perfectly for Opus might need more detail for Haiku" |
| OpenAI, for GPT-5.5 ([guide](https://developers.openai.com/api/docs/guides/latest-model/gpt-5.5.md), search only) | New family: start from a fresh prompt; state the goal, cut step-by-step process; put the answer form in the form setting, not in the text |
| OpenAI, for GPT-6.3 Astra ([guide](https://developers.openai.com/api/docs/guides/latest-model)) | Keep your prompt; remove broad style rules one at a time and test. Says nothing about moving from other makers |
| Anthropic, moving to Claude from OpenAI ([page](https://platform.claude.com/docs/en/cli-sdks-libraries/libraries/openai-sdk)) | A prompt tuned for one maker should be reworked |
| OpenCode users ([issue](https://github.com/anomalyco/opencode/issues/22244), search only) | Gemini never used the side-agent tool until the instructions said when to |
| Gateway users ([OmniRoute](https://github.com/diegosouzapw/OmniRoute/discussions/3351), search only) | Gemini through a translator: tool calls failed, signatures lost |
| LiteLLM users ([issues](https://github.com/BerriAI/litellm/issues/33224), search only) | Claude Code through the proxy: broken thinking blocks, lost first words, thinking silently removed |

No solid, detailed write-up of a team moving one skill set from Claude to another maker was found. Google's own migration guide was not found.

## 6. The `claude` program or Agent SDK on another maker's model

**Does it work?** Technically yes: set `ANTHROPIC_BASE_URL` to an endpoint that speaks Claude's format. DeepSeek ([page](https://api-docs.deepseek.com/guides/anthropic_api)) and Z.ai/GLM ([page](https://docs.z.ai/devpack/tool/claude)) offer one; Moonshot says its Kimi endpoint is for Claude Code ([page](https://platform.kimi.ai/docs/guide/agent-support)). Others go through a proxy such as LiteLLM.

**Anthropic's words** ([page](https://code.claude.com/docs/en/llm-gateway.md)): it "doesn't support routing Claude Code to non-Claude models through any gateway."

| Feature | What happens |
|---|---|
| Pictures | DeepSeek V4 Pro replaces them with placeholder text. DeepSeek's Flash takes them. A `claude-opus...` model name is mapped to V4 Pro, so an "Opus" agent would look at stills blind ([page](https://api-docs.deepseek.com/guides/anthropic_api)) |
| Caching | DeepSeek ignores the cache marks on tools and tool results. Its own automatic caching was not checked here |
| Thinking | DeepSeek ignores the thinking budget; "adaptive" becomes plain "on"; temperature fixed while thinking |
| Tool search (loading tools when needed) | Needs the endpoint to pass it; DeepSeek Flash yes, V4 Pro no. Claude Code retries without it ([guide](https://code.claude.com/docs/en/llm-gateway-protocol.md)) |
| New Claude Code releases | A gateway that does not pass new fields breaks features (same guide) |
| Web search and other server tools | Depends on the endpoint |

**Terms, important for a sold product** ([legal page](https://code.claude.com/docs/en/legal-and-compliance.md), paraphrased): no claude.ai login or subscription limits may be offered to your users. To run Claude Code in your product: do not change the program, and do not pay for, resell or pass through Claude usage for your users; each user signs in with their own key or plan. This concerns **Claude** usage. The page does not speak about other makers' models. Ask Anthropic or a lawyer before selling.

## 7. Model-neutral programs that could stand in its place

| Program | Licence | Run by another program, without a person | Other makers' models |
|---|---|---|---|
| [OpenCode](https://github.com/anomalyco/opencode) | MIT | `opencode run` ([page](https://opencode.ai/docs/cli/)) | yes |
| [Codex CLI](https://github.com/openai/codex) (OpenAI) | Apache-2.0 | `codex exec` (third-party pages) | custom providers, "responses" format only (third-party, search only) |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli) (Google) | Apache-2.0 | `gemini -p`, JSON output | no. Now mainly for company licences; others moved to Antigravity |
| [Qwen Code](https://github.com/QwenLM/qwen-code) (Alibaba) | Apache-2.0 | `qwen -p`, software kits | yes: OpenAI, Anthropic, Gemini, local |
| [Kimi Code](https://github.com/MoonshotAI/kimi-code) (Moonshot) | MIT | plain headless mode not found; editor protocol `kimi acp` | "compatible providers" |
| [goose](https://github.com/aaif-goose/goose) (Agentic AI Foundation) | Apache-2.0 | `goose run` / `goose acp` | says 85+ providers |
| [pi](https://github.com/badlogic/pi-mono) | MIT | print/JSON mode, RPC, TypeScript kit | yes |
| [Vercel AI SDK](https://github.com/vercel/ai) | open source; licence name not read | a code library, you build the loop | yes |
| [LiteLLM](https://github.com/BerriAI/litellm) | name not read; enterprise parts are commercial | a proxy, not an agent; serves the Claude-style `/v1/messages` | many |

A licence for the program says nothing about the model's terms.

## Where sources disagree

- **Claude Code or SDK inside a product.** The [Agent SDK page](https://code.claude.com/docs/en/agent-sdk/overview.md) says the SDK may power products for your own customers under the Commercial Terms. The [legal page](https://code.claude.com/docs/en/legal-and-compliance.md) says those who run Claude Code in their products may not pay for or pass through Claude usage for end users. The SDK runs the Claude Code program. Both shown; not settled here.
- **Many instructions.** Arize: thousands are now possible. ComplexIF and the saturation study: all-rules-met rates are low even with a few rules. They measure different things (words to include against real rules).
- **Weak models and skills.** SkillsBench: skills partly make up for a weaker model. The October paper: a skill can make a small model worse.
- **Who is better with skills, Claude.** Opus 4.7 in Claude Code scored 61.2, Opus 4.8 in OpenHands 54.1. Newer is not always better, and the program matters.

## What could not be reached, and what is still missing

- No skill measurement on the current models, and none on video-making work (scripts, shot timing, drawing code, judging stills). Only the app's own test can answer: run one skill on each candidate model and count the answers the program accepts.
- Primary announcement of the skills donation; Google's Gemini CLI transition text in full; Google's structured-output limits; OpenAI's strict-form rules (not in the part read); Z.ai's limits for pictures and web search.
- Two PDFs could not be read as PDFs (their web versions were used where they existed). The utility study's full tables were not read.
- Reddit, X, Discord, YouTube: not reachable.
- Nothing was run or tested on this PC.
