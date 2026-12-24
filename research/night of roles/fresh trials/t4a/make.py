import sys,re
sys.path.insert(0,"tools"); sys.stdout.reconfigure(encoding="utf-8")
from role_run import call
T="research/night of roles/fresh trials/t4a/"
msg="""Write ONE Python file: a small drawing added to a video: a little bird sitting in the branches of a huge gold tree (leafy round crown), on an orange background.
THE FORM OF THE FILE (nothing else; no imports but math):
import math
SIZE = (width, height)   # the bird's box in its own units
def draw(d, x, base, s, colour): ...   # bird sitting: middle at x, its feet at y = base, s = picture pixels per unit (so SIZE[0]*s wide). Picture pixels, y grows downward. Draw a short twig under its feet.
d offers: d.tone(colour, a) (a<0 darker, a>0 lighter), d.poly([(x,y),...], colour, alpha), d.circle(x,y,r,colour,alpha), d.line(x1,y1,x2,y2,thick,colour,alpha), d.t (seconds, for a tiny head or tail movement)
Use only `colour` and tones of it for the body; never type another body colour. A plain recognisable songbird: round body, head, beak, eye, wing, tail; about 150 px wide on screen. Flat shapes with two tones. ANSWER with only the file."""
r=call(T+"calls","drawer","sonnet",msg,T+"calls/bird.txt",effort="low")
t=re.sub(r"^```\w*\s*|```\s*$","",r["text"].strip())
assert not re.search(r"\b(import (?!math)|open\(|exec\(|eval\(|__)",t)
open(T+"code/added/bird.py","w",encoding="utf-8",newline="\n").write(t+"\n")
print("$%.5f %.1fs"%(r["dollars"],r["seconds"]))
