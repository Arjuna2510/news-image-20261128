#!/usr/bin/env python3
"""THE WORLD — Saturday 28 November 2026: one front page, 36 stories.

Draws a 1024x1024 broadsheet PNG. All text is composited here in Pillow;
the three lead illustrations and the map base are AI-generated panels
(assets/*.webp, no text in them) pasted in and cropped. Deterministic:
same inputs -> same bytes (no timestamps, no randomness).
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (26, 26, 26)
MUTED = (90, 86, 76)
RED = (163, 18, 18)
NAVY = (20, 54, 93)
GOLD = (176, 132, 40)
RULE = (26, 26, 26)
FIELD_COLORS = {
    "CONFLICT": (163, 18, 18), "POLITICS": (20, 54, 93),
    "ECONOMY": (32, 96, 64), "MARKETS": (32, 96, 64),
    "DISASTER": (146, 64, 14), "SPORT": (107, 33, 117),
    "TECHNOLOGY": (13, 92, 102), "JUSTICE": (90, 40, 90),
    "SOCIETY": (90, 86, 76), "HEALTH": (158, 44, 84),
}

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt_path, size, width):
    fnt = font(fnt_path, size)
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, fnt_path, size, width, min_size=8):
    """Largest size <= size that fits on one line; returns (font, text)."""
    s = size
    while s > min_size and draw.textlength(text, font=font(fnt_path, s)) > width:
        s -= 1
    return font(fnt_path, s)


def paste_panel(img, path, box, fallback_color, focus="center"):
    """Paste an illustration cropped to fill box, or a flat fallback panel."""
    x0, y0, x1, y1 = box
    tw, th = x1 - x0, y1 - y0
    if path and os.path.exists(path):
        im = Image.open(path).convert("RGB")
        iw, ih = im.size
        scale = max(tw / iw, th / ih)
        im = im.resize((int(iw * scale + 0.5), int(ih * scale + 0.5)),
                       Image.LANCZOS)
        ox = (im.width - tw) // 2
        if focus == "bottom":
            oy = im.height - th
        elif focus == "top":
            oy = 0
        else:
            oy = (im.height - th) // 2
        img.paste(im.crop((ox, oy, ox + tw, oy + th)), (x0, y0))
    else:
        d = ImageDraw.Draw(img)
        d.rectangle(box, fill=fallback_color)
        d.rectangle(box, outline=RULE, width=1)


# ---------------------------------------------------------------- stories
# (num, field, headline, body, tag, source)
LEADS = [
    (1, "DISASTER",
     "Blast beside Afghan school kills 10 children",
     "A depot holding mining explosives blew up beside a middle school in "
     "Asadabad, Kunar, on Saturday morning. Most of the dead were pupils; "
     "about 110 people were hurt. Officials blame carelessness at the depot.",
     "CONFIRMED", "BBC / NPR"),
    (2, "POLITICS",
     "Taiwan votes as China circles the island",
     "The opposition Kuomintang held Taipei and New Taipei in local elections "
     "across 22 cities and counties, while the ruling DPP nearly doubled its "
     "seats. China sent 33 warplanes and 8 warships around the island.",
     "CONFIRMED", "The Guardian"),
    (3, "CONFLICT",
     "Record drone night over Russia and Ukraine",
     "Moscow says it downed 1,246 Ukrainian drones overnight, over 400 bound "
     "for the capital — a claim that could not be verified. Kyiv says it "
     "downed 141 of 162 Russian drones and offered a Black Sea ceasefire.",
     "REPORTED", "Reuters"),
]

CARDS = [
    (4, "CONFLICT", "US disables ship it says tried to breach Iran blockade",
     "CENTCOM says a strike disabled the Palau-flagged Pacific Archer in the "
     "Gulf of Oman — the second such action. Iran says it downed a drone; the "
     "US denies its carrier was hit.", "CONFIRMED", "CBS / CENTCOM"),
    (5, "CONFLICT", "Israeli strike kills two MSF guards in Gaza City",
     "The Israeli military confirmed the Friday-night strike outside a "
     "Doctors Without Borders clinic and called the men Hamas members. MSF "
     "rejected the claim; the WHO condemned the attack.", "CONFIRMED", "MSF / IDF"),
    (6, "POLITICS", "Labor loses Victoria after 12 years",
     "The Liberal-National Coalition won a majority. Premier Ben Carroll "
     "conceded and lost his own seat. Jess Wilson becomes the first woman to "
     "win the Victorian premiership at an election.", "CONFIRMED", "The Guardian"),
    (7, "CONFLICT", "Airstrike on Myanmar wedding kills about 20",
     "Witnesses say about 20 people, including children, died when a strike "
     "hit a wedding venue in a conflict area. A rights group put the toll "
     "at at least 21.", "REPORTED", "Al Jazeera"),
    (8, "POLITICS", "Tribunal rejects Argentina's bid to halt Falklands oil",
     "The sea-law tribunal voted 18–3 that it lacked jurisdiction over "
     "sovereignty, clearing the way for the Sea Lion project. President "
     "Milei vowed arbitration.", "CONFIRMED", "BBC"),
    (9, "ECONOMY", "Germany passes record €556bn budget for 2027",
     "The Bundestag approved the budget 317–260, with €210.4bn in new "
     "borrowing — the second-highest since the war — including €12bn in aid "
     "for Ukraine.", "OFFICIAL", "Bundestag"),
    (10, "SPORT", "Brentford rout United 4–0 on Pochettino's home debut",
     "Callum Wilson scored twice at Old Trafford; Ajer and Schade added late "
     "goals. United sit 19th with one win in 12; Brentford climb to fifth, "
     "their first win there since 1937.", "CONFIRMED", "Reuters"),
    (11, "CONFLICT", "Houthi missile at Riyadh intercepted; Sanaa hit",
     "Saudi defences destroyed a cruise missile aimed at Riyadh and a "
     "ballistic missile fired at the south. Saudi strikes on Sanaa wounded "
     "at least 15; a ship was boarded off Yemen.", "CONFIRMED", "AFP"),
    (12, "POLITICS", "Netanyahu offers Eisenkot first turn as premier",
     "The caretaker prime minister proposed a rotating premiership — two "
     "years each, Eisenkot first — after three weeks of unity talks. "
     "Eisenkot has not accepted.", "REPORTED", "France 24"),
    (13, "MARKETS", "Bitcoin slides below $59,000 as ETFs bleed",
     "Bitcoin traded at $59,222, down 3.7% on the day, with November ETF "
     "outflows at a record $5.78bn. Gold rose to $3,668.50; Brent fell to "
     "$90.84; Shanghai jumped 3.73%.", "CONFIRMED", "CoinPulse"),
]

BRIEFS = [
    (14, "POLITICS", "Zelensky calls Trump–Putin friendship 'strange'",
     "Kyiv urges the US to act.", "REPORTED", "BBC"),
    (15, "POLITICS", "Spain votes tomorrow as the right leads final polls",
     "PP, Vox may win a majority.", "FORECAST", "The Guardian"),
    (16, "POLITICS", "EU leaders fail to agree on the 2028–34 budget",
     "Talks resume in December.", "REPORTED", "CNBC"),
    (17, "ECONOMY", "UK energy bills to rise 26% in January",
     "Gas surge lifts January bills.", "REPORTED", "BBC"),
    (18, "JUSTICE", "Kenyan cult leader convicted over 123 more deaths",
     "29 followers also convicted.", "CONFIRMED", "BBC"),
    (19, "DISASTER", "El Niño rains flood cities in Peru and Ecuador",
     "34 dead; 47,000 affected.", "CONFIRMED", "Al Jazeera"),
    (20, "DISASTER", "Eight killed in Peruvian military helicopter crash",
     "Pilot was the sole survivor.", "CONFIRMED", "BBC"),
    (21, "DISASTER", "At least eight found dead on migrant boat off Canaries",
     "Boat found near the Canaries.", "REPORTED", "NZZ"),
    (22, "DISASTER", "Storms leave 700,000 without power across the US",
     "Parade held after postponement.", "CONFIRMED", "BBC"),
    (23, "DISASTER", "Winter storms wreck shelters across Gaza",
     "1m+ displaced people at risk.", "REPORTED", "UN"),
    (24, "CONFLICT", "Hamas says its chief's son survived Israeli strike",
     "Daughter-in-law also hurt.", "REPORTED", "Al Jazeera"),
    (25, "CONFLICT", "Italy blames Iranian drone for two deaths in Kuwait",
     "UN chief condemned the attack.", "REPORTED", "Al Jazeera"),
    (26, "POLITICS", "Estonia to close its border with Russia on 1 Dec",
     "Crossings shut from 1 Dec.", "OFFICIAL", "Euronews"),
    (27, "POLITICS", "Uganda to pull troops from Lubero in DR Congo",
     "Row over the army chief's threats.", "REPORTED", "France 24"),
    (28, "POLITICS", "South Sudan voter registration closes tonight",
     "Polls follow on 11 Feb 2027.", "REPORTED", "S. Sudan NEC"),
    (29, "SOCIETY", "UN warns hunger will deepen in 16 countries",
     "Sudan and Yemen worst hit.", "OFFICIAL", "FAO / WFP"),
    (30, "POLITICS", "Lula picks banker Trabuco as finance minister",
     "Real fell 1.65% on the news.", "REPORTED", "La Nación"),
    (31, "TECHNOLOGY", "OpenAI countersues Apple over trade secrets",
     "Ex-employee 'stole secrets'.", "REPORTED", "BBC"),
    (32, "TECHNOLOGY", "US Air Force cloud platform reportedly hacked",
     "Pentagon denies any issues.", "REPORTED", "Reuters"),
    (33, "SPORT", "Malinin sets world record in men's short program",
     "Beats Chen's 113.97 from 2022.", "CONFIRMED", "Japan Times"),
    (34, "SPORT", "Wales beat Japan 40–10 to end Nations Championship",
     "Six tries at Twickenham.", "CONFIRMED", "BBC Sport"),
    (35, "SPORT", "Matildas beat Colombia 3–1 in Catley's 150th game",
     "Catley reached 150 caps.", "CONFIRMED", "ABC"),
    (36, "SPORT", "Ipswich hold Aston Villa 2–2 in late kick-off",
     "Villa led twice; Davis levelled.", "CONFIRMED", "Sky Sports"),
]

NUMBERS = [
    ("1,246", "drones Russia says it downed overnight"),
    ("10", "killed in the Kunar school blast"),
    ("$59,222", "Bitcoin, down 3.7% on the day"),
    ("€556bn", "Germany's 2027 budget, passed"),
    ("18–3", "tribunal vote against Argentina"),
    ("114.81", "Malinin's record short-program score"),
]

TIMELINE = [
    ("00:00", "Taiwan polls open in 22 cities and counties"),
    ("02:30", "Russia launches 162 drones at Ukraine"),
    ("04:30", "Blast beside a school in Kunar, Afghanistan"),
    ("08:00", "Taiwan polls close; counting begins"),
    ("13:00", "Bitcoin at $59,222, down 3.7%"),
    ("15:00", "Brentford kick off at Old Trafford"),
    ("17:30", "Ipswich host Aston Villa"),
    ("19:20", "Ipswich 2–2 Villa, full time"),
    ("21:00", "Spain's reflection day ends; voting opens Sunday"),
]

# map pins: (story num, lon, lat) — calibrated linear mapping of the map base
# PIN_NUDGE: (dx, dy) page-px corrections where the projection sits off
PIN_NUDGE = {6: (12, 16), 12: (20, -14)}
PINS = [
    (1, 71.0, 34.5), (2, 121.0, 25.0), (3, 30.5, 50.4), (4, 58.0, 24.0),
    (5, 34.4, 31.5), (6, 145.0, -37.8), (7, 96.0, 21.0), (8, -59.0, -51.7),
    (9, 13.4, 52.5), (11, 46.7, 24.7), (12, 35.2, 31.8),
    (19, -80.6, -5.2), (21, -15.6, 28.3), (33, 139.7, 35.7),
    (36, 1.15, 52.06),
]
REGION_COUNTS = ("EUROPE 11 · ASIA 4 · MIDDLE EAST 7 · AFRICA 4 · "
                 "N. AMERICA 3 · S. AMERICA 4 · OCEANIA 2 · ANTARCTICA 0")

DATE_CHECK_LEFT = [
    "COP31 collapse (24 Nov)", "Huang back at Nvidia (24 Nov)",
    "Uganda Ebola trial announced (Fri 27 Nov)", "JWST red-dot paper (24 Nov)",
    "Denisovan remains (24 Nov)", "Canada Bill 21 ruling (27 Nov)",
    "France outlook cut (24 Nov)", "UK migration 77,000 (26 Nov)",
    "Norse Atlantic bankrupt (27 Nov)", "UK pensions hack (23 Nov)",
]
DATE_CHECK_NEXT = [
    "Spain votes Sun 29 Nov", "Estonia border closes 1 Dec",
    "Serbia vote 27 Dec", "S. Sudan polls 11 Feb 2027",
]


def draw():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = 8, W - 8

    # ---- masthead
    d.text((W // 2, 8), "THE WORLD", font=font(SERIF, 46),
           fill=INK, anchor="ma")
    d.line([(x0, 62), (x1, 62)], fill=RULE, width=2)
    d.line([(x0, 65), (x1, 65)], fill=RULE, width=1)
    d.text((W // 2, 69), "SATURDAY 28 NOVEMBER 2026  ·  36 STORIES  ·  "
           "7 REGIONS  ·  9 FIELDS  ·  ONE DAY, ONE PAGE",
           font=font(SANS_B, 12), fill=INK, anchor="ma")

    # ---- timeline strip  (y 88..134)
    d.text((x0, 88), "THE DAY IN UTC", font=font(SANS_B, 10), fill=RED)
    d.line([(x0, 112), (x1, 112)], fill=MUTED, width=1)
    n = len(TIMELINE)
    for i, (t, txt) in enumerate(TIMELINE):
        cx = x0 + (i + 0.5) * (x1 - x0) / n
        d.ellipse([cx - 3, 109, cx + 3, 115], fill=RED)
        d.text((cx, 98), t, font=font(SANS_B, 9), fill=INK, anchor="ma")
        lines = wrap(d, txt, SANS, 8, 104)
        y = 118
        for ln in lines[:2]:
            d.text((cx, y), ln, font=font(SANS, 8), fill=MUTED, anchor="ma")
            y += 9

    # ---- numbers strip (y 140..182)
    d.line([(x0, 138), (x1, 138)], fill=RULE, width=1)
    cw = (x1 - x0) / 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = x0 + (i + 0.5) * cw
        d.text((cx, 142), num, font=font(SERIF, 21), fill=RED, anchor="ma")
        for j, ln in enumerate(wrap(d, lab, SANS, 8, cw - 12)[:2]):
            d.text((cx, 166 + j * 9), ln, font=font(SANS, 8),
                   fill=MUTED, anchor="ma")
        if i:
            d.line([(x0 + i * cw, 142), (x0 + i * cw, 182)],
                   fill=(200, 192, 176), width=1)
    d.line([(x0, 184), (x1, 184)], fill=RULE, width=1)

    # ---- three illustrated leads (y 188..396)
    colw = 322
    lead_imgs = ["media-generation-lead1-kunar-0-71aca252-cfc4-47a0-abcf-07d9ce1c903f.webp",
                 "media-generation-lead2-taiwan-0-b11a4f12-ecda-44fa-8cc9-d3c6d02e2e06.webp",
                 "media-generation-lead3-drones-0-95f92268-f9a0-41e2-9358-d801fecfae6c.webp"]
    lead_focus = ["center", "bottom", "center"]
    for k, (num, field, head, body, tag, src) in enumerate(LEADS):
        lx = x0 + k * (colw + 8)
        paste_panel(img, os.path.join(ASSETS, lead_imgs[k]),
                    (lx, 188, lx + colw, 300),
                    fallback_color=(210, 200, 180),
                    focus=lead_focus[k])
        d.rectangle([lx, 188, lx + colw, 300], outline=RULE, width=1)
        d.rectangle([lx, 188, lx + 26, 206], fill=RED)
        d.text((lx + 13, 189), str(num), font=font(SANS_B, 13),
               fill=(255, 255, 255), anchor="ma")
        d.text((lx + 32, 190), field, font=font(SANS_B, 10), fill=RED)
        y = 304
        for ln in wrap(d, head, SERIF, 16, colw)[:2]:
            d.text((lx, y), ln, font=font(SERIF, 16), fill=INK)
            y += 19
        for ln in wrap(d, body, SANS, 10, colw)[:3]:
            d.text((lx, y), ln, font=font(SANS, 10), fill=(52, 50, 46))
            y += 12
        d.text((lx, 382), tag + " — " + src, font=font(SANS_B, 9),
               fill=FIELD_COLORS[field])
        if k < 2:
            d.line([(lx + colw + 4, 188), (lx + colw + 4, 392)],
                   fill=(200, 192, 176), width=1)

    # ---- numbered cards 4-13 (y 398..634), two columns x five rows
    d.line([(x0, 398), (x1, 398)], fill=RULE, width=1)
    cardw = 498
    for i, (num, field, head, body, tag, src) in enumerate(CARDS):
        col, row = i % 2, i // 2
        cx = x0 + col * (cardw + 12)
        cy = 404 + row * 46
        d.rectangle([cx, cy + 1, cx + 18, cy + 19], fill=RED)
        d.text((cx + 9, cy + 2), str(num), font=font(SANS_B, 11),
               fill=(255, 255, 255), anchor="ma")
        hf = fit_text(d, head, SANS_B, 12, cardw - 24)
        d.text((cx + 23, cy + 1), head, font=hf, fill=INK)
        for j, ln in enumerate(wrap(d, body, SANS, 10, cardw - 24)[:2]):
            d.text((cx + 23, cy + 15 + j * 11), ln, font=font(SANS, 10),
                   fill=(52, 50, 46))
        d.text((cx + 23, cy + 37), tag + " — " + src,
               font=font(SANS_B, 8), fill=FIELD_COLORS[field])
        if col == 0:
            d.line([(cx + cardw + 6, cy), (cx + cardw + 6, cy + 44)],
                   fill=(200, 192, 176), width=1)
    d.line([(x0, 636), (x1, 636)], fill=RULE, width=1)

    # ---- map (left) + DATE CHECK (right), y 642..848
    map_x0, map_y0, map_w, map_h = x0, 642, 620, 196
    paste_panel(img, os.path.join(
        ASSETS, "media-generation-mapbase-world-0-6dd9a740-4071-4efa-8b31-19d21dfc4dbd.webp"),
        (map_x0, map_y0, map_x0 + map_w, map_y0 + map_h),
        fallback_color=(222, 232, 226))
    d.rectangle([map_x0, map_y0, map_x0 + map_w, map_y0 + map_h],
                outline=RULE, width=1)
    d.text((map_x0 + 6, map_y0 + 4), "WHERE THE DAY HAPPENED",
           font=font(SANS_B, 9), fill=INK)
    # pin mapping calibrated on the map base (see PINS)
    for num, lon, lat in PINS:
        fx = 0.42 + (lon + 17.0) * 0.0025
        fy = 0.26 + (51.5 - lat) * 0.00456
        px = map_x0 + fx * map_w
        py = map_y0 + (fy * 1280 - 70) / 1140 * map_h
        if num in PIN_NUDGE:  # keep pins off neighbours / on the right coast
            dx, dy = PIN_NUDGE[num]
            if num == 12:  # Jerusalem: leader line back to Gaza's pin
                d.line([(px, py), (px + dx - 5, py + dy + 4)], fill=RED, width=1)
            px += dx
            py += dy
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px, py - 5), str(num), font=font(SANS_B, 8),
               fill=(255, 255, 255), anchor="ma")
    d.text((map_x0 + map_w // 2, map_y0 + map_h + 4), REGION_COUNTS,
           font=font(SANS_B, 9), fill=INK, anchor="ma")

    bx0, bx1 = 640, x1
    d.rectangle([bx0, 642, bx1, 848], outline=RED, width=2)
    d.rectangle([bx0, 642, bx1, 664], fill=RED)
    d.text((bx0 + 8, 646), "DATE CHECK — WHAT WE LEFT OUT ON PURPOSE",
           font=font(SANS_B, 11), fill=(255, 255, 255))
    y = 670
    d.text((bx0 + 8, y), "LEFT OUT — older stories, not 28 Nov:",
           font=font(SANS_B, 9), fill=RED)
    y += 13
    for item in DATE_CHECK_LEFT:
        d.text((bx0 + 8, y), "✕  " + item, font=font(SANS, 9), fill=INK)
        y += 10.5
    y += 3
    d.text((bx0 + 8, y), "NOT YET — after 28 Nov:",
           font=font(SANS_B, 9), fill=RED)
    y += 13
    for item in DATE_CHECK_NEXT:
        d.text((bx0 + 8, y), "○  " + item, font=font(SANS, 9), fill=INK)
        y += 10.5

    # ---- briefs 14-36 (y 852..990), two columns
    d.line([(x0, 852), (x1, 852)], fill=RULE, width=1)
    d.text((x0, 856), "THE REST OF THE DAY", font=font(SANS_B, 10), fill=RED)
    bw = 498
    for i, (num, field, head, body, tag, src) in enumerate(BRIEFS):
        col, row = i % 2, i // 2
        bx = x0 + col * (bw + 12)
        by = 870 + row * 10.5
        line = "%s — %s  ·  %s · %s" % (head, body, src, tag)
        f = fit_text(d, line, SANS, 9, bw - 24, min_size=8)
        while d.textlength(line, font=f) > bw - 24 and len(line) > 20:
            line = line[:-2] + "…"
            f = fit_text(d, line, SANS, 9, bw - 24, min_size=8)
        d.text((bx, by), str(num), font=font(SANS_B, 9), fill=RED)
        d.text((bx + 22, by), line, font=f, fill=INK)

    # ---- footer
    d.line([(x0, 992), (x1, 992)], fill=RULE, width=1)
    d.text((W // 2, 996), "SOURCES: AP · Reuters · AFP · BBC · The Guardian "
           "· Al Jazeera · France 24 · CNBC · Yonhap · CBC · ABC Australia "
           "· Japan Times · SCMP · El País · UPI",
           font=font(SANS, 8), fill=MUTED, anchor="ma")
    d.text((W // 2, 1008), "Every story on this page happened, or was first "
           "reported, on Saturday 28 November 2026. Claims a source could "
           "not verify are tagged REPORTED. — THE WORLD, late edition",
           font=font(SANS_B, 8), fill=INK, anchor="ma")
    return img


if __name__ == "__main__":
    out = os.path.join(HERE, "entry.png")
    page = draw()
    page.save(out, optimize=True)
    total = len(LEADS) + len(CARDS) + len(BRIEFS)
    tagged = sum(1 for s in LEADS + CARDS + BRIEFS if s[4] and s[5])
    print("stories:", total, "| tagged:", tagged, "/", total,
          "| bytes:", os.path.getsize(out))
