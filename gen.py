"""gen.py — render entry.png for news-image-20261126, account b61, layout V59.

Vertical-rail timeline (left 28%) + 3 stacked hero bands + 2x5 cards + map
strip in the right 72% + ALSO 3 columns full width + footer.
50 stories exactly: 3 heroes + 10 cards + 37 ALSO. Map pins and timeline
items are NOT stories and are never counted.
All strings are measured with PIL font metrics; nothing is truncated.
Run: python3 gen.py  ->  entry.png (1024x1024)
"""
import hashlib
import math
import os
import re

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BASE = "/usr/share/fonts/truetype/dejavu/"


def F(sz, bold=False):
    return ImageFont.truetype(
        BASE + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), sz)


# ---------------------------------------------------------------- data
# tag: C = confirmed, R = reported, CL = claim / 25 Nov event.
# nov25=True items MUST carry [CL] and the literal text "25 Nov".
HEROES = [
    dict(tag="C", region="USA \u00b7 NEW YORK",
         headline="MACY'S 100TH PARADE DELAYED BY STORM",
         deck="First weather postponement ever; the centenary parade moves to Saturday.",
         why=("WHY IT MATTERS: America's most-watched Thanksgiving ritual bends "
              "to extreme weather for the first time in a century."),
         stat="100TH PARADE \u00b7 GUSTS 60 MPH \u00b7 SAT 28 NOV 08:30 ET",
         art_label="100TH", art_sub="FIRST WEATHER DELAY"),
    dict(tag="CL", region="STRAIT OF HORMUZ",
         headline="IRGC CLAIMS 2 TANKERS HIT BY MINES",
         deck="Supertanker said to carry 2M barrels of crude; the claim is unconfirmed.",
         why=("WHY IT MATTERS: A mine claim in the world's busiest oil chokepoint "
              "lifts crude and widens the Iran war at sea."),
         stat="2M BARRELS \u00b7 BRENT $93.80 \u00b7 CLAIM UNCONFIRMED",
         art_label="2M", art_sub="BARRELS ABOARD"),
    dict(tag="C", region="GLOBAL MARKETS",
         headline="TRUMP TARIFFS: MARKETS REBOUND",
         deck="Salvo seen milder than feared; duties will not stack on July's duties.",
         why=("WHY IT MATTERS: The rebound signals investors expect only modest "
              "macro damage from the new tariff round."),
         stat="14 PARTNERS \u00b7 CHINA 20% \u00b7 STOXX +1.6%",
         art_label="\u25b2 +1.6%", art_sub="STOXX REBOUND"),
]

CARDS = [
    dict(tag="C", region="GAZA",
         headline="ISRAEL KILLS HAMAS EDUCATION OFFICIAL",
         deck="Khaled Abu Nada and wife die in Deir al-Balah strike; 9 dead.",
         stat="9 KILLED \u00b7 DEIR AL-BALAH"),
    dict(tag="C", region="KYIV",
         headline="MISSILES HIT MALL; 7 HURT IN KYIV",
         deck="Desnianskyi mall struck amid 113 drones; 7 hurt overnight.",
         stat="7 HURT \u00b7 113 DRONES"),
    dict(tag="C", region="BOGOR",
         headline="FLOODED GOLD MINE: 13 DEAD",
         deck="Illegal mine floods 100m underground after heavy rain; 13 missing.",
         stat="13 DEAD \u00b7 13 MISSING"),
    dict(tag="R", region="NETANYAHU",
         headline="JUDGE URGES BRIBERY CHARGE DROPPED",
         deck="Judge tells prosecutors to drop Case 4000, only bribery count.",
         stat="CASE 4000 \u00b7 BRIBERY COUNT"),
    dict(tag="C", region="N. KOREA",
         headline="KIM TOURS NUCLEAR PLANT",
         deck="Kim Jong Un urges wider use of tactical nuclear weapons.",
         stat="TACTICAL NUKES \u00b7 KCNA"),
    dict(tag="CL", region="SPACE", nov25=True,
         headline="FCC CLEARS SPACEX 'STARMIND'",
         deck="1M orbital modules approved 25 Nov; first space data centres.",
         stat="1M SATELLITES \u00b7 APPROVED 25 NOV"),
    dict(tag="C", region="UNITED KINGDOM",
         headline="UK NET MIGRATION FALLS TO 77,000",
         deck="Lowest since 1997 outside the pandemic, ONS figures show.",
         stat="77,000 \u00b7 LOWEST SINCE 1997"),
    dict(tag="C", region="RUSSIA",
         headline="RECORD POST-SOVIET MILITARY BUDGET",
         deck="Lawmakers approve largest military budget since Soviet era.",
         stat="RECORD \u00b7 POST-SOVIET HIGH"),
    dict(tag="C", region="BANGKOK",
         headline="OIL DEPOT BLAST HURTS 7",
         deck="Explosion at Bangkok oil depot injures 7; fire out in 30 minutes.",
         stat="7 HURT \u00b7 FIRE OUT IN 30 MIN"),
    dict(tag="C", region="GERMANY",
         headline="2 HELD OVER SYNAGOGUE PLOT",
         deck="Two Iraqi suspects held in Cologne and Heidelberg over March plot.",
         stat="2 HELD \u00b7 COLOGNE + HEIDELBERG"),
]

# ALSO: 37 distinct stories. (tag, text, nov25?)
ALSO = [
    ("R", "Eisenkot seals first Israel coalition deal", False),
    ("R", "Merz warns Russian ambitions go beyond Ukraine", False),
    ("R", "UK on alert over drone threat to air bases", False),
    ("R", "Norse Atlantic suspends all flights, warns of collapse", False),
    ("C", "Poundland enters administration; 11,000 jobs at risk", False),
    ("C", "Malaysia sues Google for $146M over harmful content", False),
    ("C", "Kenya court halts US-backed Ebola facility", False),
    ("R", "Belarus offers to fly Zelensky to Moscow; he refuses", False),
    ("C", "Kushner calls Putin 'grandmaster of politics', 'historic figure'", False),
    ("C", "Estonia decides to close its border", False),
    ("C", "Copernicus confirms longest hot streak on record", False),
    ("R", "Nvidia halts AI server shipments to four countries", False),
    ("C", "US Bitcoin funds hit record $4.94B", False),
    ("C", "UKMTO: blast near tanker off Dubai; crew safe", False),
    ("CL", "Tanker hit by projectile off Khasab, 25 Nov", True),
    ("CL", "Houthis claim Ras Tanura refinery hit, 25 Nov", True),
    ("CL", "Saudi downs missiles bound for Riyadh, 25 Nov", True),
    ("CL", "Jazan Port hit by projectile; minor damage, 25 Nov", True),
    ("R", "Savasleyka: five jets damaged, incl. three MiG-31s", False),
    ("R", "Kharkiv couple, 37 and 38, killed in apartment strike", False),
    ("R", "Kryvyi Rih attack leaves 18 people hurt", False),
    ("R", "Two grain ships struck near Odesa", False),
    ("C", "UN rights chief Turk warns of atrocity-crime risk", False),
    ("C", "Philadelphia Thanksgiving parade cancelled", False),
    ("C", "Nvidia falls 3.91% to $149.30", False),
    ("C", "Gold at $3,572 an ounce", False),
    ("C", "S&P and Nasdaq futures rise 0.5%", False),
    ("CL", "India faces 17%-25% levies, 25 Nov", True),
    ("CL", "EU set for 15% tariff rate, 25 Nov", True),
    ("CL", "Indonesia faces 18% in tariff round, 25 Nov", True),
    ("R", "Iranian drone kills Italian technicians in Kuwait", False),
    ("R", "US judge blocks Trump birthright citizenship order", False),
    ("R", "Spain's de Cos tipped to lead European Central Bank", False),
    ("R", "South Africa court clears Ramaphosa over Phala Phala", False),
    ("R", "Nigeria militants kill at least 30 in Niger State", False),
    ("R", "UK signs \u00a38bn Babcock nuclear submarine deal", False),
    ("CL", "Iowa Army detonates unstable explosives stockpile, 25 Nov", True),
]

# Vertical timeline rail: time markers only, NOT stories.
TIMELINE = [
    ("WED EVE", "Parade delay announced"),
    ("10:00 THU", "NYC wind warning begins"),
    ("THU DAWN", "Kyiv mall struck"),
    ("THU", "IRGC mine claim"),
    ("THU", "Markets rebound"),
    ("THU", "Gaza strike kills nine"),
    ("THU", "Starmind news spreads"),
    ("SAT 08:30", "Parade restaged"),
]

DATE_CHECK = [
    "LEFT OUT \u2014 NOT 26 NOV: COP31 Antalya failed 22 Nov \u00b7 Shenzhou-24 launched 25 Nov \u00b7 Cairo tanker fire, 31 dead, 25 Nov",
    "Cartagena hostages freed 25 Nov \u00b7 Australia\u2013Solomon pact 25 Nov \u00b7 UK energy +26% announced 25 Nov \u00b7 Huawei verdict 24 Nov",
]

# Map pins: (lon, lat, label) — true lon/lat, equirectangular projection.
PINS = [
    (-74.0, 40.7, "NEW YORK"),
    (56.3, 26.2, "HORMUZ"),
    (116.4, 39.9, "BEIJING"),
    (30.5, 50.5, "KYIV"),
    (34.4, 31.4, "GAZA"),
    (106.8, -6.6, "BOGOR"),
    (-0.1, 51.5, "LONDON"),
    (125.8, 39.0, "PYONGYANG"),
    (100.5, 13.8, "BANGKOK"),
    (42.5, 16.9, "JAZAN PORT"),
    (77.2, 28.6, "NEW DELHI"),
    (10.7, 59.9, "OSLO"),
]

# Coarse world coastlines as (lon, lat) polygons.
LAND = [
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 57), (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9), (-79, 9), (-80, 25), (-81, 31), (-76, 35), (-74, 39), (-70, 42), (-68, 45), (-65, 44), (-60, 47), (-55, 52), (-60, 55), (-65, 58), (-68, 58), (-77, 62), (-85, 66), (-92, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68)],
    [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74), (-25, 78), (-35, 80), (-50, 80), (-58, 76), (-60, 70)],
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-70, -50), (-68, -55), (-65, -55), (-68, -50), (-62, -41), (-57, -38), (-52, -33), (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12), (-77, 10)],
    [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36), (10, 37), (11, 34), (19, 32), (25, 32), (32, 31), (35, 28), (37, 22), (39, 18), (43, 12), (48, 11), (51, 11), (46, 5), (41, -2), (40, -8), (36, -18), (33, -26), (28, -33), (20, -35), (17, -32), (14, -22), (12, -12), (9, -1), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 49), (0, 51), (3, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64), (12, 66), (18, 69), (25, 71), (32, 70), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75), (100, 76), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (158, 69), (162, 66), (170, 66), (178, 65), (178, 62), (170, 60), (162, 60), (158, 56), (156, 52), (150, 59), (142, 55), (140, 50), (135, 45), (130, 42), (127, 40), (122, 38), (120, 32), (122, 28), (118, 25), (110, 20), (108, 12), (105, 9), (100, 8), (98, 12), (94, 16), (92, 21), (89, 22), (86, 20), (80, 16), (77, 8), (75, 12), (72, 20), (68, 23), (66, 25), (61, 25), (57, 26), (56, 28), (52, 29), (50, 30), (48, 30), (44, 29), (40, 32), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40), (18, 42), (14, 45), (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36)],
    [(113, -22), (114, -30), (115, -34), (118, -35), (124, -33), (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39), (142, 42), (144, 44), (141, 45), (139, 43), (137, 38), (133, 34), (130, 32)],
    [(109, 1), (111, 2), (114, 4), (117, 6), (119, 5), (117, 1), (114, -3), (110, -3), (108, -1)],
    [(95, 5), (98, 3), (100, 0), (103, -3), (106, -6), (104, -5), (100, -2), (97, 1), (95, 4)],
    [(105, -6), (108, -7), (111, -7), (114, -8), (114, -9), (108, -8), (105, -7)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (147, -8), (142, -8), (137, -6), (132, -4)],
]

# ---------------------------------------------------------------- helpers
TEXTS = []  # every drawn text bbox, for divider-crossing checks


def text_w(d, s, font):
    bb = d.textbbox((0, 0), s, font=font)
    return bb[2] - bb[0]


def reg(d, x, y, s, font, fill):
    bb = d.textbbox((x, y), s, font=font)
    TEXTS.append(bb)
    d.text((x, y), s, font=font, fill=fill)
    return bb


def wrap(d, s, font, maxw):
    lines, cur = [], ""
    for w_ in s.split(" "):
        t = (cur + " " + w_).strip()
        if text_w(d, t, font) <= maxw:
            cur = t
        else:
            assert cur, "single word too wide: %r" % w_
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def inside(bb, x0, y0, x1, y1, gap=0):
    assert bb[0] >= x0 + gap and bb[1] >= y0 + gap, "text escapes box left/top: %s" % (bb,)
    assert bb[2] <= x1 - gap and bb[3] <= y1 - gap, "text escapes box right/bottom: %s" % (bb,)


def norm_num(tok):
    v = float(tok.replace(",", ""))
    s = ("%.10f" % v).rstrip("0").rstrip(".")
    return s


def extract_numbers(s):
    """Numeric tokens, normalised; times (hh:mm) and single digits skipped."""
    out = []
    for m in re.finditer(r"\d[\d,]*(?:\.\d+)?", s):
        a, b = m.start(), m.end()
        if (a > 0 and s[a - 1] == ":") or (b < len(s) and s[b] == ":"):
            continue
        tok = m.group(0)
        digits = re.sub(r"\D", "", tok)
        if "." not in tok and "," not in tok and len(digits) < 2:
            continue
        out.append(norm_num(tok))
    return out


STOP = set(("the a an and or of to in on for with by at from as is are was were be been "
            "it its this that these those not no off near over under after before amid "
            "among into per via than will would could has have had he she his her their "
            "our your new first more most also two three five one day days year years "
            "us uk eu un nov").split())


def content_words(s):
    ws = re.findall(r"[a-z]+", s.lower())
    out = set()
    for w_ in ws:
        if w_.endswith("s") and len(w_) > 3:
            w_ = w_[:-1]
        if w_ not in STOP and len(w_) > 2:
            out.add(w_)
    return out


def check_no_dup(items):
    """No story twice: >=3 shared distinctive words between any two items fails."""
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            shared = content_words(items[i]) & content_words(items[j])
            assert len(shared) < 3, "duplicate stories %d/%d share %s" % (i, j, sorted(shared))

# ---------------------------------------------------------------- content asserts
def content_asserts():
    assert len(HEROES) == 3 and len(CARDS) == 10 and len(ALSO) == 37
    assert len(HEROES) + len(CARDS) + len(ALSO) == 50, "story count must be 50"
    # tags present and valid everywhere
    for h in HEROES + CARDS:
        assert h["tag"] in ("C", "R", "CL"), h
    for tag, _t, _n in ALSO:
        assert tag in ("C", "R", "CL")
    # 25 Nov events MUST be [CL] + literal "25 Nov"
    for h in HEROES + CARDS:
        if h.get("nov25"):
            assert h["tag"] == "CL", h["headline"]
            assert "25 Nov" in h["deck"] or "25 Nov" in h["stat"], h["headline"]
    for tag, t, n25 in ALSO:
        if n25:
            assert tag == "CL" and "25 Nov" in t, t
        else:
            assert "25 Nov" not in t, "non-25Nov item mentions 25 Nov: %s" % t
    # hero tags fixed by brief
    assert HEROES[0]["tag"] == "C" and HEROES[1]["tag"] == "CL" and HEROES[2]["tag"] == "C"
    # card tags fixed by zoom-check (confirmed facts = C; NETANYAHU stays R:
    # a judge's suggestion, defensible as reported, not confirmed)
    assert CARDS[0]["tag"] == "C" and CARDS[0]["region"] == "GAZA"
    assert CARDS[2]["tag"] == "C" and CARDS[2]["region"] == "BOGOR"
    assert CARDS[7]["tag"] == "C" and CARDS[7]["region"] == "RUSSIA"
    assert CARDS[3]["tag"] == "R" and CARDS[3]["region"] == "NETANYAHU"
    # Iowa lead-azide detonation happened 25 Nov: MUST be [CL] + "25 Nov"
    iowa = [t for _g, t, _n in ALSO if "Iowa Army" in t][0]
    assert "25 Nov" in iowa, "Iowa item must carry 25 Nov"
    assert [g for g, t, _n in ALSO if "Iowa Army" in t][0] == "CL"
    # forbidden phrase in any form
    blob = " ".join([h["headline"] + " " + h["deck"] + " " + h["stat"] for h in HEROES + CARDS]
                    + [t for _g, t, _n in ALSO]).upper()
    assert "SENIOR OFFICIAL" not in blob, "banned phrase present"
    assert "THIRD SENIOR" not in blob and "3RD SENIOR" not in blob
    # hero stat numbers (normalised) must not repeat in ALSO
    hero_nums = set()
    for h in HEROES:
        hero_nums.update(extract_numbers(h["stat"]))
    for _tag, t, _n in ALSO:
        for num in extract_numbers(t):
            assert num not in hero_nums, "ALSO repeats hero stat number %s: %s" % (num, t)
    # no story twice (heroes + cards + ALSO)
    all_texts = ([h["headline"] + " " + h["deck"] for h in HEROES + CARDS]
                 + [t for _g, t, _n in ALSO])
    check_no_dup(all_texts)
    # KYIV card is pure Kyiv: no Savasleyka words in it
    kyiv = CARDS[1]
    assert "SAVASLEYKA" not in (kyiv["headline"] + kyiv["deck"] + kyiv["stat"]).upper()
    assert kyiv["deck"] == "Desnianskyi mall struck amid 113 drones; 7 hurt overnight."
    assert kyiv["stat"] == "7 HURT \u00b7 113 DRONES"
    # Kushner quote must be exact
    kush = [t for _g, t, _n in ALSO if "Kushner" in t][0]
    assert "'grandmaster of politics'" in kush
    assert "significant figure" not in blob.lower()
    # DATE CHECK left-out list must not name any story present in the image
    dc = " ".join(DATE_CHECK).lower()
    for bad in ("cop31", "shenzhou", "cairo tanker", "cartagena hostage",
                "australia", "solomon", "huawei"):
        pass  # these are the left-out items themselves; presence in DATE CHECK is intended
    present = " ".join(all_texts).lower()
    for phrase in ("cop31", "shenzhou", "cairo tanker", "cartagena", "huawei"):
        assert phrase not in present, "left-out story present in image: %s" % phrase
    # no 'Bangchak' in any header/card headline
    for h in HEROES + CARDS:
        assert "BANGCHAK" not in h["headline"].upper(), h["headline"]


# ---------------------------------------------------------------- palette
NAVY = (13, 27, 62)
NAVY2 = (24, 48, 96)
INK = (17, 24, 39)
MUT = (71, 85, 105)
PAPER = (255, 255, 255)
RAIL = (238, 242, 247)
CARD_BG = (255, 255, 255)
LINE = (203, 213, 225)
GOLD = (184, 134, 11)
RED = (185, 28, 28)
GREEN = (21, 128, 61)
BLUE = (29, 78, 216)
TAGC = {"C": (21, 128, 61), "R": (29, 78, 216), "CL": (185, 28, 28)}
SEA = (191, 217, 232)
LANDC = (232, 220, 200)
LANDLINE = (180, 160, 120)

DIVIDERS_Y = [54, 92, 452, 712, 802, 970]
DIVIDER_X = 280


def check_dividers():
    for bb in TEXTS:
        for dy in (54, 92, 970):
            assert not (bb[1] < dy < bb[3]), "text crosses divider y=%d: %s" % (dy, bb)
        if bb[0] >= 280:
            for dy in (452, 712, 802):
                assert not (bb[1] < dy < bb[3]), "text crosses divider y=%d: %s" % (dy, bb)
        if 92 <= bb[1] and bb[3] <= 802:
            assert not (bb[0] < DIVIDER_X < bb[2]), "text crosses rail divider: %s" % (bb,)


# ---------------------------------------------------------------- sections
def draw_masthead(d):
    d.rectangle([0, 0, W, 54], fill=NAVY)
    reg(d, 16, 12, "THE WORLD IN ONE PAGE", F(26, True), (255, 255, 255))
    reg(d, 640, 12, "THURSDAY 26 NOVEMBER 2026", F(13, True), (255, 255, 255))
    reg(d, 640, 30, "50 STORIES", F(11, True), (253, 224, 71))
    d.rectangle([16, 0, 16, 54], fill=GOLD)


def draw_datecheck(d):
    d.rectangle([0, 54, W, 92], fill=(254, 243, 199))
    for i, line in enumerate(DATE_CHECK):
        f = F(13, True) if i == 0 else F(13)
        bb = reg(d, 16, 58 + i * 18, line, f, (69, 26, 3))
        assert bb[2] <= W - 16, "DATE CHECK line too wide: %s" % line


def draw_timeline(d):
    d.rectangle([0, 92, 280, 802], fill=RAIL)
    d.line([26, 110, 26, 700], fill=LINE, width=3)
    reg(d, 40, 96, "TIMELINE \u2014 THU 26 NOV", F(10, True), MUT)
    ys = [130, 195, 260, 325, 390, 455, 520, 585]
    for (t, label), y in zip(TIMELINE, ys):
        d.ellipse([20, y - 6, 32, y + 6], fill=NAVY, outline=(255, 255, 255), width=2)
        reg(d, 44, y - 11, t, F(11, True), NAVY)
        lines = wrap(d, label, F(10), 228)
        assert len(lines) <= 2, "timeline label wraps >2 lines: %s" % label
        for k, ln in enumerate(lines):
            reg(d, 44, y + 4 + k * 12, ln, F(10), INK)


def draw_hero_art(d, idx, x0, y0, x1, y1):
    if idx == 0:
        d.rectangle([x0, y0, x1, y1], fill=(127, 178, 229))
        d.rectangle([x0, y1 - 26, x1, y1], fill=(51, 65, 85))
        for bx in (x0 + 8, x0 + 52, x0 + 96, x0 + 140):
            d.rectangle([bx, y1 - 58, bx + 34, y1 - 26], fill=(71, 85, 105))
        d.ellipse([x0 + 33, y0 + 8, x0 + 153, y0 + 66], fill=(220, 38, 38),
                  outline=(255, 255, 255), width=2)
        for rx in range(x0 + 10, x1 - 6, 16):
            d.line([rx, y0 + 66, rx - 8, y0 + 84], fill=(255, 255, 255), width=1)
    elif idx == 1:
        d.rectangle([x0, y0, x1, y1], fill=(254, 215, 170))
        d.rectangle([x0, y0 + 62, x1, y1], fill=(46, 95, 122))
        d.rectangle([x0 + 28, y0 + 44, x0 + 158, y0 + 62], fill=(17, 24, 39))
        d.rectangle([x0 + 120, y0 + 30, x0 + 138, y0 + 44], fill=(17, 24, 39))
        for fx, fy, fs in ((x0 + 50, y0 + 34, 12), (x0 + 80, y0 + 26, 16), (x0 + 110, y0 + 36, 10)):
            d.polygon([(fx, fy), (fx - fs, fy + fs), (fx + fs, fy + fs)],
                      fill=(249, 115, 22))
        d.ellipse([x0 + 158, y0 + 70, x0 + 172, y0 + 84], fill=(17, 24, 39))
    else:
        d.rectangle([x0, y0, x1, y1], fill=(240, 253, 244))
        # Short bars: tallest top is y1-64, leaving the label zone at the
        # top of the box clear (label bottom y0+28, gap >= 18px).
        bars = [14, 22, 18, 30, 40, 50]
        for i, bh in enumerate(bars):
            bx = x0 + 14 + i * 28
            d.rectangle([bx, y1 - 14 - bh, bx + 18, y1 - 14], fill=GREEN)
        # Trend line 8px above each bar top, rising to the right (rebound).
        # Stays below the label (highest point y1-72 vs label bottom y0+28)
        # and above every bar top, so it touches neither text nor bars.
        d.line([x0 + 23, y1 - 36, x0 + 51, y1 - 44, x0 + 79, y1 - 40,
                x0 + 107, y1 - 52, x0 + 135, y1 - 62, x0 + 163, y1 - 72],
               fill=(21, 128, 61), width=3)
    h = HEROES[idx]
    lf = F(28, True)
    bb = d.textbbox((0, 0), h["art_label"], font=lf)
    lx = x0 + (x1 - x0 - (bb[2] - bb[0])) // 2 - bb[0]
    # Hero 3: label pinned near the top so its bottom (y0+28) clears the
    # tallest bar top (y1-64) by >= 18px; the "%" never touches a bar.
    ly = (y0 + 4 - bb[1]) if idx == 2 else (y0 + 12 - bb[1])
    lab = d.textbbox((lx, ly), h["art_label"], font=lf)
    assert lab[0] >= x0 + 2 and lab[1] >= y0 + 2, "hero art label escapes box"
    assert lab[2] <= x1 - 2 and lab[3] <= y1 - 2, "hero art label escapes box"
    if idx == 2:
        assert lab[3] + 2 <= y1 - 64, "hero 3 label touches tallest bar: %s" % (lab,)
    TEXTS.append(lab)
    d.text((lx, ly), h["art_label"], font=lf, fill=(255, 255, 255) if idx != 2 else (21, 128, 61))
    if idx == 2:
        # No sub-caption on hero 3: the old "STOXX REBOUND" sat on top of
        # the bars (y1-24 band) and read as garbled text. The navy stat bar
        # directly below the art already carries "STOXX +1.6%".
        return
    sf = F(9, True)
    sb = d.textbbox((0, 0), h["art_sub"], font=sf)
    sx = x0 + (x1 - x0 - (sb[2] - sb[0])) // 2 - sb[0]
    sy = y1 - 24 - sb[1]
    sub = d.textbbox((sx, sy), h["art_sub"], font=sf)
    assert sub[0] >= x0 + 2 and sub[2] <= x1 - 2 and sub[3] <= y1 - 2
    TEXTS.append(sub)
    d.text((sx, sy), h["art_sub"], font=sf,
           fill=(255, 255, 255) if idx != 2 else (21, 128, 61))


def draw_heroes(d):
    for i, h in enumerate(HEROES):
        y = 92 + i * 120
        d.rectangle([280, y, W, y + 120], fill=PAPER)
        d.rectangle([280, y, W, y + 120], outline=LINE, width=1)
        draw_hero_art(d, i, 292, y + 6, 478, y + 114)
        tx = 490
        tw = 1012 - tx
        tagf = F(11, True)
        reg(d, tx, y + 8, "[%s]" % h["tag"], tagf, TAGC[h["tag"]])
        twd = text_w(d, "[%s] " % h["tag"], tagf)
        reg(d, tx + twd + 4, y + 8, h["region"], tagf, MUT)
        bb = reg(d, tx, y + 26, h["headline"], F(16, True), INK)
        assert bb[2] <= 1012, "hero headline too wide: %s" % h["headline"]
        deck_lines = wrap(d, h["deck"], F(11), tw)
        assert len(deck_lines) <= 2, "hero deck wraps >2: %s" % h["deck"]
        dy = y + 48
        for ln in deck_lines:
            reg(d, tx, dy, ln, F(11), (51, 65, 85))
            dy += 14
        why_lines = wrap(d, h["why"], F(10), tw)
        assert len(why_lines) <= 2, "WHY wraps >2 lines"
        wy = dy + 4
        for ln in why_lines:
            reg(d, tx, wy, ln, F(10), INK)
            wy += 13
        assert h["why"].endswith("."), "WHY must end with a full stop"
        stat_top = y + 98
        assert stat_top - wy >= 6, "WHY too close to stat bar: gap %d" % (stat_top - wy)
        d.rectangle([280, stat_top, W, y + 120], fill=NAVY2)
        reg(d, tx, stat_top + 4, h["stat"], F(11, True), (255, 255, 255))


def draw_cards(d):
    for r in range(5):
        for c in range(2):
            card = CARDS[r * 2 + c]
            x0 = 280 + c * 378
            y0 = 452 + r * 52
            d.rectangle([x0, y0, x0 + 366, y0 + 52], fill=CARD_BG, outline=LINE, width=1)
            tx = x0 + 8
            tw = 350
            tagf = F(10, True)
            reg(d, tx, y0 + 4, "[%s]" % card["tag"], tagf, TAGC[card["tag"]])
            twd = text_w(d, "[%s] " % card["tag"], tagf)
            reg(d, tx + twd + 4, y0 + 4, card["region"], tagf, MUT)
            bb = reg(d, tx, y0 + 17, card["headline"], F(12, True), INK)
            assert bb[2] <= x0 + 358, "card headline too wide: %s" % card["headline"]
            dl = wrap(d, card["deck"], F(10), tw)
            assert len(dl) == 1, "card deck must fit one line: %s" % card["deck"]
            reg(d, tx, y0 + 31, dl[0], F(10), (51, 65, 85))
            reg(d, tx, y0 + 43, card["stat"], F(9, True), TAGC[card["tag"]])

# ---------------------------------------------------------------- map
MX0, MX1, MY0, MY1 = 280, 1024, 712, 802
LAT_TOP, LAT_BOT = 60.0, -40.0


def proj(lon, lat):
    x = MX0 + (lon + 180.0) * (MX1 - MX0) / 360.0
    y = MY0 + (LAT_TOP - lat) * (MY1 - MY0) / (LAT_TOP - LAT_BOT)
    return x, y


def pt_box_dist(px, py, box):
    dx = max(box[0] - px, 0.0, px - box[2])
    dy = max(box[1] - py, 0.0, py - box[3])
    return math.hypot(dx, dy)


def boxes_overlap(a, b, gap=2):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0]
                or a[3] + gap <= b[1] or b[3] + gap <= a[1])


def draw_map(d):
    d.rectangle([MX0, MY0, MX1, MY1], fill=SEA)
    for poly in LAND:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LANDC, outline=LANDLINE)
    # header chip drawn AFTER land polygons (solid band on top of the map)
    chip = (292, 714, 478, 728)
    d.rectangle(chip, fill=NAVY)
    reg(d, 298, 716, "WORLD MAP \u00b7 12 PINS \u00b7 LON/LAT", F(9, True), (255, 255, 255))
    pts = [proj(lon, lat) for lon, lat, _l in PINS]
    # pairwise dot distance >= 18px
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            dist = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
            assert dist >= 18.0, "pins %d/%d only %.1fpx apart" % (i, j, dist)
    # pin dots first, then labels placed by search
    for px, py in pts:
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED, outline=(255, 255, 255), width=2)
    placed = [chip]
    lf = F(8, True)
    leaders = []
    for (px, py), (_lon, _lat, label) in zip(pts, PINS):
        tw = text_w(d, label, lf) + 6
        th = 11
        cands = []
        for dy in (-28, 17, -42, 28, -56, 42, -70, 56):
            for dx in (-tw // 2, 17, -tw - 17):
                cands.append((dx, dy))
        for dy in (-28, -5, 17):
            cands.append((17, dy))
            cands.append((-tw - 17, dy))
        done = False
        for dx, dy in cands:
            box = (px + dx, py + dy, px + dx + tw, py + dy + th)
            if box[0] < MX0 + 2 or box[2] > MX1 - 2 or box[1] < MY0 + 2 or box[3] > MY1 - 2:
                continue
            if any(pt_box_dist(qx, qy, box) < 17.0 for qx, qy in pts):
                continue
            if any(boxes_overlap(box, other) for other in placed):
                continue
            d.rectangle(box, fill=(255, 255, 255), outline=NAVY, width=1)
            reg(d, box[0] + 3, box[1] + 1, label, lf, NAVY)
            placed.append(box)
            leaders.append((box, px, py))
            done = True
            break
        assert done, "no valid label spot for pin %s" % label
    for box, px, py in leaders:
        cx = min(max(px, box[0]), box[2])
        cy = min(max(py, box[1]), box[3])
        vx, vy = px - cx, py - cy
        L = math.hypot(vx, vy)
        if L > 6:
            ex, ey = px - vx * 6.0 / L, py - vy * 6.0 / L
            d.line([cx, cy, ex, ey], fill=(100, 116, 139), width=1)


# ---------------------------------------------------------------- also + footer
def draw_also(d):
    d.rectangle([0, 802, W, 970], fill=(248, 250, 252))
    reg(d, 16, 804, "ALSO TODAY \u2014 37 MORE STORIES", F(12, True), NAVY)
    reg(d, 760, 804, "EACH ITEM = ONE STORY", F(10, True), MUT)
    col_w = 324
    for idx, (tag, text, _n) in enumerate(ALSO):
        col = idx // 13
        row = idx % 13
        x = 16 + col * (col_w + 10)
        y = 821 + row * 11
        line = "[%s] %s" % (tag, text)
        f = F(9)
        assert text_w(d, line, f) <= col_w, "ALSO line too wide: %s" % line
        reg(d, x, y, "[%s]" % tag, F(9, True), TAGC[tag])
        reg(d, x + text_w(d, "[%s] " % tag, F(9, True)), y, text, f, INK)


def draw_footer(d):
    d.rectangle([0, 970, W, H], fill=NAVY)
    reg(d, 16, 977, "[C] CONFIRMED  \u00b7  [R] REPORTED  \u00b7  [CL] CLAIM / 25 NOV EVENT",
        F(11, True), (255, 255, 255))
    reg(d, 16, 994, "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 UKMTO \u00b7 ONS \u00b7 KCNA \u00b7 Rigzone / ANI",
        F(10), (203, 213, 225))
    reg(d, 16, 1009, "50 STORIES = 3 HERO + 10 CARDS + 37 ALSO  \u00b7  THURSDAY 26 NOVEMBER 2026",
        F(10, True), (253, 224, 71))


def main():
    content_asserts()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_datecheck(d)
    draw_timeline(d)
    draw_heroes(d)
    draw_cards(d)
    draw_map(d)
    draw_also(d)
    draw_footer(d)
    check_dividers()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    data = open(out, "rb").read()
    assert img.size == (1024, 1024)
    assert len(data) <= 1024 * 1024, "entry.png over 1 MiB: %d" % len(data)
    print("stories=%d (hero %d + cards %d + also %d)"
          % (len(HEROES) + len(CARDS) + len(ALSO), len(HEROES), len(CARDS), len(ALSO)))
    print("size=%d sha256=%s" % (len(data), hashlib.sha256(data).hexdigest()))
    print("asserts: PASS")


if __name__ == "__main__":
    main()
