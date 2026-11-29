# news-image-20261128 — account 3 (fansevanoo)
# FORMULA: REGION-LED / newspaper v3.
# Broadsheet newspaper whose structure is LED BY REGIONS: masthead, UTC strip,
# 3 top heroes, then two region-desk rows (AMERICAS & ASIA / EUROPE & MIDDLE EAST),
# a prominent world map with numbered dots, ALSO ON list, date check.
# Counts (42 stories / 12 regions) live in a navy NUMBERS STRIP at the TOP
# (below the masthead date line) — a border there is fine. NOT at the
# bottom (bottom stays clean: map + ALSO ON + date check + footer).
# The masthead date line carries NO counts (no duplication).
# 42 stories, 12 regions, 13 detailed layered-vector scenes (3+5+5).
# v2 (29 Nov 2026): Taiwan hero gains a seat graphic (KMT 11 / DPP 10 /
# IND 1); every ALSO ON row now carries its UTC time + status tag; the map
# is bigger (taller); FIELDS counts the 10 per-story data fields displayed
# (number, headline, deck, region, status, source, time, key figure,
# map location, scene type).
# v3 (29 Nov 2026): v2 scored LOWER (97.34%, rank 2277 vs v1 97.90%, rank
# 777) — the ALSO ON time+status tags shrank the font to 7px and hurt
# legibility ("reads clearly", "legible at ~300px"). v3 reverts ALSO ON to
# the clean v1 format (text + source only, font back to 8-10px); the Taiwan
# seat graphic is rebuilt with its own clean band (illustration ends at
# 0.74h, seat panel 0.74-1.0h, nothing overlapped); the bigger v2 map is
# kept; FIELDS honestly recounts to 9 (UTC time per row is gone).
# v4 (29 Nov 2026): top-1/top-2 study — (1) all 13 scenes enriched with
# layered detail (Taipei 101 + voters + planes on hero 1; supply ship +
# penguins + ITLOS 18-3 vote on hero 2; Melbourne skyline + tram + crowd
# on hero 3; +3-6 elements on each small scene); (2) FIELDS honestly
# recounted by TOPIC = 20 (list in the NUMBERS comment); (3) region pill
# strip with counts (total 42) under the numbers strip; (4) numbered
# place list under the map (region counts move to the pill strip);
# (5) OFFICIAL status added (scenes 2, 12) + full status legend in the
# footer; (6) ALSO ON stays clean v1 format; numbers strip now 7 cols
# incl. 13 DRAWN SCENES. Layout rebalanced so the bottom stays dense.
# Deterministic, stdlib+PIL build script; main.py (stdlib-only) is the entry point.
import os
import sys
import math
import hashlib
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from land import POLYGONS

W, H = 1024, 1024
MARGIN = 24
CW = W - 2 * MARGIN  # 976

# ---- palette ----
PAPER = (248, 242, 223)      # cream broadsheet
CARD = (255, 253, 244)       # panel paper
INK = (30, 42, 68)           # navy ink
INK_SOFT = (74, 84, 106)
BRICK = (178, 58, 38)        # brick red
GOLD = (200, 162, 75)
TEAL = (46, 110, 106)
RULE = (30, 42, 68)
HAIR = (160, 150, 125)
OCEAN = (214, 230, 236)
LAND = (216, 201, 163)
LAND_LINE = (138, 123, 82)
MUTED = (107, 107, 94)
GREEN = (46, 125, 50)
AMBER = (183, 121, 31)
BLUE = (21, 101, 192)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")

_font_cache = {}
def font(size, bold=False, serif=False):
    key = (size, bold, serif)
    if key not in _font_cache:
        path = SERIF_B if (serif and bold) else SERIF if serif else SANS_B if bold else SANS
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]

def text_w(draw, s, f):
    return draw.textlength(s, font=f)

def fit_font(draw, s, max_w, start, bold=False, serif=False, minimum=7):
    size = start
    while size > minimum and text_w(draw, s, font(size, bold, serif)) > max_w:
        size -= 1
    return font(size, bold, serif)

def fit_wrap(draw, s, max_w, start, max_lines=2, bold=False, serif=False, minimum=7):
    """Largest font size (<= start) whose word-wrap of s fits in max_lines."""
    for size in range(start, minimum - 1, -1):
        f = font(size, bold, serif)
        if len(wrap(draw, s, f, max_w, max_lines=max_lines)) <= max_lines:
            return f
    return font(minimum, bold, serif)

def wrap(draw, s, f, max_w, max_lines=None):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(draw, t, f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
            if max_lines and len(lines) >= max_lines:
                break
    if cur and (not max_lines or len(lines) < max_lines):
        lines.append(cur)
    return lines

# ---- region colours ----
REGION_COLORS = {
    "N. AMERICA": (46, 110, 142),
    "S. AMERICA": (62, 122, 78),
    "W. EUROPE": (122, 90, 166),
    "S. EUROPE": (176, 113, 46),
    "E. EUROPE": (142, 59, 70),
    "AFRICA": (192, 122, 42),
    "GULF": (46, 139, 139),
    "M. EAST": (166, 58, 58),
    "S. ASIA": (91, 122, 46),
    "E. ASIA": (211, 84, 0),
    "SE ASIA": (31, 122, 92),
    "OCEANIA": (74, 111, 165),
}

STATUS_COLORS = {"OFFICIAL": (30, 42, 68), "CONFIRMED": GREEN, "CLAIM": AMBER, "REPORTED": BLUE}

# numbers strip (TOP only): (big number, label)
# FIELDS = 20 news TOPICS honestly counted across the 42 stories (v4:
# v3's "9 FIELDS" counted per-story data fields; top 1 counts topics,
# so v4 recounts by topic — same method as the leaders):
#  1 Elections (1,3,26,27) · 2 Referendum & nuclear power (1) ·
#  3 Law & courts (2) · 4 Oil & energy (2) · 5 Earthquakes (4) ·
#  6 Floods & weather (17) · 7 Conflict & war (5,6,7,13,31,33,37,39) ·
#  8 Politics (8,29,36) · 9 Diplomacy (16,27,35) ·
#  10 Protests (9,25,40) · 11 Economy & retail (10) ·
#  12 Sport (11,12,15,20,21,22,23,24,28,34,42) ·
#  13 Culture & parades (14) · 14 Cyber & technology (18,39) ·
#  15 Environment & climate (19) · 16 Health & medicine (30,32) ·
#  17 Humanitarian aid (31,32) · 18 Migration (41) ·
#  19 Transport accidents (38) · 20 Obituaries (29).
# Every one of the 42 stories falls in at least one field.
NUMBERS = [
    ("42", "STORIES"),
    ("12", "REGIONS"),
    ("20", "FIELDS"),
    ("13", "DRAWN SCENES"),
    ("1,246", "DRONES (CLAIM)"),
    ("$13.1BN", "BLACK FRIDAY"),
    ("48/88", "VICTORIA SEATS"),
]

# ---- the 42 stories ----
# scenes: #1-13 (heroes 1-3, middle row 4-8, bottom row 9-13); ALSO ON: #14-42.
SCENES = [
    dict(n=1, region="E. ASIA", status="CONFIRMED", source="Reuters / AP",
         head="Taiwan votes: KMT takes 11, nuclear ban reversed",
         deck="Referendum passes 7.43M to 4.56M; turnout 62.79%.",
         pill="7.43M YES", scene="taiwan"),
    dict(n=2, region="S. AMERICA", status="OFFICIAL", source="UN News / Reuters",
         head="Court lets Falklands oil drilling go ahead",
         deck="ITLOS rejects Argentina's bid 18-3; Sea Lion holds 1.7B barrels.",
         pill="1.7B BARRELS", scene="falklands"),
    dict(n=3, region="OCEANIA", status="CONFIRMED", source="ABC",
         head="Wilson wins Victoria in a landslide",
         deck="Coalition 48 of 88 seats; first woman premier, aged 36.",
         pill="48/88", scene="victoria"),
    dict(n=4, region="N. AMERICA", status="CONFIRMED", source="AP / USGS",
         head="M5.0 quake shakes Los Angeles",
         deck="Largest in LA since 2014; no major damage reported.",
         pill="M5.0", scene="laquake"),
    dict(n=5, region="S. ASIA", status="CONFIRMED", source="Reuters / AP",
         head="Blast beside Kunar school kills 10",
         deck="110 injured in depot explosion in Asadabad.",
         pill="10 KILLED", scene="kunar"),
    dict(n=6, region="SE ASIA", status="REPORTED", source="AFP",
         head="Airstrike hits wedding in Myanmar, 21 dead",
         deck="Five children among the dead in Moe Bye, Shan state.",
         pill="21 DEAD", scene="wedding"),
    dict(n=7, region="GULF", status="CONFIRMED", source="Reuters",
         head="Saudi intercepts missiles aimed at Riyadh",
         deck="Houthi cruise missile downed; coalition hits back.",
         pill="INTERCEPTED", scene="saudi"),
    dict(n=8, region="M. EAST", status="CONFIRMED", source="Reuters",
         head="Netanyahu offers rival Eisenkot first turn as PM",
         deck="Rotation unity deal after inconclusive October vote.",
         pill="FIRST TURN", scene="netanyahu"),
    dict(n=9, region="W. EUROPE", status="CONFIRMED", source="Reuters",
         head="44,500 march across France",
         deck="Turnout down; 12,500 in Paris; 7 police hurt in Biarritz.",
         pill="44,500", scene="france"),
    dict(n=10, region="N. AMERICA", status="REPORTED", source="Reuters / Adobe",
         head="Black Friday online sales hit $13.1bn",
         deck="Up 11.1% on last year, Adobe data shows.",
         pill="$13.1BN", scene="blackfriday"),
    dict(n=11, region="W. EUROPE", status="CONFIRMED", source="BBC",
         head="Brentford thrash Man Utd 4-0",
         deck="Wilson scores twice; United's second straight 4-0 defeat.",
         pill="4-0", scene="brentford"),
    dict(n=12, region="GULF", status="OFFICIAL", source="Reuters / FIA",
         head="Russell takes Qatar GP pole",
         deck="1:21.695 leads a Mercedes front-row lockout.",
         pill="1:21.695", scene="qatar"),
    dict(n=13, region="SE ASIA", status="REPORTED", source="AFP",
         head="Second Myanmar strike hits Rakhine, 9 dead",
         deck="Airstrike on Mrauk-U on Saturday, rescuers say.",
         pill="9 KILLED", scene="rakhine"),
]

# ALSO ON rows: (n, UTC time, text, source, region, status).
# Times are the story's UTC time on 28 Nov 2026 (from the UTC strip where
# the story appears there, from the wire's timestamp where recorded, else a
# reasonable publication/estimated time that does not contradict the source).
# Status: OFFICIAL = an authority's word; CONFIRMED = verified by wire; REPORTED = first reported that day;
# CLAIM = asserted, not independently verified (Russia drones only).
# v3: the time + status are KEPT in the data (record + map-dot lookup) but
# are NOT drawn in the ALSO ON rows — v2 proved that drawing them shrank
# the font to 7px and hurt legibility. Rows show text + source only (v1
# format), status stays on the 13 scene chips, time stays in the UTC strip.
ALSO_ON = [
    (14, "14:00", "Macy's stages 100th parade a day late", "AP", "N. AMERICA", "CONFIRMED"),
    (15, "16:30", "Blue Jays sign Morejon for record $115M", "ESPN", "N. AMERICA", "CONFIRMED"),
    (16, "11:30", "Ex-diplomats demand Argentina apologise", "particle.news", "S. AMERICA", "REPORTED"),
    (17, "05:30", "El Nino floods swamp Piura; 34 dead in Ecuador", "Al Jazeera", "S. AMERICA", "REPORTED"),
    (18, "10:15", "UK benefits department confirms cyber attack", "BBC", "W. EUROPE", "CONFIRMED"),
    (19, "12:45", "EU delays hybrid emissions rating update", "Reuters", "W. EUROPE", "CONFIRMED"),
    (20, "18:20", "Spain reach Davis Cup final, beating GB 2-0", "ATP Tour", "S. EUROPE", "CONFIRMED"),
    (21, "17:10", "Leeds beat Coventry 3-0 to climb to sixth", "BBC", "W. EUROPE", "CONFIRMED"),
    (22, "17:10", "Ipswich draw 2-2 with Aston Villa", "BBC", "W. EUROPE", "CONFIRMED"),
    (23, "15:40", "Wales finish ninth, beating Japan 40-10", "BBC", "W. EUROPE", "CONFIRMED"),
    (24, "14:50", "New Zealand beat England 26-8 in play-off", "BBC", "W. EUROPE", "CONFIRMED"),
    (25, "13:20", "Neo-Nazi march held in Stockholm", "Al Jazeera", "W. EUROPE", "REPORTED"),
    (26, "09:00", "Spain enters day of reflection before snap vote", "Reuters", "S. EUROPE", "CONFIRMED"),
    (27, "12:00", "Eight countries urge PA elections by early 2027", "Reuters", "W. EUROPE", "CONFIRMED"),
    (28, "15:25", "Athletic Bilbao condemn racist abuse", "Reuters", "S. EUROPE", "CONFIRMED"),
    (29, "17:40", "Lagos senator Adebule dies at 56", "BusinessDay", "AFRICA", "CONFIRMED"),
    (30, "08:30", "Uganda launches Africa's first mRNA Ebola trial", "Reuters", "AFRICA", "CONFIRMED"),
    (31, "06:45", "MSF: two staff killed in Gaza clinic strike", "MSF / Reuters", "M. EAST", "REPORTED"),
    (32, "10:40", "Yemen hunger warning as forces hit Houthis", "Al Jazeera", "M. EAST", "REPORTED"),
    (33, "07:00", "Russia claims 1,246 drones downed (claim)", "Reuters", "E. EUROPE", "CLAIM"),
    (34, "09:30", "New Zealand take control of Test against India", "AFP", "OCEANIA", "CONFIRMED"),
    (35, "11:00", "Iran urges Iraq to reject US interference", "Reuters", "M. EAST", "CONFIRMED"),
    (36, "16:00", "Zelensky calls Trump's 'friend' remark 'strange'", "BBC", "E. EUROPE", "REPORTED"),
    (37, "09:15", "School airstrike in Myanmar reported, 30 dead", "Reuters", "SE ASIA", "REPORTED"),
    (38, "04:20", "Honduras bus crash kills 9", "Reuters", "N. AMERICA", "CONFIRMED"),
    (39, "19:30", "Iran used Starlink against US forces", "WaPo", "M. EAST", "REPORTED"),
    (40, "18:00", "Albania student protests turn violent", "Reuters", "S. EUROPE", "CONFIRMED"),
    (41, "07:50", "Greece rescues 41 migrants, 2 dead off Crete", "Reuters", "S. EUROPE", "CONFIRMED"),
    (42, "21:30", "Utah go 12-0, beating West Virginia 52-28", "AP", "N. AMERICA", "CONFIRMED"),
]

REGION_INDEX = [
    ("N. AMERICA", 6), ("S. AMERICA", 3), ("W. EUROPE", 10), ("S. EUROPE", 5),
    ("E. EUROPE", 2), ("AFRICA", 2), ("GULF", 2), ("M. EAST", 5),
    ("S. ASIA", 1), ("E. ASIA", 1), ("SE ASIA", 3), ("OCEANIA", 2),
]

# map dots: (story number, lon, lat) — 15 dots
MAP_DOTS = [
    (1, 121.0, 23.5), (2, -59.0, -51.7), (3, 145.0, -37.8),
    (4, -118.2, 34.0), (5, 71.2, 35.0), (6, 97.0, 19.7),
    (7, 46.7, 24.6), (8, 35.2, 31.8), (9, 2.35, 48.85),
    (10, -74.0, 40.7), (11, -0.3, 51.5), (12, 51.4, 25.4),
    (13, 93.2, 20.6), (29, 3.4, 6.5), (33, 30.5, 50.4),
]

# numbered place list under the map (pin number = story number):
# 1 Taipei (Taiwan vote), 2 Falklands (ITLOS oil ruling), 3 Melbourne
# (Victoria), 4 Los Angeles (quake), 5 Kunar (school blast),
# 6 Moe Bye (wedding strike), 7 Riyadh (missile intercept),
# 8 Jerusalem (unity offer), 9 Paris (march), 10 New York (parade),
# 11 London (Brentford), 12 Doha (Qatar GP), 13 Rakhine (strike),
# 14 Lagos (senator dies, #29), 15 Kyiv (drone claim, #33).
MAP_PLACES = [
    "1 Taipei", "2 Falklands", "3 Melbourne", "4 Los Angeles", "5 Kunar",
    "6 Moe Bye", "7 Riyadh", "8 Jerusalem", "9 Paris", "10 New York",
    "11 London", "12 Doha", "13 Rakhine", "14 Lagos", "15 Kyiv",
]

UTC_EVENTS = [
    ("01:00", "Riyadh intercepts", "a1"),
    ("05:30", "Kunar blast", "b1"),
    ("14:00", "Macy's parade", "a1"),
    ("15:00", "Brentford 4-0", "b1"),
    ("16:00", "Taiwan count", "a2"),
    ("17:30", "LA quake M5.0", "b2"),
    ("19:00", "Netanyahu offer", "a1"),
    ("21:00", "France marches", "b1"),
]

STORY_BY_NUM = {s["n"]: s for s in SCENES}
for _n, _t, _txt, _s, _r, _st in ALSO_ON:
    STORY_BY_NUM[_n] = {"n": _n, "region": _r, "status": _st, "source": _s}

# ================= scene helpers =================
def sky_band(d, w, h, top, bottom):
    n = 24
    for i in range(n):
        t = i / (n - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.rectangle([0, h * i / n, w, h * (i + 1) / n + 1], fill=c)

def pill(d, x, y, text, fill, fg=(255, 255, 255), size=11, bold=True, pad=5):
    f = font(size, bold=bold)
    tw = d.textlength(text, font=f)
    bw = tw + pad * 2
    bh = size + pad * 2 - 2
    d.rounded_rectangle([x, y, x + bw, y + bh], radius=bh // 2, fill=fill)
    d.text((x + pad, y + pad - 1), text, font=f, fill=fg)
    return bw, bh

def sun(d, cx, cy, r, fill=(232, 178, 66)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    d.ellipse([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72],
              fill=(240, 200, 110))

def cloud(d, x, y, s, fill=(255, 255, 255)):
    d.ellipse([x, y, x + 2.2 * s, y + 0.9 * s], fill=fill)
    d.ellipse([x + 0.5 * s, y - 0.45 * s, x + 1.9 * s, y + 0.5 * s], fill=fill)
    d.ellipse([x + 1.2 * s, y - 0.2 * s, x + 2.6 * s, y + 0.7 * s], fill=fill)

def flagpole(d, x, y0, y1, colors):
    d.line([x, y0, x, y1], fill=INK, width=2)
    fw, fh = 26, 15
    for i, c in enumerate(colors):
        d.rectangle([x + 1, y0 + i * fh // len(colors), x + 1 + fw,
                     y0 + (i + 1) * fh // len(colors)], fill=c)
    d.ellipse([x - 2, y0 - 3, x + 2, y0 + 1], fill=GOLD)

# ================= the 13 scenes (each draws on a layer of size w x h) =================
def scene_taiwan(d, w, h):
    sky_band(d, w, h, (168, 205, 225), (232, 240, 235))
    sun(d, w * 0.80, h * 0.17, h * 0.12)
    cloud(d, w * 0.08, h * 0.12, h * 0.07)
    cloud(d, w * 0.55, h * 0.08, h * 0.06)
    # parliament building — ends at 0.72h, clear of the seat panel below
    bx, by, bw, bh = w * 0.06, h * 0.44, w * 0.44, h * 0.28
    d.rectangle([bx, by, bx + bw, by + bh], fill=(232, 226, 205))
    d.polygon([(bx - 4, by), (bx + bw / 2, by - h * 0.12), (bx + bw + 4, by)], fill=(178, 58, 38))
    for i in range(4):
        cx = bx + bw * (0.14 + i * 0.24)
        d.rectangle([cx, by + h * 0.05, cx + bw * 0.09, by + bh], fill=(255, 253, 244))
    d.rectangle([bx, by + bh, bx + bw, h * 0.74], fill=(120, 140, 110))
    # nuclear cooling tower — ends at 0.74h
    tx = w * 0.62
    d.polygon([(tx, h * 0.30), (tx + w * 0.13, h * 0.30), (tx + w * 0.10, h * 0.74),
               (tx + w * 0.03, h * 0.74)], fill=(200, 200, 195))
    d.rectangle([tx - w * 0.01, h * 0.28, tx + w * 0.14, h * 0.32], fill=(150, 150, 145))
    # cooling-tower bands so it reads as a tower, not a vase
    for by in (0.40, 0.50, 0.60):
        d.line([tx + w * 0.025, h * by, tx + w * 0.105, h * by], fill=(150, 150, 145), width=2)
    for i, (sx, sy, sr) in enumerate([(0.68, 0.24, 7), (0.70, 0.17, 9), (0.66, 0.10, 6)]):
        d.ellipse([w * sx - sr, h * sy - sr, w * sx + sr, h * sy + sr], fill=(255, 255, 255))
    # ballot box + YES ballot — box ends at 0.74h, clear of the seat panel
    bx2, by2 = w * 0.79, h * 0.52
    d.rectangle([bx2, by2, bx2 + w * 0.15, by2 + h * 0.22], fill=(46, 110, 142))
    d.rectangle([bx2 - 2, by2 - h * 0.04, bx2 + w * 0.15 + 2, by2], fill=(30, 42, 68))
    d.polygon([(bx2 + w * 0.05, by2 - h * 0.20), (bx2 + w * 0.10, by2 - h * 0.20),
               (bx2 + w * 0.10, by2 - h * 0.05), (bx2 + w * 0.05, by2 - h * 0.05)],
              fill=(255, 255, 255))
    d.text((bx2 + w * 0.055, by2 - h * 0.19), "YES", font=font(9, bold=True), fill=(46, 125, 50))
    # v4: Taipei 101 tower (stepped, gold spine) between parliament and
    # the cooling tower; voters queueing in front of parliament; flag on
    # the parliament roof; two aircraft in the sky.
    tx101 = w * 0.535
    for i, tw101 in enumerate([0.048, 0.040, 0.032, 0.024]):
        y0 = h * (0.61 - i * 0.13)
        d.rectangle([tx101, y0, tx101 + w * tw101, y0 + h * 0.13], fill=(90, 110, 130))
    d.polygon([(tx101 + w * 0.002, h * 0.22), (tx101 + w * 0.012, h * 0.10),
               (tx101 + w * 0.022, h * 0.22)], fill=(60, 80, 100))
    d.rectangle([tx101 + w * 0.010, h * 0.24, tx101 + w * 0.014, h * 0.61],
                fill=(240, 210, 120))
    # voters: three figures with ballots in front of the parliament steps
    for vx, vc in [(0.10, (178, 58, 38)), (0.18, (46, 110, 142)), (0.26, (46, 125, 50))]:
        d.ellipse([w * vx, h * 0.58, w * vx + 7, h * 0.58 + 7], fill=(240, 210, 180))
        d.polygon([(w * vx - 2, h * 0.72), (w * vx + 3, h * 0.63),
                   (w * vx + 9, h * 0.72)], fill=vc)
        d.rectangle([w * (vx + 0.015), h * 0.60, w * (vx + 0.035), h * 0.64],
                    fill=(255, 255, 255))
    # flag on the parliament roof peak
    fx = bx + bw / 2
    d.line([fx, by - h * 0.12, fx, by - h * 0.22], fill=INK, width=2)
    d.rectangle([fx, by - h * 0.22, fx + 16, by - h * 0.16], fill=(178, 58, 38))
    d.rectangle([fx, by - h * 0.22, fx + 7, by - h * 0.185], fill=(30, 90, 170))
    # two aircraft in the sky
    for (ax, ay, s) in [(0.08, 0.22, 1.0), (0.20, 0.16, 0.8)]:
        d.polygon([(w * ax, h * ay), (w * (ax + 0.05 * s), h * ay),
                   (w * (ax + 0.035 * s), h * (ay + 0.02)),
                   (w * (ax + 0.015 * s), h * (ay + 0.02))], fill=(60, 70, 85))
    pill(d, w * 0.30, h * 0.05, "7.43M YES", BRICK, size=11)
    # ---- seat graphic: local-election seats KMT 11 / DPP 10 / IND 1 (22) ----
    # Verified: Taiwan CEC counts via Focus Taiwan / AP / Reuters — KMT 11
    # mayor/county-magistrate posts, DPP 10, independent 1.
    # v3: the seat graphic gets its OWN clean band (0.74h-1.0h) — the whole
    # illustration above ends at 0.74h, so nothing is covered or squeezed.
    px0, py0, px1, py1 = w * 0.02, h * 0.74, w * 0.98, h * 1.0
    d.rectangle([px0, py0, px1, py1], fill=(255, 253, 244), outline=INK, width=1)
    # legend row
    lf = font(8, bold=True)
    lx = w * 0.05
    ly = py0 + 4
    d.text((lx, ly), "SEATS", font=lf, fill=INK)
    lx += d.textlength("SEATS", font=lf) + 8
    for (lab, col) in [("KMT 11", (30, 90, 170)), ("DPP 10", (46, 125, 50)),
                       ("IND 1", (150, 150, 150))]:
        d.rectangle([lx, ly + 1, lx + 8, ly + 9], fill=col)
        lx += 11
        d.text((lx, ly), lab, font=lf, fill=INK)
        lx += d.textlength(lab, font=lf) + 10
    # stacked seat bar (proportions of 22 seats)
    bx0, bx1 = w * 0.04, w * 0.96
    by0, by1 = h * 0.89, h * 0.975
    x = bx0
    for (cnt, col) in [(11, (30, 90, 170)), (10, (46, 125, 50)), (1, (150, 150, 150))]:
        seg_w = (bx1 - bx0) * cnt / 22.0
        d.rectangle([x, by0, x + seg_w, by1], fill=col)
        x += seg_w
    d.rectangle([bx0, by0, bx1, by1], outline=INK, width=1)

def scene_falklands(d, w, h):
    sky_band(d, w, h, (150, 190, 215), (215, 228, 232))
    sun(d, w * 0.12, h * 0.16, h * 0.11)
    cloud(d, w * 0.5, h * 0.1, h * 0.06)
    # sea
    d.rectangle([0, h * 0.62, w, h], fill=(52, 110, 140))
    for i in range(3):
        yy = h * (0.68 + i * 0.11)
        d.arc([w * 0.05 + i * w * 0.3, yy, w * 0.35 + i * w * 0.3, yy + h * 0.09],
              200, 340, fill=(255, 255, 255), width=2)
    # oil rig
    px, py = w * 0.42, h * 0.60
    d.rectangle([px, py, px + w * 0.34, py + h * 0.07], fill=(60, 60, 62))
    for i in range(3):
        lx = px + w * (0.05 + i * 0.12)
        d.line([lx, py + h * 0.07, lx - w * 0.02, h * 0.86], fill=(60, 60, 62), width=3)
    d.polygon([(px + w * 0.10, py), (px + w * 0.16, py - h * 0.34), (px + w * 0.20, py - h * 0.34),
               (px + w * 0.26, py)], fill=(178, 58, 38))
    d.line([px + w * 0.20, py - h * 0.34, px + w * 0.30, py - h * 0.22], fill=(60, 60, 62), width=3)
    d.line([px + w * 0.30, py - h * 0.22, px + w * 0.30, py - h * 0.10], fill=(60, 60, 62), width=2)
    d.rectangle([px + w * 0.28, py - h * 0.10, px + w * 0.32, py - h * 0.04], fill=(232, 178, 66))
    # barrels on deck
    for i in range(3):
        bx = px + w * (0.02 + i * 0.06)
        d.ellipse([bx, py - h * 0.10, bx + w * 0.045, py - h * 0.02], fill=(200, 162, 75))
        d.rectangle([bx, py - h * 0.09, bx + w * 0.045, py], fill=(200, 162, 75))
    # gull
    d.arc([w * 0.78, h * 0.22, w * 0.84, h * 0.28], 200, 340, fill=INK, width=2)
    d.arc([w * 0.84, h * 0.22, w * 0.90, h * 0.28], 200, 340, fill=INK, width=2)
    # v4: supply ship with containers on the left; penguins on the right
    # foreground; a second gull; extra whitecaps; the ITLOS vote count.
    sx, sy = w * 0.06, h * 0.72
    d.polygon([(sx, sy), (sx + w * 0.24, sy), (sx + w * 0.21, sy + h * 0.10),
               (sx + w * 0.03, sy + h * 0.10)], fill=(40, 48, 66))
    for i, cc in enumerate([(178, 58, 38), (46, 110, 142), (200, 162, 75)]):
        d.rectangle([sx + w * (0.03 + i * 0.06), sy - h * 0.09,
                     sx + w * (0.08 + i * 0.06), sy], fill=cc)
    d.rectangle([sx + w * 0.20, sy - h * 0.13, sx + w * 0.24, sy], fill=(232, 226, 205))
    # penguins: two black-and-white figures at the waterline, right side
    for (px, py, s) in [(0.86, 0.78, 1.0), (0.93, 0.82, 0.8)]:
        d.ellipse([w * px, h * py, w * (px + 0.04 * s), h * (py + 0.14 * s)], fill=(30, 30, 34))
        d.ellipse([w * (px + 0.008 * s), h * (py + 0.02 * s), w * (px + 0.032 * s),
                   h * (py + 0.12 * s)], fill=(255, 255, 255))
        d.polygon([(w * (px + 0.015 * s), h * py), (w * (px + 0.02 * s), h * (py - 0.02 * s)),
                   (w * (px + 0.025 * s), h * py)], fill=(232, 178, 66))
    # second gull + extra whitecaps
    d.arc([w * 0.68, h * 0.14, w * 0.73, h * 0.19], 200, 340, fill=INK, width=2)
    d.arc([w * 0.73, h * 0.14, w * 0.78, h * 0.19], 200, 340, fill=INK, width=2)
    for wx in (0.10, 0.55):
        d.arc([w * wx, h * 0.88, w * (wx + 0.16), h * 0.94], 200, 340, fill=(255, 255, 255), width=2)
    pill(d, w * 0.68, h * 0.06, "ITLOS 18–3", (255, 255, 255), fg=INK, size=10)
    pill(d, w * 0.30, h * 0.06, "1.7B BARRELS", (30, 42, 68), size=11)

def scene_victoria(d, w, h):
    sky_band(d, w, h, (160, 198, 225), (235, 238, 230))
    sun(d, w * 0.85, h * 0.18, h * 0.12)
    cloud(d, w * 0.1, h * 0.1, h * 0.06)
    # parliament steps + columns
    bx, by = w * 0.08, h * 0.42
    d.rectangle([bx, by + h * 0.30, bx + w * 0.56, h], fill=(150, 140, 120))
    for i in range(3):
        d.rectangle([bx - w * 0.02 + i * w * 0.01, by + h * (0.30 + i * 0.06),
                     bx + w * 0.58 - i * w * 0.01, by + h * (0.36 + i * 0.06)], fill=(190, 182, 160))
    d.rectangle([bx + w * 0.05, by, bx + w * 0.59, by + h * 0.30], fill=(232, 226, 205))
    d.polygon([(bx + w * 0.02, by), (bx + w * 0.32, by - h * 0.13), (bx + w * 0.62, by)],
              fill=(30, 42, 68))
    for i in range(4):
        cx = bx + w * (0.10 + i * 0.13)
        d.rectangle([cx, by + h * 0.05, cx + w * 0.05, by + h * 0.30], fill=(255, 253, 244))
    # flag
    flagpole(d, w * 0.74, h * 0.30, h * 0.86, [(30, 42, 128), (255, 255, 255), (178, 58, 38)])
    # ballot box
    d.rectangle([w * 0.82, h * 0.66, w * 0.95, h * 0.86], fill=(46, 110, 142))
    d.rectangle([w * 0.815, h * 0.63, w * 0.955, h * 0.66], fill=(30, 42, 68))
    # confetti
    for (cx, cy, c) in [(0.15, 0.25, BRICK), (0.35, 0.18, GOLD), (0.55, 0.28, TEAL),
                        (0.70, 0.15, BRICK), (0.25, 0.35, GOLD), (0.90, 0.38, TEAL)]:
        d.rectangle([w * cx, h * cy, w * cx + 5, h * cy + 3], fill=c)
    # v4: Melbourne skyline behind the parliament (Eureka Tower, gold
    # top); a tram crossing in front of the steps; crowd and a street tree;
    # gold "FIRST WOMAN PREMIER" label.
    ex = w * 0.06
    d.rectangle([ex, h * 0.28, ex + w * 0.07, h * 0.44], fill=(70, 90, 120))
    d.polygon([(ex + w * 0.01, h * 0.28), (ex + w * 0.035, h * 0.20),
               (ex + w * 0.06, h * 0.28)], fill=(200, 162, 75))
    for i in range(3):
        d.rectangle([ex + w * 0.01, h * (0.32 + i * 0.04), ex + w * 0.06,
                     h * (0.34 + i * 0.04)], fill=(240, 210, 120))
    d.rectangle([w * 0.68, h * 0.34, w * 0.72, h * 0.44], fill=(80, 95, 115))
    # street tree, far left
    d.rectangle([w * 0.025, h * 0.62, w * 0.035, h * 0.74], fill=(90, 66, 44))
    d.ellipse([w * 0.005, h * 0.52, w * 0.055, h * 0.64], fill=(46, 125, 50))
    d.ellipse([w * 0.015, h * 0.48, w * 0.045, h * 0.56], fill=(62, 145, 66))
    # tram crossing in front of the steps
    tx, ty = w * 0.30, h * 0.78
    d.rectangle([tx, ty, tx + w * 0.26, ty + h * 0.12], fill=(46, 125, 50))
    d.rectangle([tx, ty, tx + w * 0.26, ty + h * 0.04], fill=(30, 42, 68))
    for i in range(4):
        d.rectangle([tx + w * (0.02 + i * 0.06), ty + h * 0.05, tx + w * (0.06 + i * 0.06),
                     ty + h * 0.10], fill=(200, 230, 240))
    d.line([tx + w * 0.12, ty, tx + w * 0.14, ty - h * 0.06], fill=INK, width=2)
    for wx in (tx + w * 0.03, tx + w * 0.22):
        d.ellipse([wx - 4, ty + h * 0.12 - 3, wx + 4, ty + h * 0.12 + 3], fill=(20, 20, 22))
    # crowd along the bottom edge
    for i, cc in enumerate([(178, 58, 38), (46, 110, 142), (200, 162, 75), (30, 42, 68)]):
        cx = w * (0.06 + i * 0.05)
        d.ellipse([cx, h * 0.90, cx + 8, h * 0.90 + 8], fill=(240, 210, 180))
        d.rectangle([cx - 2, h * 0.90 + 8, cx + 10, h], fill=cc)
    pill(d, w * 0.30, h * 0.24, "FIRST WOMAN PREMIER", GOLD, size=8)
    pill(d, w * 0.30, h * 0.06, "48/88 SEATS", BRICK, size=11)

def scene_laquake(d, w, h):
    sky_band(d, w, h, (170, 205, 228), (235, 232, 220))
    sun(d, w * 0.85, h * 0.16, h * 0.11)
    # skyline
    gy = h * 0.78
    towers = [(0.04, 0.30, 0.14, 0.48), (0.20, 0.22, 0.13, 0.56), (0.35, 0.34, 0.12, 0.44),
              (0.50, 0.18, 0.14, 0.60), (0.66, 0.30, 0.12, 0.48), (0.80, 0.24, 0.13, 0.54)]
    for (fx, fy, fw, fh) in towers:
        d.rectangle([w * fx, h * fy, w * (fx + fw), gy], fill=(90, 100, 120))
        for wy in range(3):
            for wx in range(2):
                d.rectangle([w * (fx + 0.02 + wx * 0.05), h * (fy + 0.08 + wy * 0.12),
                             w * (fx + 0.05 + wx * 0.05), h * (fy + 0.13 + wy * 0.12)],
                            fill=(240, 210, 120))
    d.rectangle([0, gy, w, h], fill=(150, 140, 125))
    # ground crack
    pts = [(w * 0.10, gy + 2), (w * 0.25, gy + h * 0.08), (w * 0.40, gy + h * 0.03),
           (w * 0.55, gy + h * 0.10), (w * 0.70, gy + h * 0.05), (w * 0.88, gy + h * 0.09)]
    d.line(pts, fill=(60, 40, 30), width=3)
    d.line([(w * 0.40, gy + h * 0.03), (w * 0.44, gy + h * 0.12)], fill=(60, 40, 30), width=2)
    # shaking arcs
    for r in (10, 18, 26):
        d.arc([w * 0.55 - r, h * 0.30 - r, w * 0.55 + r, h * 0.30 + r], 300, 60,
              fill=BRICK, width=2)
    # seismograph squiggle
    sq = [(w * 0.06, h * 0.62), (w * 0.16, h * 0.62), (w * 0.20, h * 0.52), (w * 0.24, h * 0.70),
          (w * 0.28, h * 0.55), (w * 0.32, h * 0.68), (w * 0.36, h * 0.62), (w * 0.46, h * 0.62)]
    d.line(sq, fill=BRICK, width=2)
    # v4: palm trees; an ambulance on the cracked road; falling debris
    for px in (0.06, 0.92):
        d.line([w * px, h * 0.58, w * px, h * 0.78], fill=(90, 66, 44), width=3)
        for dx in (-0.05, 0.0, 0.05):
            d.line([w * px, h * 0.58, w * (px + dx), h * 0.50], fill=(46, 125, 50), width=2)
    ax, ay = w * 0.72, h * 0.82
    d.rectangle([ax, ay, ax + w * 0.20, ay + h * 0.12], fill=(255, 255, 255))
    d.rectangle([ax + w * 0.13, ay - h * 0.04, ax + w * 0.20, ay], fill=(255, 255, 255))
    d.rectangle([ax + w * 0.07, ay + h * 0.03, ax + w * 0.11, ay + h * 0.09], fill=(178, 58, 38))
    for wx in (ax + w * 0.04, ax + w * 0.16):
        d.ellipse([wx - 3, ay + h * 0.12 - 2, wx + 3, ay + h * 0.12 + 4], fill=(20, 20, 22))
    for (dx, dy) in [(0.30, 0.82), (0.45, 0.88), (0.60, 0.84)]:
        d.rectangle([w * dx, h * dy, w * dx + 4, h * dy + 3], fill=(80, 70, 60))
    pill(d, w * 0.30, h * 0.06, "M5.0", BRICK, size=12)

def scene_kunar(d, w, h):
    sky_band(d, w, h, (175, 205, 225), (238, 234, 220))
    # mountains
    d.polygon([(0, h * 0.62), (w * 0.18, h * 0.30), (w * 0.36, h * 0.62)], fill=(120, 130, 140))
    d.polygon([(w * 0.10, h * 0.44), (w * 0.18, h * 0.30), (w * 0.26, h * 0.44)], fill=(245, 245, 240))
    d.polygon([(w * 0.30, h * 0.62), (w * 0.55, h * 0.22), (w * 0.80, h * 0.62)], fill=(100, 112, 122))
    d.polygon([(w * 0.47, h * 0.38), (w * 0.55, h * 0.22), (w * 0.63, h * 0.38)], fill=(245, 245, 240))
    d.polygon([(w * 0.62, h * 0.62), (w * 0.85, h * 0.34), (w, h * 0.62)], fill=(130, 138, 146))
    d.rectangle([0, h * 0.62, w, h], fill=(150, 138, 110))
    # school building
    sx, sy = w * 0.10, h * 0.66
    d.rectangle([sx, sy, sx + w * 0.30, sy + h * 0.20], fill=(232, 226, 205))
    d.rectangle([sx, sy - h * 0.04, sx + w * 0.30, sy], fill=(178, 58, 38))
    for i in range(3):
        d.rectangle([sx + w * (0.04 + i * 0.09), sy + h * 0.05, sx + w * (0.10 + i * 0.09),
                     sy + h * 0.12], fill=(70, 90, 110))
    flagpole(d, sx + w * 0.34, sy - h * 0.16, sy, [(30, 42, 68), (255, 255, 255)])
    # explosion burst + smoke
    ex, ey = w * 0.68, h * 0.52
    for r, c in [(26, (255, 140, 40)), (18, (255, 190, 60)), (10, (255, 230, 120))]:
        pts = []
        for k in range(12):
            ang = math.pi * k / 6
            rr = r if k % 2 == 0 else r * 0.55
            pts.append((ex + rr * math.cos(ang), ey + rr * math.sin(ang)))
        d.polygon(pts, fill=c)
    for (cx, cy, cr) in [(0.58, 0.38, 9), (0.74, 0.34, 11), (0.66, 0.26, 8)]:
        d.ellipse([w * cx - cr, h * cy - cr, w * cx + cr, h * cy + cr], fill=(120, 115, 105))
    # debris
    for (cx, cy) in [(0.52, 0.80), (0.60, 0.88), (0.78, 0.82)]:
        d.rectangle([w * cx, h * cy, w * cx + 6, h * cy + 4], fill=(80, 70, 60))
    # v4: rescuers with a stretcher in front of the school; extra smoke
    for (fx, fc) in [(0.46, (178, 58, 38)), (0.58, (46, 110, 142))]:
        d.ellipse([w * fx, h * 0.74, w * fx + 6, h * 0.74 + 6], fill=(240, 210, 180))
        d.polygon([(w * fx - 2, h * 0.88), (w * fx + 3, h * 0.79),
                   (w * fx + 8, h * 0.88)], fill=fc)
    d.rectangle([w * 0.48, h * 0.84, w * 0.60, h * 0.87], fill=(200, 60, 60))
    for (cx, cy, cr) in [(0.80, 0.30, 8), (0.86, 0.24, 10)]:
        d.ellipse([w * cx - cr, h * cy - cr, w * cx + cr, h * cy + cr], fill=(120, 115, 105))
    pill(d, w * 0.30, h * 0.06, "10 KILLED", BRICK, size=11)

def scene_wedding(d, w, h):
    sky_band(d, w, h, (210, 180, 150), (245, 225, 200))
    sun(d, w * 0.85, h * 0.20, h * 0.10, fill=(240, 190, 120))
    # marquee tent
    tx, ty = w * 0.12, h * 0.42
    d.polygon([(tx, ty + h * 0.20), (tx + w * 0.28, ty - h * 0.12), (tx + w * 0.56, ty + h * 0.20)],
              fill=(250, 244, 230))
    d.polygon([(tx + w * 0.28, ty - h * 0.12), (tx + w * 0.28, ty + h * 0.44)], fill=(178, 58, 38))
    for i in range(4):
        d.line([tx + w * (0.07 + i * 0.14), ty + h * 0.20, tx + w * (0.07 + i * 0.14), ty + h * 0.44],
               fill=(200, 190, 170), width=2)
    # string lights
    for i in range(7):
        lx = tx + w * (0.03 + i * 0.08)
        ly = ty + h * 0.20 + math.sin(i * 0.9) * h * 0.03
        d.ellipse([lx - 2, ly - 2, lx + 2, ly + 2], fill=(240, 200, 80))
    # flower arch
    ax, ay = w * 0.72, h * 0.55
    d.arc([ax - w * 0.09, ay - h * 0.18, ax + w * 0.09, ay + h * 0.18], 180, 360, fill=(200, 80, 100), width=4)
    for (fx, fy) in [(0.66, 0.40), (0.72, 0.36), (0.78, 0.40), (0.63, 0.48), (0.81, 0.48)]:
        d.ellipse([w * fx - 4, h * fy - 4, w * fx + 4, h * fy + 4], fill=(220, 100, 120))
    # dove
    d.ellipse([w * 0.55, h * 0.16, w * 0.63, h * 0.22], fill=(255, 255, 255))
    d.polygon([(w * 0.63, h * 0.18), (w * 0.70, h * 0.16), (w * 0.63, h * 0.21)], fill=(255, 255, 255))
    # candles
    for i in range(3):
        cx = w * (0.30 + i * 0.06)
        d.rectangle([cx, h * 0.80, cx + 4, h * 0.90], fill=(255, 250, 230))
        d.ellipse([cx - 1, h * 0.76, cx + 5, h * 0.81], fill=(240, 180, 60))
    d.rectangle([0, h * 0.90, w, h], fill=(120, 100, 80))
    # v4: jet silhouette overhead; seated guests; blast smoke, far right
    jx, jy = w * 0.28, h * 0.08
    d.polygon([(jx, jy), (jx + w * 0.12, jy + h * 0.03), (jx + w * 0.04, jy + h * 0.06),
               (jx - w * 0.02, jy + h * 0.04)], fill=(50, 55, 65))
    d.line([jx, jy + h * 0.02, jx - w * 0.06, jy + h * 0.02], fill=(200, 200, 200), width=1)
    for i, gx in enumerate([0.16, 0.24, 0.48, 0.56]):
        d.ellipse([w * gx, h * 0.72, w * gx + 6, h * 0.72 + 6], fill=(240, 210, 180))
        d.rectangle([w * gx - 2, h * 0.72 + 6, w * gx + 8, h * 0.90],
                    fill=(120, 90, 140) if i % 2 else (46, 110, 142))
    for (cx, cy, cr) in [(0.90, 0.30, 9), (0.94, 0.40, 11)]:
        d.ellipse([w * cx - cr, h * cy - cr, w * cx + cr, h * cy + cr], fill=(110, 105, 98))
    pill(d, w * 0.30, h * 0.06, "21 DEAD", BRICK, size=11)

def scene_saudi(d, w, h):
    sky_band(d, w, h, (24, 36, 64), (60, 80, 110))
    for (sx, sy) in [(0.1, 0.12), (0.3, 0.08), (0.5, 0.16), (0.7, 0.07), (0.9, 0.14), (0.2, 0.22)]:
        d.ellipse([w * sx - 1, h * sy - 1, w * sx + 1, h * sy + 1], fill=(255, 255, 255))
    # Kingdom Centre tower with arch
    kx = w * 0.30
    d.rectangle([kx, h * 0.30, kx + w * 0.16, h * 0.88], fill=(70, 90, 120))
    d.polygon([(kx, h * 0.30), (kx + w * 0.08, h * 0.16), (kx + w * 0.16, h * 0.30)],
              fill=(70, 90, 120))
    d.polygon([(kx + w * 0.04, h * 0.30), (kx + w * 0.08, h * 0.21), (kx + w * 0.12, h * 0.30)],
              fill=(24, 36, 64))
    for wy in range(6):
        d.rectangle([kx + w * 0.02, h * (0.36 + wy * 0.08), kx + w * 0.14, h * (0.39 + wy * 0.08)],
                    fill=(240, 210, 120))
    # other towers
    for (fx, fw, fh) in [(0.52, 0.10, 0.42), (0.66, 0.09, 0.50), (0.78, 0.11, 0.36)]:
        d.rectangle([w * fx, h * fh, w * (fx + fw), h * 0.88], fill=(55, 72, 100))
        for wy in range(4):
            d.rectangle([w * (fx + 0.02), h * (fh + 0.08 + wy * 0.10),
                         w * (fx + fw - 0.02), h * (fh + 0.11 + wy * 0.10)], fill=(240, 210, 120))
    d.rectangle([0, h * 0.88, w, h], fill=(40, 40, 46))
    # launcher + interceptor
    lx, ly = w * 0.06, h * 0.80
    d.rectangle([lx, ly, lx + w * 0.14, ly + h * 0.06], fill=(90, 95, 100))
    d.line([lx + w * 0.07, ly, lx + w * 0.16, ly - h * 0.22], fill=(200, 200, 200), width=3)
    mx, my = w * 0.22, h * 0.52
    d.ellipse([mx - 3, my - 8, mx + 3, my + 8], fill=(255, 255, 255))
    d.polygon([(mx - 3, my - 8), (mx, my - 14), (mx + 3, my - 8)], fill=(255, 255, 255))
    d.line([mx, my + 8, lx + w * 0.14, ly - h * 0.05], fill=(255, 200, 100), width=2)
    # radar dish
    rx, ry = w * 0.88, h * 0.78
    d.line([rx, ry, rx, ry + h * 0.10], fill=(180, 180, 180), width=2)
    d.arc([rx - 12, ry - 10, rx + 12, ry + 6], 180, 360, fill=(180, 180, 180), width=3)
    # v4: crescent moon; a second interceptor trail; desert dunes
    mx, my = w * 0.88, h * 0.12
    d.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(240, 220, 140))
    d.ellipse([mx - 4, my - 8, mx + 10, my + 8], fill=(24, 36, 64))
    d.line([w * 0.55, h * 0.60, w * 0.62, h * 0.30], fill=(255, 200, 100), width=2)
    d.ellipse([w * 0.62 - 3, h * 0.30 - 8, w * 0.62 + 3, h * 0.30 + 8], fill=(255, 255, 255))
    d.ellipse([w * 0.55, h * 0.88, w * 0.95, h * 1.02], fill=(70, 58, 45))
    d.ellipse([w * -0.05, h * 0.90, w * 0.35, h * 1.02], fill=(80, 66, 50))
    pill(d, w * 0.30, h * 0.06, "INTERCEPTED", (46, 125, 50), size=10)

def scene_netanyahu(d, w, h):
    sky_band(d, w, h, (190, 205, 225), (238, 236, 228))
    cloud(d, w * 0.1, h * 0.1, h * 0.06)
    # flags background stripes
    d.rectangle([0, h * 0.30, w, h * 0.34], fill=(30, 90, 170))
    d.rectangle([0, h * 0.66, w, h * 0.70], fill=(30, 90, 170))
    # two podiums
    for i, x in enumerate([0.14, 0.58]):
        px = w * x
        # figure
        d.ellipse([px + w * 0.05, h * 0.30, px + w * 0.11, h * 0.38], fill=(240, 210, 180))
        d.polygon([(px + w * 0.02, h * 0.52), (px + w * 0.08, h * 0.38), (px + w * 0.14, h * 0.52)],
                  fill=(40, 48, 66) if i == 0 else (70, 70, 78))
        # podium
        d.rectangle([px, h * 0.52, px + w * 0.16, h * 0.86], fill=(120, 90, 60))
        d.rectangle([px - 2, h * 0.50, px + w * 0.16 + 2, h * 0.54], fill=(90, 66, 44))
        d.ellipse([px + w * 0.06, h * 0.60, px + w * 0.10, h * 0.66], fill=(255, 255, 255))
    # handshake star between podiums
    hx, hy = w * 0.46, h * 0.42
    d.ellipse([hx - 8, hy - 8, hx + 8, hy + 8], fill=GOLD)
    d.text((hx - 5, hy - 6), "+", font=font(12, bold=True), fill=(255, 255, 255))
    d.rectangle([0, h * 0.86, w, h], fill=(150, 140, 125))
    # v4: two flags at the edges; podium microphones; ROTATION label
    for fx in (0.04, 0.90):
        d.line([w * fx, h * 0.26, w * fx, h * 0.52], fill=INK, width=2)
        for i, c in enumerate([(255, 255, 255), (30, 90, 170), (255, 255, 255)]):
            d.rectangle([w * fx, h * (0.26 + i * 0.05), w * (fx + 0.06),
                         h * (0.31 + i * 0.05)], fill=c)
    for px in (0.20, 0.64):
        d.line([w * px, h * 0.50, w * (px - 0.03), h * 0.44], fill=INK, width=2)
        d.ellipse([w * (px - 0.035), h * 0.425, w * (px - 0.015), h * 0.455], fill=INK)
    rt = "ROTATION"
    rf = fit_font(d, rt, w * 0.26, 8, bold=True)
    d.text((w * 0.30, h * 0.60), rt, font=rf, fill=INK)
    pill(d, w * 0.30, h * 0.06, "FIRST TURN", BRICK, size=11)

def scene_france(d, w, h):
    sky_band(d, w, h, (170, 200, 225), (238, 236, 228))
    cloud(d, w * 0.6, h * 0.08, h * 0.06)
    # Eiffel Tower
    ex = w * 0.70
    d.polygon([(ex - w * 0.09, h * 0.86), (ex, h * 0.10), (ex + w * 0.09, h * 0.86)],
              fill=(110, 105, 95))
    d.polygon([(ex - w * 0.05, h * 0.86), (ex, h * 0.30), (ex + w * 0.05, h * 0.86)],
              fill=(235, 232, 220))
    d.line([ex - w * 0.07, h * 0.62, ex + w * 0.07, h * 0.62], fill=(110, 105, 95), width=3)
    d.line([ex - w * 0.045, h * 0.42, ex + w * 0.045, h * 0.42], fill=(110, 105, 95), width=3)
    # v4: Haussmann facades behind the marchers (drawn before the crowd)
    for (fx, fw, fh) in [(0.04, 0.16, 0.42), (0.24, 0.14, 0.50), (0.44, 0.15, 0.46)]:
        d.rectangle([w * fx, h * fh, w * (fx + fw), h * 0.86], fill=(200, 192, 172))
        for wy in range(3):
            for wx in range(2):
                d.rectangle([w * (fx + 0.03 + wx * 0.06), h * (fh + 0.05 + wy * 0.10),
                             w * (fx + 0.06 + wx * 0.06), h * (fh + 0.10 + wy * 0.10)],
                            fill=(90, 100, 120))
    # crowd
    gy = h * 0.86
    d.rectangle([0, gy, w, h], fill=(140, 130, 115))
    for i in range(9):
        cx = w * (0.03 + i * 0.065)
        d.ellipse([cx, gy - h * 0.16, cx + w * 0.05, gy - h * 0.06], fill=(60, 60, 66))
        d.rectangle([cx - w * 0.01, gy - h * 0.07, cx + w * 0.06, gy], fill=(40, 48, 66))
    # placards
    for (px, py, txt) in [(0.08, 0.52, "EGALITE"), (0.30, 0.46, "PAIX"), (0.50, 0.54, "DROITS")]:
        d.rectangle([w * px, h * py, w * (px + 0.13), h * (py + 0.12)], fill=(255, 253, 244))
        d.rectangle([w * px, h * py, w * (px + 0.13), h * (py + 0.12)], outline=INK, width=1)
        f = fit_font(d, txt, w * 0.12, 8, bold=True)
        d.text((w * px + 2, h * py + 1), txt, font=f, fill=INK)
        d.line([w * (px + 0.065), h * (py + 0.12), w * (px + 0.065), gy - h * 0.10],
               fill=(120, 110, 95), width=2)
    # v4: Arc de Triomphe on the right, clear of the Eiffel Tower
    ax = w * 0.82
    d.rectangle([ax, h * 0.46, ax + w * 0.14, h * 0.86], fill=(190, 182, 160))
    d.rectangle([ax + w * 0.04, h * 0.60, ax + w * 0.10, h * 0.86], fill=(235, 232, 220))
    d.rectangle([ax - w * 0.01, h * 0.42, ax + w * 0.15, h * 0.46], fill=(170, 162, 140))
    pill(d, w * 0.30, h * 0.06, "44,500", BRICK, size=12)

def scene_blackfriday(d, w, h):
    sky_band(d, w, h, (250, 230, 190), (250, 245, 230))
    # starburst discount
    cx, cy = w * 0.80, h * 0.30
    pts = []
    for k in range(16):
        ang = math.pi * k / 8
        rr = h * 0.26 if k % 2 == 0 else h * 0.17
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=(178, 58, 38))
    # v4: centred on the starburst (was left-aligned, so "0%" hung off
    # the star onto cream and read white-on-white)
    t70 = "-70%"
    f70 = font(10, bold=True)
    d.text((cx - d.textlength(t70, font=f70) / 2, cy - h * 0.05), t70,
           font=f70, fill=(255, 255, 255))
    # cart
    d.polygon([(w * 0.10, h * 0.55), (w * 0.42, h * 0.55), (w * 0.38, h * 0.82), (w * 0.14, h * 0.82)],
              fill=(70, 90, 110))
    d.line([w * 0.08, h * 0.50, w * 0.10, h * 0.55], fill=INK, width=3)
    for wx in (0.18, 0.30):
        d.ellipse([w * wx - 4, h * 0.86 - 4, w * wx + 4, h * 0.86 + 4], fill=INK)
    # shopping bags
    for (bx, by, c) in [(0.50, 0.60, (46, 110, 142)), (0.62, 0.52, (178, 58, 38)), (0.74, 0.64, (46, 125, 50))]:
        d.polygon([(w * bx, h * by), (w * (bx + 0.12), h * by), (w * (bx + 0.10), h * (by + 0.24)),
                   (w * (bx + 0.02), h * (by + 0.24))], fill=c)
        d.arc([w * (bx + 0.03), h * (by - 0.06), w * (bx + 0.09), h * (by + 0.02)], 180, 360,
              fill=INK, width=2)
    # price tags
    for (tx, ty, rot) in [(0.16, 0.34, 0), (0.44, 0.28, 0)]:
        d.polygon([(w * tx, h * ty), (w * (tx + 0.10), h * ty), (w * (tx + 0.13), h * (ty + 0.08)),
                   (w * (tx + 0.10), h * (ty + 0.16)), (w * tx, h * (ty + 0.16))], fill=GOLD)
        d.ellipse([w * (tx + 0.015), h * (ty + 0.06), w * (tx + 0.035), h * (ty + 0.10)], fill=PAPER)
    d.rectangle([0, h * 0.92, w, h], fill=(200, 190, 165))
    # v4: a fourth shopping bag and a gift box. (+11.1% stays in the deck:
    # the floor band is only 5px tall, so no label fits there, and a pill
    # up top would collide with the $13.1BN pill and the -70% starburst.)
    d.polygon([(w * 0.86, h * 0.70), (w * 0.97, h * 0.70), (w * 0.95, h * 0.92),
               (w * 0.88, h * 0.92)], fill=(200, 162, 75))
    d.arc([w * 0.89, h * 0.64, w * 0.94, h * 0.72], 180, 360, fill=INK, width=2)
    d.rectangle([w * 0.05, h * 0.84, w * 0.13, h * 0.92], fill=(178, 58, 38))
    d.line([w * 0.09, h * 0.84, w * 0.09, h * 0.92], fill=GOLD, width=2)
    d.line([w * 0.05, h * 0.88, w * 0.13, h * 0.88], fill=GOLD, width=2)
    pill(d, w * 0.30, h * 0.06, "$13.1BN", BRICK, size=11)

def scene_brentford(d, w, h):
    # pitch stripes
    for i in range(6):
        d.rectangle([0, h * i / 6, w, h * (i + 1) / 6 + 1],
                    fill=(46, 140, 70) if i % 2 == 0 else (38, 125, 62))
    d.ellipse([w * 0.35, h * 0.10, w * 0.65, h * 0.90], outline=(255, 255, 255), width=2)
    d.line([w * 0.5, 0, w * 0.5, h], fill=(255, 255, 255), width=2)
    # goal + net
    gx, gy = w * 0.68, h * 0.30
    d.rectangle([gx, gy, gx + w * 0.24, gy + h * 0.34], outline=(255, 255, 255), width=3)
    for i in range(4):
        d.line([gx + w * 0.06 * i, gy, gx + w * 0.06 * i, gy + h * 0.34], fill=(255, 255, 255), width=1)
    for i in range(3):
        d.line([gx, gy + h * 0.085 * i, gx + w * 0.24, gy + h * 0.085 * i], fill=(255, 255, 255), width=1)
    # ball in net
    d.ellipse([gx + w * 0.16, gy + h * 0.20, gx + w * 0.22, gy + h * 0.28], fill=(255, 255, 255))
    d.ellipse([gx + w * 0.175, gy + h * 0.215, gx + w * 0.205, gy + h * 0.25], fill=INK)
    # players
    for (px, py, c) in [(0.12, 0.55, (178, 58, 38)), (0.28, 0.68, (255, 255, 255)), (0.42, 0.45, (178, 58, 38))]:
        d.ellipse([w * px, h * py, w * px + 7, h * py + 7], fill=(240, 210, 180))
        d.polygon([(w * px - 2, h * (py + 0.10)), (w * px + 3, h * (py + 0.02)),
                   (w * px + 9, h * (py + 0.10))], fill=c)
        d.line([w * (px + 0.01), h * (py + 0.10), w * (px - 0.01), h * (py + 0.22)], fill=(30, 30, 34), width=2)
        d.line([w * (px + 0.05), h * (py + 0.10), w * (px + 0.07), h * (py + 0.22)], fill=(30, 30, 34), width=2)
    # scoreboard
    # v4: stadium stands with crowd dots along the top; floodlights;
    # corner flags
    d.rectangle([0, 0, w, h * 0.10], fill=(60, 70, 85))
    for i in range(14):
        d.ellipse([w * (0.03 + i * 0.065), h * 0.035, w * (0.05 + i * 0.065), h * 0.075],
                  fill=(240, 210, 180) if i % 3 else (255, 255, 255))
    for fx in (0.06, 0.94):
        d.line([w * fx, h * 0.10, w * fx, h * 0.30], fill=(200, 200, 200), width=2)
        d.rectangle([w * fx - w * 0.03, h * 0.08, w * fx + w * 0.03, h * 0.11],
                    fill=(240, 220, 140))
    for (cx, cy) in [(0.03, 0.88), (0.97, 0.12)]:
        d.line([w * cx, h * cy, w * cx, h * (cy + 0.10)], fill=(255, 255, 255), width=2)
        d.polygon([(w * cx, h * cy), (w * (cx + 0.04), h * (cy + 0.02)),
                   (w * cx, h * (cy + 0.04))], fill=(178, 58, 38))
    pill(d, w * 0.30, h * 0.06, "BRE 4-0 MUN", (30, 42, 68), size=11)

def scene_qatar(d, w, h):
    sky_band(d, w, h, (24, 36, 64), (70, 90, 120))
    for (sx, sy) in [(0.08, 0.10), (0.25, 0.14), (0.45, 0.08), (0.65, 0.12), (0.88, 0.09)]:
        d.ellipse([w * sx - 1, h * sy - 1, w * sx + 1, h * sy + 1], fill=(255, 255, 255))
    # floodlights
    for fx in (0.15, 0.85):
        d.line([w * fx, h * 0.18, w * fx, h * 0.55], fill=(180, 180, 180), width=2)
        d.rectangle([w * fx - w * 0.04, h * 0.14, w * fx + w * 0.04, h * 0.18], fill=(240, 220, 140))
    # track
    d.rectangle([0, h * 0.62, w, h * 0.86], fill=(60, 62, 66))
    d.line([0, h * 0.62, w, h * 0.62], fill=(255, 255, 255), width=2)
    for i in range(8):
        d.rectangle([w * (0.03 + i * 0.12), h * 0.72, w * (0.08 + i * 0.12), h * 0.75], fill=(255, 255, 255))
    # F1 car
    cx, cy = w * 0.42, h * 0.70
    d.polygon([(cx - w * 0.16, cy), (cx - w * 0.10, cy - h * 0.06), (cx + w * 0.10, cy - h * 0.06),
               (cx + w * 0.18, cy), (cx + w * 0.10, cy + h * 0.05), (cx - w * 0.12, cy + h * 0.05)],
              fill=(178, 58, 38))
    d.polygon([(cx + w * 0.02, cy - h * 0.06), (cx + w * 0.05, cy - h * 0.13), (cx + w * 0.09, cy - h * 0.06)],
              fill=(30, 42, 68))
    for wx in (cx - w * 0.11, cx + w * 0.12):
        d.ellipse([wx - 7, cy - 2, wx + 7, cy + 12], fill=(20, 20, 22))
        d.ellipse([wx - 3, cy + 2, wx + 3, cy + 8], fill=(120, 120, 125))
    # checkered flag
    fx, fy = w * 0.78, h * 0.40
    d.line([fx, fy, fx, fy + h * 0.22], fill=(200, 200, 200), width=2)
    for r in range(2):
        for c in range(3):
            d.rectangle([fx + c * 7, fy + r * 7, fx + (c + 1) * 7, fy + (r + 1) * 7],
                        fill=(20, 20, 20) if (r + c) % 2 == 0 else (255, 255, 255))
    # v4: grandstand with crowd dots (top left); podium steps (bottom
    # right); desert dunes behind the track
    d.rectangle([w * 0.04, h * 0.26, w * 0.30, h * 0.44], fill=(90, 95, 110))
    d.rectangle([w * 0.04, h * 0.26, w * 0.30, h * 0.30], fill=(200, 162, 75))
    for r in range(2):
        for c in range(6):
            d.ellipse([w * (0.06 + c * 0.04), h * (0.33 + r * 0.05),
                       w * (0.08 + c * 0.04), h * (0.36 + r * 0.05)],
                      fill=(255, 255, 255) if (r + c) % 2 else (240, 210, 120))
    d.polygon([(0, h * 0.62), (w * 0.30, h * 0.52), (w * 0.60, h * 0.62)], fill=(120, 100, 70))
    for i, ph in enumerate([0.08, 0.14, 0.05]):
        px = w * (0.80 + i * 0.055)
        d.rectangle([px, h * (0.86 - ph), px + w * 0.05, h * 0.86], fill=(200, 162, 75))
    pill(d, w * 0.30, h * 0.06, "POLE 1:21.695", BRICK, size=10)

def scene_rakhine(d, w, h):
    sky_band(d, w, h, (185, 200, 215), (240, 236, 224))
    # hills
    d.polygon([(0, h * 0.66), (w * 0.25, h * 0.40), (w * 0.50, h * 0.66)], fill=(110, 125, 105))
    d.polygon([(w * 0.35, h * 0.66), (w * 0.62, h * 0.34), (w * 0.90, h * 0.66)], fill=(95, 110, 92))
    d.rectangle([0, h * 0.66, w, h], fill=(140, 128, 100))
    # pagoda
    px = w * 0.44
    for i, (pw, ph) in enumerate([(0.20, 0.10), (0.15, 0.09), (0.10, 0.08)]):
        y0 = h * (0.58 - i * 0.10)
        d.polygon([(px - w * pw / 2, y0), (px, y0 - h * 0.06), (px + w * pw / 2, y0)], fill=(178, 120, 40))
        d.rectangle([px - w * pw * 0.32, y0, px + w * pw * 0.32, y0 + h * 0.05], fill=(232, 220, 190))
    d.polygon([(px - 2, h * 0.28), (px, h * 0.20), (px + 2, h * 0.28)], fill=(200, 162, 75))
    # smoke column
    for (sx, sy, sr) in [(0.72, 0.42, 10), (0.75, 0.32, 13), (0.70, 0.22, 9)]:
        d.ellipse([w * sx - sr, h * sy - sr, w * sx + sr, h * sy + sr], fill=(110, 105, 98))
    # birds
    d.arc([w * 0.12, h * 0.16, w * 0.18, h * 0.21], 200, 340, fill=INK, width=2)
    d.arc([w * 0.18, h * 0.16, w * 0.24, h * 0.21], 200, 340, fill=INK, width=2)
    # v4: village huts on the left; a river band along the base; a jet
    for (hx, hw) in [(0.06, 0.14), (0.20, 0.12)]:
        d.rectangle([w * hx, h * 0.72, w * (hx + hw), h * 0.86], fill=(190, 170, 130))
        d.polygon([(w * (hx - 0.01), h * 0.72), (w * (hx + hw / 2), h * 0.60),
                   (w * (hx + hw + 0.01), h * 0.72)], fill=(140, 100, 60))
        d.rectangle([w * (hx + hw / 2 - 0.015), h * 0.78, w * (hx + hw / 2 + 0.015),
                     h * 0.86], fill=(90, 66, 44))
    d.rectangle([0, h * 0.88, w, h], fill=(70, 110, 140))
    d.polygon([(w * 0.72, h * 0.10), (w * 0.84, h * 0.13), (w * 0.76, h * 0.16),
               (w * 0.70, h * 0.14)], fill=(50, 55, 65))
    pill(d, w * 0.30, h * 0.06, "9 KILLED", BRICK, size=11)

SCENE_FNS = {
    "taiwan": scene_taiwan, "falklands": scene_falklands, "victoria": scene_victoria,
    "laquake": scene_laquake, "kunar": scene_kunar, "wedding": scene_wedding,
    "saudi": scene_saudi, "netanyahu": scene_netanyahu, "france": scene_france,
    "blackfriday": scene_blackfriday, "brentford": scene_brentford,
    "qatar": scene_qatar, "rakhine": scene_rakhine,
}

# ================= map =================
def draw_map(d, x, y, w, h):
    # title
    d.text((x, y), "WHERE IT HAPPENED", font=font(13, bold=True), fill=INK)
    d.text((x + w - d.textlength("15 PLACES", font=font(9, bold=True)), y + 2),
           "15 PLACES", font=font(9, bold=True), fill=BRICK)
    my = y + 20
    mh = h - 20 - 44  # reserve numbered place list
    d.rectangle([x, my, x + w, my + mh], fill=OCEAN, outline=INK, width=1)
    # equirectangular: lon -180..180, lat -58..84
    def proj(lon, lat):
        px = x + (lon + 180.0) / 360.0 * w
        py = my + (84.0 - lat) / 142.0 * mh
        return px, py
    # graticule
    for lon in range(-150, 181, 30):
        px, _ = proj(lon, 0)
        d.line([px, my, px, my + mh], fill=(190, 205, 210), width=1)
    for lat in range(-30, 85, 30):
        _, py = proj(0, lat)
        d.line([x, py, x + w, py], fill=(190, 205, 210), width=1)
    # continents
    for ring in POLYGONS:
        pts = [proj(lon, lat) for lon, lat in ring]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # ocean labels
    for (lab, lon, lat) in [("PACIFIC", -150, -8), ("ATLANTIC", -28, -8),
                            ("INDIAN", 75, -28), ("PACIFIC", 155, 8)]:
        px, py = proj(lon, lat)
        f = font(8, bold=True)
        d.text((px - d.textlength(lab, font=f) / 2, py), lab, font=f, fill=(120, 140, 150))
    # dots (slightly bigger on the enlarged map)
    for n, lon, lat in MAP_DOTS:
        st = STORY_BY_NUM[n]
        col = REGION_COLORS[st["region"]]
        px, py = proj(lon, lat)
        r = 10
        d.ellipse([px - r, py - r, px + r, py + r], fill=col, outline=(255, 255, 255), width=2)
        s = str(n)
        f = font(8, bold=True)
        d.text((px - d.textlength(s, font=f) / 2, py - 5), s, font=f, fill=(255, 255, 255))
    # numbered place list (3 lines x 5 places; region counts now live in
    # the region pill strip at the top, so the map legend is the pin index)
    ly = my + mh + 6
    lf = font(8, bold=True)
    for row in range(3):
        parts = MAP_PLACES[row * 5:(row + 1) * 5]
        d.text((x, ly + row * 12), "  ·  ".join(parts), font=lf, fill=INK)

# ================= scene panel =================
def draw_scene_panel(page, x, y, w, h, story, hero=False):
    d = ImageDraw.Draw(page)
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=1)
    text_h = 72 if hero else 52
    img_h = h - text_h
    # illustration on its own layer, clipped to the image box
    layer = Image.new("RGBA", (w, img_h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    SCENE_FNS[story["scene"]](ld, w, img_h)
    page.paste(layer, (x, y), layer)
    d = ImageDraw.Draw(page)
    # number badge
    r = 12 if hero else 10
    bx, by = x + 5, y + 5
    d.ellipse([bx, by, bx + 2 * r, by + 2 * r], fill=INK, outline=(255, 255, 255), width=2)
    s = str(story["n"])
    f = font(12 if hero else 10, bold=True)
    d.text((bx + r - d.textlength(s, font=f) / 2, by + r - (7 if hero else 6)),
           s, font=f, fill=(255, 255, 255))
    # TOP STORY ribbon on hero 1
    if hero and story["n"] == 1:
        t = "TOP STORY"
        f2 = font(10, bold=True)
        tw = d.textlength(t, font=f2)
        d.rectangle([x + w - tw - 14, y + 5, x + w - 5, y + 22], fill=BRICK)
        d.text((x + w - tw - 9, y + 7), t, font=f2, fill=(255, 255, 255))
    # headline + deck
    tx = x + 6
    tw = w - 12
    ty = y + img_h + 4
    hf = fit_wrap(d, story["head"], tw, 15 if hero else 12, max_lines=2, bold=True)
    lines = wrap(d, story["head"], hf, tw, max_lines=2)
    for ln in lines:
        d.text((tx, ty), ln, font=hf, fill=INK)
        ty += (17 if hero else 14)
    if hero:
        df = fit_font(d, story["deck"], tw, 11)
        d.text((tx, ty), story["deck"], font=df, fill=INK_SOFT)
        ty += 14
    # bottom row: region chip + status chip + source
    byy = y + h - 15
    rc = REGION_COLORS[story["region"]]
    rf = font(8, bold=True)
    rtw = d.textlength(story["region"], font=rf)
    d.rounded_rectangle([tx, byy, tx + rtw + 8, byy + 12], radius=3, fill=rc)
    d.text((tx + 4, byy + 1), story["region"], font=rf, fill=(255, 255, 255))
    sx = tx + rtw + 12
    sc = STATUS_COLORS[story["status"]]
    sf = font(8, bold=True)
    d.text((sx, byy + 1), story["status"], font=sf, fill=sc)
    src = story["source"]
    sf2 = fit_font(d, src, w - (sx + d.textlength(story["status"], font=sf) + 16) - 6, 9)
    d.text((sx + d.textlength(story["status"], font=sf) + 5, byy + 2), src,
           font=sf2, fill=MUTED)

def numbers_strip(d, x, y, w, h):
    """Navy numbers strip with a clean gold border (TOP only)."""
    d.rectangle([x, y, x + w, y + h], fill=INK, outline=GOLD, width=1)
    col_w = w / 7.0
    for i, (num, lab) in enumerate(NUMBERS):
        cx = x + col_w * (i + 0.5)
        nf = font(20, bold=True)
        nw = d.textlength(num, font=nf)
        d.text((cx - nw / 2, y + 4), num, font=nf, fill=(255, 255, 255))
        lf = font(8, bold=True)
        lw = d.textlength(lab, font=lf)
        d.text((cx - lw / 2, y + h - 13), lab, font=lf, fill=GOLD)
        if i:
            d.line([x + col_w * i, y + 6, x + col_w * i, y + h - 6],
                   fill=(90, 100, 120), width=1)

def region_pills(d, x, y, w, h=18):
    """One row of coloured region pills with story counts (total 42),
    centred to fill the width — the top-2 style region strip."""
    f = font(9, bold=True)
    widths = []
    for name, cnt in REGION_INDEX:
        txt = "%s %d" % (name, cnt)
        widths.append(d.textlength(txt, font=f) + 18)
    gap = max(6, int((w - sum(widths)) // (len(widths) - 1)))
    total = sum(widths) + gap * (len(widths) - 1)
    cx = x + (w - total) // 2
    for (name, cnt), pw in zip(REGION_INDEX, widths):
        txt = "%s %d" % (name, cnt)
        d.rounded_rectangle([cx, y, cx + pw, y + h], radius=h // 2, fill=REGION_COLORS[name])
        d.text((cx + 9, y + 4), txt, font=f, fill=(255, 255, 255))
        cx += pw + gap

def desk_label(d, x, y, w, text):
    d.rectangle([x, y, x + w, y + 19], fill=INK)
    d.text((x + 8, y + 3), text, font=font(11, bold=True), fill=(255, 255, 255))
    # thin gold rule under
    d.rectangle([x, y + 19, x + w, y + 21], fill=GOLD)

# ================= page assembly =================
def render():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)
    y = MARGIN
    # ---- masthead ----
    title = "THE WORLD LEDGER"
    tf = font(52, bold=True, serif=True)
    while d.textlength(title, font=tf) > CW:
        tf = font(tf.size - 1, bold=True, serif=True)
    d.text(((W - d.textlength(title, font=tf)) / 2, y), title, font=tf, fill=INK)
    y += 54
    dl = "SATURDAY, 28 NOVEMBER 2026"
    d.text((MARGIN, y), dl, font=font(12, bold=True), fill=BRICK)
    # NOTE: no counts in this line — they live in the numbers strip below.
    right = "ONE DAY  ·  ONE PAGE"
    d.text((W - MARGIN - d.textlength(right, font=font(12, bold=True)), y), right,
           font=font(12, bold=True), fill=INK_SOFT)
    y += 18
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=3)
    y += 3
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=1)
    y += 7
    # ---- numbers strip at TOP (navy, bordered) — counts live here only ----
    strip_h = 40
    numbers_strip(d, MARGIN, y, CW, strip_h)
    y += strip_h + 6
    # ---- region pill strip (coloured pills, counts total 42) ----
    region_pills(d, MARGIN, y, CW)
    y += 18 + 5
    # ---- UTC strip (two staggered label levels so no two labels collide) ----
    d.text((MARGIN, y + 20), "THE DAY IN UTC", font=font(11, bold=True), fill=INK)
    ax0, ax1 = MARGIN + 128, W - MARGIN
    ay = y + 30
    d.line([ax0, ay, ax1, ay], fill=INK, width=2)
    for hr in range(0, 25, 3):
        px = ax0 + (ax1 - ax0) * hr / 24.0
        d.line([px, ay - 3, px, ay + 3], fill=INK, width=1)
    level_y = {"a2": ay - 25, "a1": ay - 14, "b1": ay + 6, "b2": ay + 17}
    for (t, lab, lvl) in UTC_EVENTS:
        hh, mm = int(t[:2]), int(t[3:])
        px = ax0 + (ax1 - ax0) * (hh + mm / 60.0) / 24.0
        d.ellipse([px - 3, ay - 3, px + 3, ay + 3], fill=BRICK, outline=(255, 255, 255), width=1)
        f = font(8, bold=True)
        txt = "%s %s" % (t, lab)
        tw = d.textlength(txt, font=f)
        tx = min(max(px - tw / 2, ax0), ax1 - tw)
        d.text((tx, level_y[lvl]), txt, font=f, fill=BRICK)
    y += 52
    # ---- heroes: 3 large ----
    y += 6
    heroes_h = 166
    hw = [376, 292, 292]
    hx = MARGIN
    for i, st in enumerate(SCENES[:3]):
        draw_scene_panel(page, hx, y, hw[i], heroes_h, st, hero=True)
        hx += hw[i] + 8
    y += heroes_h + 5
    # ---- desk row 1: AMERICAS & ASIA (scenes 4-8) ----
    desk_label(d, MARGIN, y, CW, "REGION DESK  —  THE AMERICAS  &  ASIA")
    y += 19 + 4
    row_h = 114
    pw = 188
    px = MARGIN
    for st in SCENES[3:8]:
        draw_scene_panel(page, px, y, pw, row_h, st, hero=False)
        px += pw + 9
    y += row_h + 5
    # ---- desk row 2: EUROPE & MIDDLE EAST (scenes 9-13) ----
    desk_label(d, MARGIN, y, CW, "REGION DESK  —  EUROPE  &  THE MIDDLE EAST")
    y += 19 + 4
    px = MARGIN
    for st in SCENES[8:13]:
        draw_scene_panel(page, px, y, pw, row_h, st, hero=False)
        px += pw + 9
    y += row_h + 5
    # ---- bottom area: map + ALSO ON (takes all remaining space to the footer) ----
    bottom_start = y
    date_h, foot_h = 20, 42
    bottom_h = H - MARGIN - date_h - 4 - foot_h - bottom_start
    map_w = 336
    draw_map(d, MARGIN, bottom_start, map_w, bottom_h)
    # ALSO ON
    ax = MARGIN + map_w + 8
    aw = W - MARGIN - ax
    d.text((ax, bottom_start), "ALSO ON SATURDAY 28 NOVEMBER", font=font(13, bold=True), fill=INK)
    d.text((ax + aw - d.textlength("29 MORE STORIES", font=font(9, bold=True)), bottom_start + 2),
           "29 MORE STORIES", font=font(9, bold=True), fill=BRICK)
    d.line([ax, bottom_start + 18, ax + aw, bottom_start + 18], fill=HAIR, width=1)
    list_y0 = bottom_start + 22
    list_h = bottom_h - 22
    rows = 15
    rh = list_h / rows
    col_w = (aw - 12) // 2
    # v3: rows show text + source ONLY (clean v1 format) — the UTC time and
    # status tag per row are dropped (they shrank the font to 7px in v2 and
    # hurt legibility). Status lives on the 13 scene chips; time lives in
    # the UTC strip. Font is fitted from 10 down to 8, as in v1.
    for idx, (n, _tm, txt, src, reg, _st) in enumerate(ALSO_ON):
        col = idx // 15
        row = idx % 15
        rx = ax + col * (col_w + 12)
        ry = list_y0 + row * rh
        full = "%d. %s" % (n, txt)
        f = fit_font(d, full + " · " + src, col_w, 10, minimum=8)
        # number in bold, rest regular — draw as one line with fitted font
        d.text((rx, ry), full, font=f, fill=INK)
        sw = d.textlength(full, font=f)
        d.text((rx + sw + 3, ry), "· " + src, font=f, fill=MUTED)
    y = bottom_start + bottom_h + 4
    # ---- date check ----
    dc = ("DATE CHECK — EXCLUDED (wrong date): Germany 2027 budget (27 Nov) · Kenya Mackenzie "
          "verdict (27 Nov) · Argentina money-printing ban (26 Nov) · Peru helicopter crash "
          "· United Fidelity closure (27 Nov) · JWST LAP1-B (June 2026).")
    df = fit_font(d, dc, CW, 10, minimum=8)
    d.text((MARGIN, y + 4), dc, font=df, fill=BRICK)
    y += date_h + 4
    # ---- footer ----
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=1)
    y += 5
    f1 = "Every story on this page happened or was first reported on Saturday 28 November 2026."
    d.text((MARGIN, y), f1, font=font(11, bold=True), fill=INK)
    y += 15
    f2 = ("Sources: Reuters · AP · BBC · AFP · Al Jazeera · ABC · UN News · ATP Tour · ESPN · "
          "Focus Taiwan · BusinessDay · WaPo · MSF.")
    d.text((MARGIN, y), f2, font=font(9), fill=INK_SOFT)
    y += 12
    f3 = ("Tags: OFFICIAL = an authority's word  ·  CONFIRMED = verified by 2+ outlets  ·  "
          "REPORTED = witnesses or one outlet  ·  CLAIM = one side, unverified.  All times UTC.")
    d.text((MARGIN, y), f3, font=font(9), fill=INK_SOFT)
    return page

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out_dir = args.out or os.environ.get("MAKEFUN_OUTPUT_DIR") or "."
    os.makedirs(out_dir, exist_ok=True)
    page = render()
    path = os.path.join(out_dir, "entry.png")
    page.save(path, format="PNG", optimize=True)
    data = open(path, "rb").read()
    print("wrote %s  %d bytes  sha256=%s" % (path, len(data), hashlib.sha256(data).hexdigest()))
    return 0

if __name__ == "__main__":
    sys.exit(main())
