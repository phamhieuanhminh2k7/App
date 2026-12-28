# Money on screen is CREDITS, not dollars. One place turns a cost into credits: credits(dollars, by) -> int-like float.
# For now 1000 credits = $1 for every model and service; the table is per model or service so a rate can follow its cost later.
# The voice is priced by the characters it reads (the voice service bills sound tokens; this table is the estimate per 1000 characters).
import json, os, places
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
TABLE_FILE = os.path.join(places.STATE, "credits.json")              # optional: the owner's own rates, same shape as RATES
PER_DOLLAR = 1000
RATES = {                                                             # credits for one dollar of cost, per model or service
    "default": PER_DOLLAR, "haiku": PER_DOLLAR, "sonnet": PER_DOLLAR, "opus": PER_DOLLAR, "fable": PER_DOLLAR,
    "google_voice": PER_DOLLAR, "download": PER_DOLLAR}
VOICE_PRICE = {                                                       # dollars per 1000 characters read (an estimate: about 15 characters a second, 25 sound tokens a second, $10 per million sound tokens)
    "google": 0.017, "standin": 0.0}

def _table():
    try:
        with open(TABLE_FILE, encoding="utf-8") as f: own = json.load(f)
    except (OSError, ValueError): own = {}
    return {**RATES, **(own.get("rates") or {})}, {**VOICE_PRICE, **(own.get("voice") or {})}

def credits(dollars, by="default"):
    """dollars of cost -> credits, by the rate of that model or service"""
    r, _ = _table(); rate = r.get(str(by or "default").lower(), r["default"])
    return round(float(dollars or 0) * rate, 2)

def voice_dollars(chars, service="google"):
    _, v = _table(); return round(chars / 1000 * v.get(service, v["google"]), 6)

def voice_credits(chars, service="google"): return credits(voice_dollars(chars, service), "google_voice" if service == "google" else service)

def add_credits(d, by="default"):
    """a dict that carries dollar fields (worth, cost, price, low, high, real, spent, ...) gets the same in credits beside each: worth -> worth_credits.
    Works through lists and dicts; the dollar fields stay."""
    MONEY = ("worth", "cost", "price", "low", "high", "real", "spent", "dollars", "cap", "video_worth", "flagship", "saves", "total")
    if isinstance(d, list): return [add_credits(x, by) for x in d]
    if not isinstance(d, dict): return d
    out = {}
    for k, v in d.items():
        out[k] = add_credits(v, by) if isinstance(v, (dict, list)) else v
        if k in MONEY and isinstance(v, (int, float)) and not isinstance(v, bool) and not k.endswith("_credits"): out[k + "_credits"] = credits(v, by)
    return out

def show(credits_):
    """plain words: 1234.5 -> '1,235 credits'"""
    c = float(credits_ or 0); return f"{c:,.0f} credits" if c >= 10 else f"{c:.1f} credits"
