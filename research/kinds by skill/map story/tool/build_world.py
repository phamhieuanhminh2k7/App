# The world of the map tool, made ONLY from the two Natural Earth files in data/ beside this file (public domain, see data/SOURCE.md):
# the countries (1:50m) and the areas somebody claims (1:10m). This gives each country our code, name, a place inside and its capital. Writes world.json beside this file.
# usage (from the app's folder): python "research/kinds by skill/map story/tool/build_world.py"
import json, math, os, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.stdout.reconfigure(encoding="utf-8")
DATA = os.path.join(HERE, "data"); COUNTRIES, DISPUTED = "ne_50m_admin_0_countries.geojson", "ne_10m_admin_0_disputed_areas.geojson"
for n in (COUNTRIES, DISPUTED):
    if not os.path.isfile(os.path.join(DATA, n)): sys.exit(f"The map's shapes are missing: put Natural Earth's {n} into {DATA} (data/SOURCE.md says where it comes from).")
load = lambda n: json.load(open(os.path.join(DATA, n), encoding="utf-8"))["features"]
# code | name | a place well inside: lon, lat | the capital: name, lon, lat
T = """AF|Afghanistan|66,34|Kabul,69.17,34.53
AL|Albania|20,41|Tirana,19.82,41.33
DZ|Algeria|3,28|Algiers,3.06,36.75
AO|Angola|17,-12|Luanda,13.23,-8.84
AR|Argentina|-65,-35|Buenos Aires,-58.38,-34.60
AM|Armenia|44.8,40.3|Yerevan,44.51,40.18
AU|Australia|134,-25|Canberra,149.13,-35.28
AT|Austria|14.5,47.5|Vienna,16.37,48.21
AZ|Azerbaijan|47.5,40.4|Baku,49.87,40.41
BS|Bahamas|-78,24.5|Nassau,-77.34,25.06
BD|Bangladesh|90,24|Dhaka,90.41,23.81
BY|Belarus|28,53.5|Minsk,27.57,53.90
BE|Belgium|4.8,50.6|Brussels,4.35,50.85
BZ|Belize|-88.7,17.2|Belmopan,-88.77,17.25
BJ|Benin|2.3,10|Porto-Novo,2.62,6.50
BT|Bhutan|90.4,27.4|Thimphu,89.64,27.47
BO|Bolivia|-64,-17|Sucre,-65.26,-19.04
BA|Bosnia and Herzegovina|17.8,44.2|Sarajevo,18.41,43.86
BW|Botswana|24,-22|Gaborone,25.91,-24.65
BR|Brazil|-53,-10|Brasilia,-47.88,-15.79
BN|Brunei|114.6,4.5|Bandar Seri Begawan,114.94,4.90
BG|Bulgaria|25,42.7|Sofia,23.32,42.70
BF|Burkina Faso|-1.5,12.3|Ouagadougou,-1.52,12.37
BI|Burundi|29.9,-3.3|Gitega,29.92,-3.43
KH|Cambodia|105,12.7|Phnom Penh,104.92,11.56
CM|Cameroon|12.5,5.5|Yaounde,11.52,3.87
CA|Canada|-105,58|Ottawa,-75.70,45.42
CV|Cape Verde|-23.6,15.1|Praia,-23.51,14.92
CF|Central African Republic|20.5,6.5|Bangui,18.56,4.39
TD|Chad|18.5,15|N'Djamena,15.04,12.13
CL|Chile|-70.5,-27|Santiago,-70.67,-33.45
CN|China|104,35|Beijing,116.41,39.90
CO|Colombia|-73,4|Bogota,-74.07,4.71
CG|Congo|15.5,-0.5|Brazzaville,15.28,-4.27
CD|DR Congo|23.5,-3|Kinshasa,15.31,-4.33
CR|Costa Rica|-84,10|San Jose,-84.09,9.93
CI|Ivory Coast|-5.5,7.5|Yamoussoukro,-5.28,6.82
HR|Croatia|16.2,45.5|Zagreb,15.98,45.81
CU|Cuba|-78.8,21.8|Havana,-82.37,23.11
CY|Cyprus|32.8,34.9|Nicosia,33.36,35.17
CZ|Czechia|15.3,49.8|Prague,14.42,50.08
DK|Denmark|9.2,56|Copenhagen,12.57,55.68
DJ|Djibouti|42.6,11.7|Djibouti,43.15,11.59
DO|Dominican Republic|-70.4,19|Santo Domingo,-69.93,18.49
EC|Ecuador|-78.5,-1.3|Quito,-78.47,-0.18
EG|Egypt|29.5,26.5|Cairo,31.24,30.04
SV|El Salvador|-88.9,13.8|San Salvador,-89.19,13.69
GQ|Equatorial Guinea|10.5,1.6|Malabo,8.78,3.75
ER|Eritrea|38.3,15.6|Asmara,38.93,15.32
EE|Estonia|25.8,58.7|Tallinn,24.75,59.44
SZ|Eswatini|31.5,-26.5|Mbabane,31.13,-26.31
ET|Ethiopia|39.5,8.5|Addis Ababa,38.76,9.02
FK|Falkland Islands|-59,-51.8|Stanley,-57.85,-51.70
FJ|Fiji|178,-17.8|Suva,178.44,-18.14
FI|Finland|26.3,64|Helsinki,24.94,60.17
FR|France|2.5,47|Paris,2.35,48.86
GF|French Guiana|-53,4|Cayenne,-52.33,4.92
GA|Gabon|11.7,-0.7|Libreville,9.45,0.39
GM|Gambia|-15.6,13.45|Banjul,-16.58,13.45
GE|Georgia|43.6,42.1|Tbilisi,44.79,41.72
DE|Germany|10.3,51.1|Berlin,13.40,52.52
GH|Ghana|-1.2,7.8|Accra,-0.19,5.60
GR|Greece|22,39.5|Athens,23.73,37.98
GL|Greenland|-41,73|Nuuk,-51.72,64.18
GT|Guatemala|-90.4,15.3|Guatemala City,-90.51,14.63
GN|Guinea|-10.8,10.7|Conakry,-13.68,9.64
GW|Guinea-Bissau|-15,12.1|Bissau,-15.60,11.86
GY|Guyana|-58.9,5|Georgetown,-58.16,6.80
HT|Haiti|-72.3,19|Port-au-Prince,-72.34,18.59
HN|Honduras|-86.5,14.8|Tegucigalpa,-87.19,14.07
HU|Hungary|19.4,47.1|Budapest,19.04,47.50
IS|Iceland|-18.5,65|Reykjavik,-21.94,64.15
IN|India|79,22|New Delhi,77.21,28.61
ID|Indonesia|113.5,-1|Jakarta,106.85,-6.21
IR|Iran|54,32.5|Tehran,51.39,35.69
IQ|Iraq|43.5,33|Baghdad,44.37,33.31
IE|Ireland|-8,53.3|Dublin,-6.26,53.35
IL|Israel|34.85,31|Jerusalem,35.21,31.77
IT|Italy|12.5,43|Rome,12.50,41.90
JM|Jamaica|-77.3,18.15|Kingston,-76.79,18.02
JP|Japan|138.2,36.2|Tokyo,139.69,35.68
JO|Jordan|36.5,31|Amman,35.93,31.95
KZ|Kazakhstan|67,48|Astana,71.43,51.13
KE|Kenya|37.8,0.5|Nairobi,36.82,-1.29
KP|North Korea|126.8,40|Pyongyang,125.76,39.04
KR|South Korea|127.8,36.4|Seoul,126.98,37.57
XK|Kosovo|20.9,42.6|Pristina,21.17,42.66
KW|Kuwait|47.6,29.3|Kuwait City,47.98,29.37
KG|Kyrgyzstan|74.5,41.5|Bishkek,74.57,42.87
LA|Laos|103,19.5|Vientiane,102.63,17.98
LV|Latvia|25.5,56.8|Riga,24.11,56.95
LB|Lebanon|35.9,33.9|Beirut,35.50,33.89
LS|Lesotho|28.2,-29.5|Maseru,27.48,-29.31
LR|Liberia|-9.3,6.5|Monrovia,-10.80,6.30
LY|Libya|18,27|Tripoli,13.19,32.89
LT|Lithuania|23.9,55.3|Vilnius,25.28,54.69
LU|Luxembourg|6.1,49.75|Luxembourg,6.13,49.61
MG|Madagascar|46.7,-19.5|Antananarivo,47.51,-18.88
MW|Malawi|33.6,-13.3|Lilongwe,33.77,-13.96
MY|Malaysia|102.3,4|Kuala Lumpur,101.69,3.14
ML|Mali|-3.5,17.5|Bamako,-8.00,12.64
MT|Malta|14.4,35.9|Valletta,14.51,35.90
MR|Mauritania|-10.5,20|Nouakchott,-15.98,18.08
MU|Mauritius|57.55,-20.28|Port Louis,57.50,-20.16
MX|Mexico|-102.5,23.8|Mexico City,-99.13,19.43
MD|Moldova|28.5,47.2|Chisinau,28.86,47.01
MN|Mongolia|103,46.8|Ulaanbaatar,106.91,47.89
ME|Montenegro|19.3,42.8|Podgorica,19.26,42.44
MA|Morocco|-6.5,32|Rabat,-6.84,34.02
MZ|Mozambique|38.5,-13.8|Maputo,32.57,-25.97
MM|Myanmar|96,21|Naypyidaw,96.13,19.76
NA|Namibia|17,-21.5|Windhoek,17.08,-22.56
NP|Nepal|83.9,28.3|Kathmandu,85.32,27.72
NL|Netherlands|5.7,52.2|Amsterdam,4.90,52.37
NC|New Caledonia|165.6,-21.4|Noumea,166.45,-22.27
NZ|New Zealand|171.5,-43.3|Wellington,174.78,-41.29
NI|Nicaragua|-85,12.9|Managua,-86.25,12.11
NE|Niger|9.5,17.5|Niamey,2.11,13.51
NG|Nigeria|8,9.5|Abuja,7.40,9.08
MK|North Macedonia|21.7,41.6|Skopje,21.43,42.00
NO|Norway|9,61|Oslo,10.75,59.91
OM|Oman|56.5,21.5|Muscat,58.41,23.59
PK|Pakistan|69.5,29.8|Islamabad,73.05,33.68
PS|Palestine|35.25,32|Ramallah,35.21,31.90
PA|Panama|-81,8.4|Panama City,-79.52,8.98
PG|Papua New Guinea|143.8,-6.2|Port Moresby,147.18,-9.44
PY|Paraguay|-58.3,-23.3|Asuncion,-57.58,-25.26
PE|Peru|-75,-9.5|Lima,-77.04,-12.05
PH|Philippines|121,16.5|Manila,120.98,14.60
PL|Poland|19.3,52|Warsaw,21.01,52.23
PT|Portugal|-8,39.6|Lisbon,-9.14,38.72
PR|Puerto Rico|-66.4,18.2|San Juan,-66.11,18.47
QA|Qatar|51.2,25.3|Doha,51.53,25.29
RO|Romania|25,45.8|Bucharest,26.10,44.43
RU|Russia|95,62|Moscow,37.62,55.76
RW|Rwanda|29.9,-2|Kigali,30.06,-1.94
SA|Saudi Arabia|45,24|Riyadh,46.68,24.71
SN|Senegal|-14.5,14.6|Dakar,-17.47,14.72
RS|Serbia|20.8,44|Belgrade,20.46,44.79
SL|Sierra Leone|-11.8,8.6|Freetown,-13.23,8.48
SG|Singapore|103.82,1.36|Singapore,103.82,1.35
SK|Slovakia|19.4,48.7|Bratislava,17.11,48.15
SI|Slovenia|14.8,46.1|Ljubljana,14.51,46.05
SB|Solomon Islands|160.1,-9.6|Honiara,159.96,-9.43
SO|Somalia|45.5,3.5|Mogadishu,45.32,2.05
ZA|South Africa|24,-30|Pretoria,28.19,-25.75
SS|South Sudan|30,7.3|Juba,31.58,4.85
ES|Spain|-3.8,40.2|Madrid,-3.70,40.42
LK|Sri Lanka|80.7,7.6|Colombo,79.86,6.93
SD|Sudan|30,16|Khartoum,32.56,15.50
SR|Suriname|-55.9,4.2|Paramaribo,-55.20,5.85
SE|Sweden|15,62|Stockholm,18.07,59.33
CH|Switzerland|8.2,46.8|Bern,7.45,46.95
SY|Syria|38.5,35|Damascus,36.29,33.51
TW|Taiwan|121,23.8|Taipei,121.57,25.03
TJ|Tajikistan|71,38.6|Dushanbe,68.79,38.56
TZ|Tanzania|34.8,-6.3|Dodoma,35.74,-6.16
TH|Thailand|101,15.5|Bangkok,100.50,13.76
TL|Timor-Leste|125.8,-8.8|Dili,125.57,-8.56
TG|Togo|1,8.5|Lome,1.23,6.13
TT|Trinidad and Tobago|-61.3,10.4|Port of Spain,-61.51,10.65
TN|Tunisia|9.5,34.5|Tunis,10.18,36.81
TR|Turkey|35,39|Ankara,32.86,39.93
TM|Turkmenistan|59,39.5|Ashgabat,58.38,37.96
UG|Uganda|32.4,1.6|Kampala,32.58,0.35
UA|Ukraine|31.5,49|Kyiv,30.52,50.45
AE|United Arab Emirates|54.3,23.6|Abu Dhabi,54.37,24.45
GB|United Kingdom|-1.5,52.8|London,-0.13,51.51
US|United States|-98.5,39.5|Washington,-77.04,38.91
UY|Uruguay|-56,-32.8|Montevideo,-56.16,-34.90
UZ|Uzbekistan|64,41.5|Tashkent,69.24,41.30
VU|Vanuatu|167,-15.3|Port Vila,168.32,-17.73
VE|Venezuela|-66,7.5|Caracas,-66.90,10.48
VN|Vietnam|105.5,21.3|Hanoi,105.83,21.03
YE|Yemen|47.5,15.7|Sanaa,44.21,15.37
ZM|Zambia|27,-14|Lusaka,28.32,-15.39
ZW|Zimbabwe|29.8,-19|Harare,31.05,-17.83
BH|Bahrain|50.55,26.05|Manama,50.59,26.23"""
def polys(g): return [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
def rounded(g): return [[[[round(c[0], 3), round(c[1], 3)] for c in r] for r in p] for p in polys(g)]
# France's lands over the sea are countries of their own here: code, name, west, east, south, north
FAR = (("GF", "French Guiana", -55, -51, 2, 6), ("RE", "Reunion", 55, 56, -22, -20), ("MQ", "Martinique", -62, -60.5, 14, 15), ("GP", "Guadeloupe", -62, -60.8, 15.6, 16.7), ("YT", "Mayotte", 44.9, 45.4, -13.1, -12.5))
NAMES = {"EH": "Western Sahara", "XS": "Somaliland", "XC": "Northern Cyprus", "XJ": "Siachen", "GS": "South Georgia", "TF": "French Southern Lands", "AQ": "Antarctica", **{k: n for k, n, *_ in FAR}}
OURS = {"Somaliland": "XS", "Northern Cyprus": "XC", "Siachen Glacier": "XJ"}                    # they have no code of their own in the source
S, label = {}, {}
for f in load(COUNTRIES):
    p = f["properties"]; k = OURS.get(p["ADMIN"]) or p["ISO_A2_EH"]
    if k == "-99": sys.exit(f"a country without a code: {p['ADMIN']}")
    if p["ADMIN"] in (p["SOVEREIGNT"], *OURS) or k not in label: label[k] = (p["NAME"], [round(p["LABEL_X"], 2), round(p["LABEL_Y"], 2)])
    for P in rounded(f["geometry"]):
        x, y = P[0][0]; far = next((c for c, _, w, e, lo, hi in FAR if k == "FR" and w < x < e and lo < y < hi), k)
        S.setdefault(far, []).append(P)
C, miss = {}, []
for row in T.split("\n"):
    k, name, at, cap = row.split("|"); x, y = map(float, at.split(",")); cn, cx, cy = cap.split(",")
    if k not in S: miss.append(k); continue
    C[k] = {"name": name, "capital": [cn, float(cx), float(cy)], "at": [x, y], "polys": S[k]}
for k in S:
    if k not in C: C[k] = {"name": NAMES.get(k) or label[k][0], "capital": None, "at": label.get(k, (0, S[k][0][0][0]))[1] if k not in {c for c, *_ in FAR} else S[k][0][0][0], "polys": S[k]}
# The source has five times more points than a picture needs, and every point is drawn 30 times a second. Borders are thinned (Douglas-Peucker),
# each stretch between two meeting points once and the same way for both neighbours, so that no gap opens between them.
THIN = 0.03                                                                    # degrees: how far a thinned border may lie from the true one (about 3 km)
def thin(rings):
    near, ends = {}, set()
    for r in rings:
        for a, b in zip(r, r[1:]): near.setdefault(tuple(a), set()).add(tuple(b)); near.setdefault(tuple(b), set()).add(tuple(a))
    ends = {p for p, n in near.items() if len(n) > 2}; done = {}
    def far(p, a, b):
        k = math.cos(math.radians((a[1] + b[1]) / 2)); ax, ay, dx, dy, px, py = a[0] * k, a[1], (b[0] - a[0]) * k, b[1] - a[1], p[0] * k, p[1]
        u = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy))) if dx or dy else 0
        return math.hypot(px - ax - u * dx, py - ay - u * dy)
    def line(L):
        keep, todo = {0, len(L) - 1}, [(0, len(L) - 1)]
        while todo:
            i, j = todo.pop()
            if j - i < 2: continue
            d, m = max((far(L[m], L[i], L[j]), m) for m in range(i + 1, j))
            if d > THIN: keep.add(m); todo += [(i, m), (m, j)]
        return [L[i] for i in sorted(keep)]
    def arc(L):
        back = L[::-1] < L; key = tuple(map(tuple, L[::-1] if back else L))
        if key not in done: done[key] = line([list(p) for p in key])
        return done[key][::-1] if back else done[key]
    for r in rings:
        o = r[:-1]; cut = [i for i, p in enumerate(o) if tuple(p) in ends]
        if len(cut) < 2:                                                      # a ring by itself (an island, or one neighbour round it): cut at two places both sides would choose
            i = cut[0] if cut else min(range(len(o)), key=lambda i: o[i]); j = max(range(len(o)), key=lambda j: (far(o[j], o[i], o[i]), o[j])); cut = sorted({i, j})
        o = o[cut[0]:] + o[:cut[0]]; cut = [c - cut[0] for c in cut] + [len(o)]; o = o + o[:1]; n = []
        for a, b in zip(cut, cut[1:]): n += arc(o[a:b + 1])[:-1]
        if len(n) >= 3: r[:] = n + n[:1]                                      # an island too small to thin stays as it is
thin([r for c in C.values() for p in c["polys"] for r in p])
# areas somebody claims, with their own shapes (one name may come in several pieces)
D = {}
for f in load(DISPUTED):
    p = f["properties"]; n = (p.get("BRK_NAME") or p.get("NAME")).strip("\ufeff "); P = rounded(f["geometry"]); r = P[0][0]
    if n in D: D[n]["polys"] += P
    else: D[n] = {"note": p.get("NOTE_BRK"), "at": [p["LABEL_X"], p["LABEL_Y"]] if p.get("LABEL_X") is not None else [round(sum(c[0] for c in r) / len(r), 2), round(sum(c[1] for c in r) / len(r), 2)], "polys": P}
edges = Counter(tuple(sorted((tuple(a), tuple(b)))) for c in C.values() for p in c["polys"] for r in p for a, b in zip(r, r[1:]))
json.dump({"about": "shapes: Natural Earth (public domain), countries 1:50m, claimed areas 1:10m, see data/SOURCE.md; made by build_world.py", "countries": C, "disputed": D}, open(os.path.join(HERE, "world.json"), "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
print("countries", len(C), "claimed areas", len(D), "points", sum(len(r) for c in C.values() for p in c["polys"] for r in p)); print("in the table, not in the source:", miss); print("edges once/twice:", Counter(edges.values()))
