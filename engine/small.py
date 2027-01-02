# ONE SHORT QUESTION TO A MODEL, asked by an agent's own program (2 January 2027, the owner's word: dissect the work, give a small agent only the few lines it needs; Haiku is allowed here).
# An agent that works alone pays at every step to read its own long talk again: that was half of what a film cost. Its program (Code\<agent>\work.py, engine/own_skill.py) does what needs no thinking, and asks here only
# where something must be judged or written: one text in, one text out, no tools, nothing kept. What it cost is written beside the voices' money (hands.SPENT) with the model's name, and the agent's step pays it.
# A program calls it like the app's other tools: [python, hand_tools.py, ask.json, answer.json] with {"name": "ask_model", "args": {model, system, text, pictures, think, effort, why}}.
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crew
MODELS = ("haiku", "sonnet", "opus"); EFFORT = ("low", "medium", "high")
def ask(text, model="haiku", system="", pictures=(), think=True, effort=None, why="", who=("other", "")):
    """-> (its answer, dollars, seconds, tokens). think: false = it answers at once (cheapest); effort: how long it may think"""
    import time, base64
    from chat import program
    if model not in MODELS: raise ValueError(f"model is one of {', '.join(MODELS)}")
    if effort and effort not in EFFORT: raise ValueError(f"effort is one of {', '.join(EFFORT)}")
    t0, P = time.time(), []
    for f in pictures:
        with open(f, "rb") as h: P.append(h.read())
    w = crew.Worker("Block " + json.dumps([who[0], who[1], "its program", why], ensure_ascii=False), {"model": model, "effort": effort or ("low" if not think else "medium"), "prompt": system or "You do one piece of work in a film workshop, exactly as asked.", "tools": [], "turns": 1, "lean": True, "bare": True, "think": think, "still": not think}, ("", ""), program(), lambda o: None)
    try: a = w.ask(text, P)
    finally: w.close()
    return a, w.worth, time.time() - t0, dict(w.use)
