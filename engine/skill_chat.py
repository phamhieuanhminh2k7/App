# The chats beside a skill's grid: the same chat as beside a video (engine/chat.py), with other instructions and tools.
#   - the workflow's chat: Claude with the skill's context; it can start the run, say where it stands, and the run's stops for the owner
#     are asked here (his answer goes on with the run);
#   - the chat with ONE agent: that agent's model, its own skill text as its instructions, and a short frame: the owner builds its skill
#     with it one-to-one. Its tools: read and change its OWN skill text (on the branch the page is on), run its own step alone, look.
import os, json, time
from chat import Chat, same
import skills, diary
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)

WORKFLOW = """You are the chat beside the workflow "{skill}" (branch {branch}) in the owner's video app. The owner is not a programmer: answer in a few short plain sentences.
The workflow is one agent per step, in this order: {order}. Each agent has its own skill text, which the owner builds with that agent one-to-one (he clicks its box).
Your tool `workflow`: status (where the run stands, per box: state, model, credits, seconds), run (recording: the raw recording, folder: the video's work folder; ask the owner for both if he has not said them; nothing else is needed), answer (the run waits for the owner at his stops: "is this script approved?", "record this side footage", "make the voice?"; when he answers in his own words, pass them on: "Approved", "Done", "Go without", "Make the voice", "Stop", or his notes for the script writer), stop.
Never change a skill text or a model yourself: the owner does that with each agent, or on the grid. A run costs money: start it only when he asks for it."""
AGENT = """

---
THE FRAME (from the app, not part of your skill): you are the agent "{title}" of the workflow "{skill}" (branch {branch}), model {model}. The text above is your own skill: your instructions when the workflow runs you.
The owner is working with you one-to-one to build your skill. You may run only your own step, on the video folder that is open or that he names (tool `run_my_step`: it uses what the earlier steps left in that folder), and `look` at the video. When he corrects you, change your own skill text with the tool `my_skill` so it holds next time (read it first; change only what he asked; keep the answer forms the app reads), and say in one line what you changed. You can change nothing else: not other agents, not the video by hand, not files.
Answer in a few short plain sentences: he is not a programmer."""

class SkillChat(Chat):
    def __init__(self, app, skill, branch, agent, tell):
        self.app, self.skill, self.branch, self.agent_id = app, skill, branch or skills.MAIN, agent or None; self.stops = {}
        folder = os.path.join(os.path.dirname(os.environ.get("APP_NOTE") or os.path.join(APP, "cache", "app.json")), "skill chats", skills.slug(skill), skills.slug(self.branch), agent or "_workflow")
        super().__init__(folder, app.work if app.work and os.path.isdir(app.work) else APP, [d for d in (APP, "D:/Claude") if os.path.isdir(d)], tell, app.address, app.key, app.info, None, lambda: app.settings.d)
        if self.agent_id: a = self.me(); self.model, self.effort = a["model"], a.get("effort") or "high"
    def key(self): return (self.skill, self.branch, self.agent_id or "")
    def me(self): return skills.agent(skills.read(self.skill), self.branch, self.agent_id)
    def who(self): return "Skill " + json.dumps([self.skill, self.branch, self.agent_id or ""], ensure_ascii=False)
    # ---------- what makes it this chat ----------
    def about(self):
        d = skills.read(self.skill)
        if not self.agent_id: return WORKFLOW.format(skill=self.skill, branch=self.branch, order=", ".join(f"{a['title']} ({a['id']}, {a['model']})" for a in sorted(skills.agents(d, self.branch), key=lambda a: skills.order(d).index(a["id"]))))
        a = skills.agent(d, self.branch, self.agent_id)
        return (a.get("skill") or "(Your skill text is still empty: build it with the owner.)") + AGENT.format(title=a["title"], skill=self.skill, branch=self.branch, model=a["model"])
    def mcp_env(self): return {"EDITOR_WHO": self.who(), "EDITOR_TOOLS": "my_skill,run_my_step,look" if self.agent_id else "workflow,look"}
    def allowed(self): return "mcp__editor,Read,Glob,Grep"
    def more_flags(self): return ["--tools", "Read,Glob,Grep", "--setting-sources", "", "--disable-slash-commands"]
    def start(self):
        if self.agent_id:
            a = self.me(); self.model, self.effort = a["model"], a.get("effort") or "high"
        super().start()
    def context(self):
        r = self.app.crew if getattr(self.app.crew, "skill", None) == self.skill else None
        return f"[app: skill \"{self.skill}\", branch {self.branch}; " + (f"your one-to-one chat (agent {self.agent_id})" if self.agent_id else "the workflow's chat") + (f"; a run is {r.view()['state']}" if r and r.running() else "") + "]"
    def choose(self, model=None, effort=None, mode=None):
        """in an agent's chat the model is the agent's own: it changes on the branch, as with the picker on the grid"""
        if self.agent_id and model in skills.MODELS:
            skills.agent_set(self.skill, self.branch, self.agent_id, model=model); self.model = model; self.app.tell({"type": "skill", "name": self.skill})
            if self.alive() and not self.at_work(): self.close()                # the next message starts on the new model, the same conversation
            self.keep(); self.told(); return
        return super().choose(None if self.agent_id else model, effort, mode)
    # ---------- the run's stops ----------
    def ask_stop(self, run, question, options):
        i = f"stop_{run.id}_{int(time.time())}"
        e = self.say("ask", "", ask=i, questions=[{"question": question, "header": "The run", "options": [{"label": o, "description": ""} for o in options], "multiSelect": False}])
        self.stops[i] = (run, e)
    def stop_done(self, run):
        for i, (r, e) in list(self.stops.items()):
            if r is run:
                self.stops.pop(i); e.setdefault("done", run.answer_text or "Answered"); self.again(e)
    def answer(self, i, yes, always=False, answers=None):
        if i in self.stops:
            run, e = self.stops[i]; text = next(iter((answers or {}).values()), None) if answers else None
            text = str(text or ("Approved" if yes else "Stop")); e["done"] = text; self.again(e); self.diary("answer", question="the run's stop", answer=text)
            try: run.answer(text)
            except ValueError: pass
            return
        return super().answer(i, yes, always, answers)
