# May the app, sold to others, run on each buyer's own Claude plan?

**The answer.** Not in the simple way. Anthropic writes that a developer may **not** put a Claude.ai login into an own app, nor send
requests through a user's Free, Pro, Max or Ultra plan for him. One door is described: the product runs the **unmodified Claude Code
program**, each user signs in through Anthropic's own screen and pays Anthropic himself. Whoever takes that door may **not**
pay for or resell the Claude use. So there are two business shapes, and they do not mix easily:

| | The buyer brings his own Claude | We bring the model |
|---|---|---|
| How | unmodified Claude Code on his PC, his own sign-in or key; we agree to the commercial terms | our own developer key (API) |
| We earn from | the app itself | credits or a monthly price that includes the model |
| Fits | stages 4 and 5, option C, part of B | stages 0 to 3, option A, most of B |
| **The sacrifice** | everyone without a Claude plan; no credits sold | the cost and risk of heavy users is ours; stage 4 feels it pays twice |

**How sure.** The rules: read on Anthropic's own page, 24 December 2026. How they apply to THIS app: our reading, not legal advice.
The app starts the program `claude` for every agent today (`CLAUDE.md`, `engine/crew.py`), so it is near the first door, but
whether the way it drives that program fits was not settled. **Ask Anthropic before a price is set.**

## Evidence
- [Legal and compliance, Claude Code docs](https://code.claude.com/docs/en/legal-and-compliance) (page): the parts "Can customers offer Claude Code in their products?" and "Authentication and credential use".
- [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview) says the same for products built on the kit (search text).

## Where sources disagree
In February 2026 the rule was announced, then called a misunderstanding for personal use ([The New Stack](https://thenewstack.io/anthropic-agent-sdk-confusion/), search text). Own use is one thing, a product for others another.
OpenMontage Studio says it runs on the user's own Claude sign-in; how it squares that with the page was not found.

**Missing:** the same question for OpenAI's and Google's plans.
