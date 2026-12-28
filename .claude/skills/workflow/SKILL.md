---
name: workflow
description: How a project of the owner's video app works - ONE workflow of agents that makes one kind of video, where it lies in the workspace, its branches, a run with the owner's stops, notes, and its own code. Use when the owner asks about a project, its agents, a branch, a run, a model of an agent, where a file lies, or making a video of a kind he has a project for.
---

# A project = one workflow and its videos

It lies in the owner's workspace (Settings, General, Workspace), one folder for each project:

| In `Projects\<Project>\` | What |
|---|---|
| `workflow.flow` | the agents with their texts, the resources, the branches, the history. Signed by this PC: never write it by hand, a file changed outside the app does not run |
| `Code\` | tools and checks that belong to this workflow only (`from flow_tools import tool, check_hook`); they run only while the project is trusted |
| `Materials\` | stickers, memes, music, and the fixed things its agents hold |
| `Footage\Raw\`, `Footage\Analysis\` | its recordings, and what was found in each |
| `Reference videos\` | the finished videos its workflow was made from |
| `Shelf\` | what its videos built for the next ones |
| `Videos\<video>\` | `Given` (from him), `Made` (what the agents made, version by version), `Finished` (the film) |

Nothing is shared between projects. `What is here.md` in the project has one line for each thing: read that list first and open only what you need.

- **Resources** are what agents read and give. *Variable*: he gives it for each video. *Made*: an agent gives it. An agent reads resources, never another agent.
- **An agent** has a name, a model (or it is a tool: code), its text, what it reads, its works in order, what it gives.
- One project makes many videos, several at the same time. A test is another video in the same project, never a new project.
- A footage is given once. An agent whose step says `"once": true`, and a code tool that only looks at a footage, work once for each footage; the result lies in its `Analysis\` and every later video takes it from there.

# Branches
main is the top of the file. A branch holds only what differs. "Up to main" brings its changes into main.

# A run
- It stops where a resource has a gate, and asks for his yes. A note goes to the agent that made the thing: it changes only what the note touches, and the agents after it adjust.
- Each agent shows its state, its credits and its seconds.
