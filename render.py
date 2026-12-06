#!/usr/bin/env python3
"""Render the front page: Today's News in One Image, Monday 7 December 2026.

Draws a 1024x1024 newspaper front page with Pillow + numpy: masthead, one
lead story with a drawn scene, two mid stories with small scenes, three
columns, and a business/sport/world briefs strip. All stories are real,
reported on Monday 7 December 2026 (AP, Reuters, WSJ, SCMP, Daily Jagran).
"""
import os
import textwrap

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (163, 18, 18)
RULE = (60, 60, 60)
GREY = (90, 86, 78)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_line(draw, text, path, start_size, max_w):
    """Largest bold font size (down to 15) that fits the text on one line."""
    size = start_size
    while size > 15:
        fnt = font(path, size)
        if draw.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 1
    return font(path, 15)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by pixel width."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_w, leading, fill=INK):
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def gradient(w, h, top, bottom):
    """Vertical RGB gradient as a numpy array -> PIL image."""
    t = np.linspace(0, 1, h)[:, None, None]
    top_a = np.array(top, dtype=float)[None, None, :]
    bot_a = np.array(bottom, dtype=float)[None, None, :]
    arr = (top_a * (1 - t) + bot_a * t).astype(np.uint8)
    arr = np.repeat(arr, w, axis=1)
    return Image.fromarray(arr, "RGB")


def scene_gaza(img, box):
    """Dusk skyline with a smoke plume over Gaza City."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sky = gradient(w, h, (232, 164, 96), (122, 74, 74))
    d_img = sky.copy()
    dd = ImageDraw.Draw(d_img)
    # sun low on the horizon
    dd.ellipse([w - 78, h - 108, w - 38, h - 68], fill=(240, 214, 130))
    # building silhouettes
    import random
    rng = random.Random(7)
    bx = 0
    while bx < w:
        bw = rng.randint(28, 52)
        bh = rng.randint(70, 150)
        dd.rectangle([bx, h - bh, bx + bw, h], fill=(52, 42, 44))
        # lit windows
        for _ in range(rng.randint(2, 6)):
            wx = bx + rng.randint(4, max(5, bw - 8))
            wy = h - bh + rng.randint(6, max(7, bh - 12))
            dd.rectangle([wx, wy, wx + 4, wy + 5], fill=(240, 200, 110))
        # minaret on one building
        if rng.random() < 0.3:
            dd.rectangle([bx + bw // 2 - 2, h - bh - 34, bx + bw // 2 + 2, h - bh],
                         fill=(52, 42, 44))
            dd.polygon([(bx + bw // 2 - 6, h - bh - 34),
                        (bx + bw // 2 + 6, h - bh - 34),
                        (bx + bw // 2, h - bh - 46)], fill=(52, 42, 44))
        bx += bw + 2
    # smoke plume rising from the middle building
    for i, (sx, sy, sr) in enumerate([(w // 2 - 10, 26, 26), (w // 2 + 6, 44, 30),
                                      (w // 2 - 2, 66, 34), (w // 2 + 12, 90, 36)]):
        dd.ellipse([sx - sr, sy - sr // 2, sx + sr, sy + sr // 2],
                   fill=(120, 110, 108))
    img.paste(d_img, (x0, y0))
    ImageDraw.Draw(img).rectangle([x0, y0, x1 - 1, y1 - 1],
                                  outline=(40, 40, 40), width=1)


def scene_sea(img, box):
    """Strait of Hormuz: sea, sun, a jet silhouette and a rescue boat."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sea = gradient(w, h, (214, 226, 232), (52, 96, 128))
    d_img = sea.copy()
    dd = ImageDraw.Draw(d_img)
    dd.ellipse([w - 70, 8, w - 34, 44], fill=(245, 222, 150))
    # horizon
    dd.rectangle([0, h - 46, w, h - 44], fill=(30, 60, 80))
    # jet silhouette banking (scaled up, centred left)
    cx, cy = w // 2 - 60, 46
    jx, jy = 1.35, 1.35
    pts = [(cx - 52, cy), (cx + 40, cy - 8), (cx + 58, cy - 2),
           (cx + 40, cy + 4), (cx - 8, cy + 6), (cx - 20, cy + 16),
           (cx - 30, cy + 6)]
    pts = [(cx + (px - cx) * jx, cy + (py - cy) * jy) for px, py in pts]
    dd.polygon(pts, fill=(24, 28, 34))
    # parachute canopy + pilot dot
    px0, py0 = cx + 118, cy + 22
    dd.pieslice([px0, py0, px0 + 34, py0 + 26], 180, 360, fill=(250, 250, 250))
    dd.line([px0 + 2, py0 + 12, px0 + 17, py0 + 34], fill=(250, 250, 250), width=2)
    dd.line([px0 + 32, py0 + 12, px0 + 17, py0 + 34], fill=(250, 250, 250), width=2)
    dd.ellipse([px0 + 13, py0 + 34, px0 + 21, py0 + 42], fill=(20, 20, 20))
    # rescue boat with wake
    bx, by = 26, h - 40
    dd.polygon([(bx, by), (bx + 74, by), (bx + 62, by + 12), (bx + 10, by + 12)],
               fill=(200, 60, 40))
    dd.rectangle([bx + 30, by - 12, bx + 44, by], fill=(200, 60, 40))
    dd.line([bx - 12, by + 14, bx + 88, by + 14], fill=(235, 240, 242), width=2)
    img.paste(d_img, (x0, y0))
    ImageDraw.Draw(img).rectangle([x0, y0, x1 - 1, y1 - 1],
                                  outline=(40, 40, 40), width=1)


def scene_beach(img, box):
    """Bondi Beach: sand, surf and a lifeguard tower at dawn."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    pic = gradient(w, h, (250, 214, 150), (238, 206, 150))
    dd = ImageDraw.Draw(pic)
    # sea band with small wave crests
    dd.rectangle([0, 0, w, 52], fill=(64, 130, 170))
    dd.rectangle([0, 52, w, 58], fill=(240, 244, 246))
    for sx in (90, 190, 300, 400):
        dd.arc([sx, 38, sx + 46, 56], 180, 360, fill=(255, 255, 255), width=2)
    # sun
    dd.ellipse([w - 66, 6, w - 30, 42], fill=(250, 226, 140))
    # lifeguard tower: tall cabin on legs with a slanted roof
    tx = 44
    dd.rectangle([tx + 12, 62, tx + 16, h - 8], fill=(120, 90, 70))
    dd.rectangle([tx + 32, 62, tx + 36, h - 8], fill=(120, 90, 70))
    dd.line([tx + 12, h - 26, tx + 36, h - 44], fill=(120, 90, 70), width=2)
    dd.rectangle([tx + 4, 44, tx + 44, 64], fill=(214, 84, 60))
    dd.polygon([(tx, 44), (tx + 48, 44), (tx + 40, 34), (tx + 8, 34)],
               fill=(180, 60, 44))
    dd.rectangle([tx + 12, 50, tx + 20, 58], fill=(240, 244, 246))
    dd.rectangle([tx + 28, 50, tx + 36, 58], fill=(240, 244, 246))
    # small figures on the sand
    for fx, fc in [(150, (40, 60, 90)), (210, (150, 40, 40)), (330, (40, 90, 60))]:
        dd.ellipse([fx, h - 34, fx + 7, h - 27], fill=fc)
        dd.rectangle([fx + 1, h - 27, fx + 6, h - 12], fill=fc)
    img.paste(pic, (x0, y0))
    ImageDraw.Draw(img).rectangle([x0, y0, x1 - 1, y1 - 1],
                                  outline=(40, 40, 40), width=1)


def build(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 28  # side margin

    # ---- masthead ----
    d.text((W // 2, 14), "THE MONDAY GLOBE", font=font(SERIF_B, 58),
           fill=INK, anchor="ma")
    d.line([(mx, 82), (W - mx, 82)], fill=RULE, width=2)
    d.text((mx, 90), "MONDAY 7 DECEMBER 2026", font=font(SANS_B, 15), fill=INK)
    d.text((W - mx, 90), "WORLD NEWS IN ONE PAGE  •  No. 341", font=font(SANS, 15),
           fill=INK, anchor="ra")
    d.line([(mx, 112), (W - mx, 112)], fill=RULE, width=1)

    # ---- lead story ----
    y = 126
    d.text((mx, y), "LEAD STORY  —  MIDDLE EAST", font=font(SANS_B, 14), fill=RED)
    y += 22
    y = para(d, (mx, y), "Israel strike kills Hamas military chief in Gaza",
             font(SERIF_B, 37), 600, 42)
    y += 4
    y = para(d, (mx, y),
             "Hamas confirmed on Sunday that Nafiz Sobaih, head of its military "
             "wing, was killed in an overnight strike on an apartment block in "
             "Gaza City. Six people died in the strike, including two children, "
             "Gaza health officials said, as the Trump administration's Board of "
             "Peace presses its plan for Hamas to disarm.",
             font(SERIF, 17), 600, 22)
    y += 6
    d.text((mx, y), "Source: AP / Reuters — 7 December 2026",
           font=font(SERIF_I, 14), fill=GREY)
    # lead illustration, right column
    scene_gaza(img, (656, 130, 996, 372))
    d.text((656, 378), "Gaza City at dusk after the overnight strike.",
           font=font(SERIF_I, 13), fill=GREY)

    # ---- rule + row 2: two mid stories ----
    d.line([(mx, 412), (W - mx, 412)], fill=RULE, width=1)
    y2 = 424
    col_w = 470
    # story A: F-16
    scene_sea(img, (mx, y2, mx + col_w, y2 + 108))
    ty = y2 + 116
    d.text((mx, ty), "F-16 DOWN IN THE GULF — PILOT RESCUED",
           font=fit_line(d, "F-16 DOWN IN THE GULF — PILOT RESCUED",
                         SERIF_B, 23, col_w), fill=INK)
    ty += 30
    ty = para(d, (mx, ty),
              "A US F-16 went down near the Strait of Hormuz and its pilot was "
              "rescued by a US drone boat, in good condition. Iran's navy said "
              "it seized an unmanned US vessel in the same waters.",
              font(SERIF, 16), col_w, 20)
    ty += 4
    d.text((mx, ty), "Source: The Wall Street Journal — 7 December 2026",
           font=font(SERIF_I, 13), fill=GREY)
    # story B: Bondi
    bx = W - mx - col_w
    scene_beach(img, (bx, y2, bx + col_w, y2 + 108))
    ty = y2 + 116
    d.text((bx, ty), "BONDI ON ALERT BEFORE ANNIVERSARY",
           font=fit_line(d, "BONDI ON ALERT BEFORE ANNIVERSARY",
                         SERIF_B, 23, col_w), fill=INK)
    ty += 30
    ty = para(d, (bx, ty),
              "Police arrested a man at Bondi Beach ahead of an event marking "
              "the shooting anniversary, as Australia remembers the victims "
              "almost one year on from the attack.",
              font(SERIF, 16), col_w, 20)
    ty += 4
    d.text((bx, ty), "Source: The Daily Jagran — 7 December 2026",
           font=font(SERIF_I, 13), fill=GREY)

    # ---- rule + row 3: three columns ----
    d.line([(mx, 664), (W - mx, 664)], fill=RULE, width=1)
    y3 = 676
    cw = 306
    cols = [
        ("SRI LANKA SMASHES SCAM RING",
         "Police arrested 120 people in a crackdown on a Chinese-backed "
         "scam network operating across the island.",
         "Source: The Daily Jagran — 7 Dec 2026"),
        ("MI6 CHIEF WARNS OF AI PERIL",
         "Britain's spy chief warned of the dangers of artificial "
         "intelligence, and said conflict with Russia is not 'inexorable'.",
         "Source: The Daily Jagran — 7 Dec 2026"),
        ("US AUDITS H-1B VISAS",
         "Washington launched an audit of the H-1B visa and PERM "
         "programmes to weed out fraud in skilled-worker hiring.",
         "Source: The Daily Jagran — 7 Dec 2026"),
    ]
    for i, (head, body, src) in enumerate(cols):
        cx = mx + i * (cw + 24)
        yy = y3
        yy = para(d, (cx, yy), head, font(SERIF_B, 21), cw, 25)
        yy += 2
        yy = para(d, (cx, yy), body, font(SERIF, 15), cw, 19)
        yy += 4
        d.text((cx, yy), src, font=font(SERIF_I, 12), fill=GREY)

    # ---- rule + bottom strip: business / sport / world ----
    d.line([(mx, 858), (W - mx, 858)], fill=RULE, width=1)
    y4 = 870
    briefs = [
        ("BUSINESS", "RBI lifts repo rate to 6%",
         "India's central bank raised its repo rate by 50 basis points "
         "to fight inflation.",
         "Source: Jagran Josh — 7 Dec 2026"),
        ("SPORT", "Canada lift CONCACAF crown",
         "Canada beat Jamaica 3-1 to win a third CONCACAF women's "
         "championship title.",
         "Source: The Daily Jagran — 7 Dec 2026"),
        ("WORLD", "Fujian tunnel fire kills 22",
         "A truck fire in the Jikeng tunnel in Fujian, China, killed "
         "22 people, state media said.",
         "Source: SCMP — 7 Dec 2026"),
    ]
    for i, (label, head, body, src) in enumerate(briefs):
        cx = mx + i * (cw + 24)
        d.text((cx, y4), label, font=font(SANS_B, 12), fill=RED)
        yy = y4 + 18
        yy = para(d, (cx, yy), head, font(SERIF_B, 19), cw, 23)
        yy += 1
        yy = para(d, (cx, yy), body, font(SERIF, 14), cw, 18)
        yy += 3
        d.text((cx, yy), src, font=font(SERIF_I, 12), fill=GREY)

    # ---- footer ----
    d.line([(mx, 990), (W - mx, 990)], fill=RULE, width=1)
    d.text((W // 2, 996),
           "Sources: AP • Reuters • The Wall Street Journal • SCMP • The Daily Jagran — "
           "All stories dated Monday 7 December 2026",
           font=font(SERIF_I, 12), fill=GREY, anchor="ma")

    img.save(out_path, "PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    build(out)
    print("wrote", out, os.path.getsize(out), "bytes")
