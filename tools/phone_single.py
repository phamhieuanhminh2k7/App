# Builds phone/h/single.html: design H as one file that needs nothing beside it (the made-up data, starting at sign in). Run it after every change in phone/h or phone/api.js.
#   python tools/phone_single.py
import os, re
H = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "phone", "h"); read = lambda *p: open(os.path.join(H, *p), encoding="utf-8").read().strip()
ABOUT = '<meta name="claude:search" content="A clickable phone-size mock of a companion app for steering video-making agents on a PC. Four buttons at the bottom: profile, the assistant agent, notifications where decisions are answered, and projects as big picture tiles that open to a grid of videos. A video shows its agents at work. Dark, made-up data only.">'
page = read("index.html")
page = re.sub(r'(<link rel="(manifest|apple-touch-icon)"|<meta name="apple-mobile|<script src="away\.js")[^\n]*\n', "", page)      # one file alone: no home screen, no relay, no notifications of a phone
page = page.replace('<link rel="stylesheet" href="app.css">', ABOUT + "\n<style>\n" + read("app.css") + "\n</style>")
page = re.sub(r'<script src="([^"]+)"></script>', lambda m: "<script>\n" + read(*m[1].split("/")) + "\n</script>", page)
assert "app.css" not in page.split("<style>")[0] and "<script src" not in page and not any(x in page for x in ("manifest", "serviceWorker", "/relay/", "icon.png"))
with open(os.path.join(H, "single.html"), "w", encoding="utf-8", newline="\n") as f: f.write(page + "\n")
print("phone/h/single.html", len(page), "letters")
