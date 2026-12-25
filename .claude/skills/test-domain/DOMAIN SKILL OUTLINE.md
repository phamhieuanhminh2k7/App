# The fixed outline of a domain skill

For `.claude/skills/<domain>-domain/SKILL.md`. The reader is Opus on its first day in this field: it is clever, but it has seen none of the runs. It wants to know where to begin, what to watch, and what is not known.

**Rules of writing**
- At most 200 lines, plain words, short lines. Sections in this order, with these numbers. A section with nothing to say stays and says "not known".
- Every claim carries a mark: **M** measured (with the number, how many videos, which kind), **O** the owner's word, **G** a guess. What was read elsewhere: **R**.
- A sentence true for one kind says which kind. Only what held in two kinds that lie far apart may be said of the domain.
- Numbers as found, also the bad ones. No order of the agents word for word: say where the file lies.
- Sections 1 to 9 name no tool of Claude Code, no file path and no command: the Opus agent inside the app must be able to use them. All of that goes into section 10.
- Not a workflow: say how the work divides and why. The reader builds the workflow for its own case.

```
---
name: <domain>-domain
description: Starting knowledge for <domain> ... Use when a video, a workflow or a test in <domain> begins. Not for ...
---
# <Domain>: where to start
State: <date> | <n> kinds, <n> videos | reference seen as <pictures / table> | the owner has judged <what> | nobody has <watched / listened>

## 1. What the domain holds
   Table: kind | how to recognise it | what carries it | tested (videos) or only known (R, G)
   What all of them share; what parts them.
## 2. Start here
   The first five steps for a new wish, in order. How to tell which kind it is. What to do when it is none of them.
   What must be there before the first dear step, and what to ask the user (at most 4, each with a default).
## 3. How the work divides
   Table: agent | decides what | relies on | model that was enough | mark
   Which steps are code. Where the user's yes stands and why there. What may run side by side.
## 4. What agents must tell each other
   The change log: its form, who writes it, who reads it, what code checks. What got bent on the way.
## 5. The feeling (consistent)
   The numbers that make this kind feel the same from video to video, with their values. Which are rules, which only happened.
## 6. The expectation (approved)
   What the video stands or falls with. What the reviewer looks at, at which moments, against what.
## 7. The usual faults
   Table: fault | who sees it first (code, still, watcher, only the owner) | whose it is | what stops it for good
## 8. Notes of the user
   The usual ones | which agent owns them | what else moves when they are carried out
## 9. Cheap and dear
   Price and minutes for a video, and for the first workflow. Where the money goes. What can be cheap, what cannot, what was tried and did nothing.
## 10. In the app today
   What exists (projects, files, commands), what the app lacks for this field, traps of the tools.
## 11. Not known, and only the owner decides
   Two lists. The second at most 7 lines, each with the default used.
```

**The test of a finished domain skill** stands in `SKILL.md`, section 9.
