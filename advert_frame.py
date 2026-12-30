#!/usr/bin/env python3
"""Evergarde / Briar advert frame (matches the established Facebook adverts).
Usage:
  frame.py <photo|-> <title> <tagline> <variant> [-o out.jpg] [options]
Variants:
  middle   sprig + BRIAR + "at Evergarde Estate", photo in the middle, hours, title, tagline, address (advert-01)
  top      photo on top, sprig BRIAR sprig, sub, title, tagline, hours + address (advert-03)
  special  header, photo, kicker (default THIS WEEK'S SPECIAL), title, big --price, hours + address (advert-02)
  card     text-only event card with the Evergarde logo: title (big), tagline, --lines, hours/address (advert-04)
Options:
  --size square|portrait   1080x1080 (default) or 1080x1350
  --hours "OPEN 10AM – 4PM"  --kicker "..."  --price "R65"  --line "extra line" (repeatable, card/middle)
  --url evergarde.estate/briar (default for BRIAR; "" for none)
  --brand BRIAR  --sub "at Evergarde Estate"  --footer "EVERGARDE ESTATE · 36 MAIN ROAD, HOGSBACK"
  --fill   crop the photo to fill its box (smart crop) instead of showing it whole (default: whole photo, EXIF-rotated)
Never use em dashes in text."""
import sys, os, argparse
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter, ImageStat, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'fonts')
LOGO = os.path.join(HERE, 'logo.png')
SPRIG = os.path.join(HERE, 'sprig.png')
BG = (248, 244, 233); LINE = (214, 205, 190); GREEN = (44, 58, 45); MAUVE = (139, 90, 99)
TEXT = (52, 46, 42); MUTED = (128, 120, 110); SUBC = (150, 82, 88)

def font(kind, size, wght):
    f = {'serif': 'CormorantGaramond[wght].ttf', 'italic': 'CormorantGaramond-Italic[wght].ttf', 'sans': 'Jost[wght].ttf'}[kind]
    ft = ImageFont.truetype(os.path.join(FONTS, f), size)
    try: ft.set_variation_by_axes([wght])
    except Exception: pass
    return ft

def tw(d, s, f, track=0):
    if not s: return 0
    return d.textlength(s, font=f) + track * (len(s) - 1)

def draw_text(d, cx, y, s, f, fill, track=0):
    """centered text with letter tracking; y = top. returns height used"""
    w = tw(d, s, f, track); x = cx - w / 2
    asc, desc = f.getmetrics()
    if track == 0:
        d.text((x, y), s, font=f, fill=fill)
    else:
        for ch in s:
            d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + track
    return asc + desc

def wrap(d, s, f, maxw):
    words, lines, cur = s.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if tw(d, t, f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def fit_lines(d, s, kind, size, wght, maxw, maxlines, minsize):
    while True:
        f = font(kind, size, wght); ls = wrap(d, s, f, maxw)
        if len(ls) <= maxlines or size <= minsize: return f, ls
        size -= 2

def load_photo(p):
    im = Image.open(p); im = ImageOps.exif_transpose(im)
    return trim_edges(im.convert('RGB'))

def trim_edges(im, maxfrac=0.06):
    """remove thin light/flat strips left on the edges by earlier crops (old frames, cream slivers)"""
    g = ImageOps.grayscale(im); w, h = g.size; px = g.load()
    def flat_light(vals):
        m = sum(vals) / len(vals)
        return m > 200 and max(vals) - min(vals) < 90
    def row(y): return [px[x, y] for x in range(0, w, 3)]
    def col(x): return [px[x, y] for y in range(0, h, 3)]
    t = 0
    while t < h * maxfrac and flat_light(row(t)): t += 1
    b = h
    while h - b < h * maxfrac and flat_light(row(b - 1)): b -= 1
    l = 0
    while l < w * maxfrac and flat_light(col(l)): l += 1
    r = w
    while w - r < w * maxfrac and flat_light(col(r - 1)): r -= 1
    if (t, b, l, r) != (0, h, 0, w):
        pad = 2  # take a couple of pixels more to clear any anti-aliased edge
        im = im.crop((l + (pad if l else 0), t + (pad if t else 0), r - (pad if r < w else 0), b - (pad if b < h else 0)))
    return im

def smart_crop(im, tw_, th_):
    """crop to aspect tw/th keeping the busiest (most detailed) region"""
    w, h = im.size; ta = tw_ / th_
    if abs(w / h - ta) < 0.01: return im
    small = im.copy(); small.thumbnail((300, 300)); sw, sh = small.size
    edges = small.convert('L').filter(ImageFilter.FIND_EDGES)
    if w / h > ta:   # too wide: choose x
        cw = int(sh * ta); best, bx = -1, 0
        for x in range(0, sw - cw + 1, max(1, (sw - cw) // 30 or 1)):
            v = ImageStat.Stat(edges.crop((x, 0, x + cw, sh))).sum[0]
            cen = 1 - abs((x + cw / 2) - sw / 2) / sw * 0.6
            if v * cen > best: best, bx = v * cen, x
        X = int(bx * w / sw); W = int(h * ta); return im.crop((X, 0, min(w, X + W), h))
    else:            # too tall: choose y
        ch = int(sw / ta); best, by = -1, 0
        for y in range(0, sh - ch + 1, max(1, (sh - ch) // 30 or 1)):
            v = ImageStat.Stat(edges.crop((0, y, sw, y + ch))).sum[0]
            cen = 1 - abs((y + ch / 2) - sh * 0.45) / sh * 0.6
            if v * cen > best: best, by = v * cen, y
        Y = int(by * h / sh); H = int(w / ta); return im.crop((0, Y, w, min(h, Y + H)))

def place_photo(canvas, im, box, fill, valign='center'):
    """box = (x0,y0,x1,y1). whole photo fitted (default) or smart-cropped fill. returns used box"""
    x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0
    if fill:
        im = smart_crop(im, bw, bh).resize((bw, bh), Image.LANCZOS); px, py = x0, y0
    else:
        s = min(bw / im.width, bh / im.height); nw, nh = int(im.width * s), int(im.height * s)
        im = im.resize((nw, nh), Image.LANCZOS); px, py = x0 + (bw - nw) // 2, (y0 if valign == 'top' else y0 + (bh - nh) // 2)
    canvas.paste(im, (px, py)); return (px, py, px + im.width, py + im.height)

def frame_lines(d, W, H, m):
    d.rectangle((m, m, W - m, H - m), outline=LINE, width=2)
    d.rectangle((m + 10, m + 10, W - m - 10, H - m - 10), outline=LINE, width=1)

EMBLEM = {'path': SPRIG, 'scale': 1.0}

def sprig(canvas, cx, y, h):
    # the small emblem above or beside the brand: leaf sprig by default, rosehip for ROSEHIP
    if EMBLEM['scale'] != 1.0:
        big = h * EMBLEM['scale']; y = y - (big - h) * 0.6; h = big
    sp = Image.open(EMBLEM['path']).convert('RGBA'); s = h / sp.height
    sp = sp.resize((max(1, int(sp.width * s)), int(h)), Image.LANCZOS)
    canvas.paste(sp, (int(cx - sp.width / 2), int(y)), sp); return sp.width

def logo(canvas, cx, y, w):
    lg = Image.open(LOGO).convert('L'); s = w / lg.width
    lg = lg.resize((int(w), int(lg.height * s)), Image.LANCZOS)
    # trim white margins
    bbox = ImageOps.invert(lg).point(lambda v: 255 if v > 40 else 0).getbbox()
    if bbox: lg = lg.crop(bbox)
    alpha = lg.point(lambda v: 0 if v > 225 else min(255, int((225 - v) * 1.25)))
    ink = Image.new('RGBA', lg.size, GREEN + (0,)); ink.putalpha(alpha)
    canvas.paste(ink, (int(cx - lg.width / 2), int(y)), ink); return lg.height

def build(a):
    W = 1080; H = 1350 if a.size == 'portrait' else 1080; cx = W // 2
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    m = 34; frame_lines(d, W, H, m)
    inner = 90                      # side margin for photo
    maxw = W - 2 * inner - 20
    hours = a.hours; footer = a.footer
    fs_k = font('sans', 23, 450); fs_f = font('sans', 19, 400)
    photo = load_photo(a.photo) if a.photo and a.photo != '-' else None
    v = a.variant
    if v in ('middle', 'special'):
        y = 66
        sprig(im, cx, y, 54); y += 62
        f_b = font('serif', 70, 500); y += draw_text(d, cx, y, a.brand, f_b, GREEN, track=18) - 8
        f_s = font('italic', 30, 500); y += draw_text(d, cx, y, a.sub, f_s, SUBC) + 14
        # bottom text block measure
        f_t, tl = fit_lines(d, a.title, 'italic', 44, 500, maxw, 2, 32)
        f_g, gl = fit_lines(d, a.tagline, 'italic', 31, 400, maxw, 2, 24) if a.tagline else (None, [])
        lh_t = sum(f_t.getmetrics()); lh_g = sum(f_g.getmetrics()) if f_g else 0
        f_p = font('serif', 66, 600)
        block = 40 + lh_t * len(tl) + (lh_g * len(gl) + 6 if gl else 0) + 30 + 60 + 20
        if v == 'special': block += 80 if a.price else 0
        y1 = H - m - 20 - block
        pb = place_photo(im, photo, (inner, y, W - inner, y1), a.fill, 'top') if photo else (inner, y, W - inner, y)
        y = pb[3] + 34
        if v == 'special':
            y += draw_text(d, cx, y, (a.kicker or "THIS WEEK'S SPECIAL").upper(), fs_k, MAUVE, track=6) + 4
            for l in tl: y += draw_text(d, cx, y, l, f_t, TEXT)
            for l in gl: y += draw_text(d, cx, y, l, f_g, MUTED)
            if a.price: y += 4; y += draw_text(d, cx, y, a.price, f_p, GREEN) - 4
            y += 6; draw_text(d, cx, y, (hours + '  ·  ' + footer.split('·')[-1].strip()).upper() if footer else hours.upper(), fs_f, MUTED, track=4)
        else:
            y += draw_text(d, cx, y, (a.kicker or hours).upper(), fs_k, MAUVE, track=7) + 2
            for l in tl: y += draw_text(d, cx, y, l, f_t, TEXT)
            for l in gl: y += draw_text(d, cx, y, l, f_g, MUTED)
            for l in a.line: y += draw_text(d, cx, y, l, f_g or font('italic', 28, 400), MUTED)
            y += 8; draw_text(d, cx, y, footer.upper(), fs_f, MUTED, track=5)
    elif v == 'top':
        f_t, tl = fit_lines(d, a.title, 'italic', 42, 500, maxw, 2, 30)
        f_g, gl = fit_lines(d, a.tagline, 'italic', 30, 400, maxw, 2, 24) if a.tagline else (None, [])
        lh_t = sum(f_t.getmetrics()); lh_g = sum(f_g.getmetrics()) if f_g else 0
        block = 30 + 60 + 44 + 18 + lh_t * len(tl) + lh_g * len(gl) + 60
        y0 = m + 26; y1 = H - m - 26 - block
        pb = place_photo(im, photo, (m + 26, y0, W - m - 26, y1), a.fill) if photo else (0, y0, 0, y0)
        y = pb[3] + 28
        f_b = font('serif', 58, 500); bw = tw(d, a.brand, f_b, 14)
        draw_text(d, cx, y, a.brand, f_b, GREEN, track=14)
        sprig(im, cx - bw / 2 - 40, y + 6, 46); sprig(im, cx + bw / 2 + 40, y + 6, 46)
        y += sum(f_b.getmetrics()) - 8
        f_s = font('italic', 28, 500); y += draw_text(d, cx, y, a.sub, f_s, SUBC) + 10
        for l in tl: y += draw_text(d, cx, y, l, f_t, TEXT)
        for l in gl: y += draw_text(d, cx, y, l, f_g, MUTED)
        y += 14; draw_text(d, cx, y, (hours + '  ·  ' + footer.split('·')[-1].strip()).upper(), fs_f, MUTED, track=5)
    elif v == 'card':
        draw_text(d, cx, m + 46, 'EVERGARDE ESTATE  ·  HOGSBACK', fs_f, TEXT, track=6)
        f_t0, tl0 = fit_lines(d, a.title, 'serif', 60, 600, maxw, 2, 40)
        est = 230 + 120 + 56 + 34 + sum(f_t0.getmetrics()) * len(tl0) + (48 if a.tagline else 0) + 40 * len(a.line)
        y = max(m + 100, (H - est) // 2 - 10)
        y += logo(im, cx, y, 300 if H > 1100 else 260) + 26
        f_b = font('serif', 104, 600); y += draw_text(d, cx, y, a.brand.title() if a.brand.isupper() else a.brand, f_b, GREEN) - 14
        f_s = font('italic', 38, 500); y += draw_text(d, cx, y, a.sub if a.sub != 'at Evergarde Estate' else 'garden café', f_s, SUBC) + 34
        f_t, tl = fit_lines(d, a.title, 'serif', 60, 600, maxw, 2, 40)
        for l in tl: y += draw_text(d, cx, y, l, f_t, TEXT)
        if a.tagline: y += 4; y += draw_text(d, cx, y, a.tagline, font('sans', 30, 500), TEXT)
        for l in a.line: y += draw_text(d, cx, y, l, font('italic', 28, 400), MUTED)
        draw_text(d, cx, H - m - 82, hours if hours else '', font('sans', 26, 500), TEXT)
        draw_text(d, cx, H - m - 48, footer.split('·')[-1].strip() if footer else '', font('sans', 20, 400), MUTED)
    else:
        sys.exit('unknown variant: ' + v)
    if v in ('middle', 'special'):
        # centre the whole stack vertically inside the frame (photo kept whole, so heights vary)
        mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).rectangle((m + 14, m + 14, W - m - 14, H - m - 14), fill=255)
        delta = ImageOps.grayscale(ImageChops.difference(im, Image.new('RGB', (W, H), BG)))
        bb = Image.composite(delta.point(lambda x: 255 if x > 18 else 0), Image.new('L', (W, H), 0), mask).getbbox()
        if bb:
            top, bot = bb[1], bb[3]; space = (H - 2 * m) - (bot - top); want = m + space // 2
            if abs(want - top) > 6:
                content = im.crop((m + 14, top, W - m - 14, bot))
                out = Image.new('RGB', (W, H), BG); out.paste(content, (m + 14, want))
                frame_lines(ImageDraw.Draw(out), W, H, m); im = out
    if getattr(a, 'theme', None) == 'kids-festive':
        ov = os.path.join(HERE, 'kids-festive-%s.png' % ('portrait' if H > W else 'square'))
        if os.path.exists(ov):
            o = Image.open(ov).convert('RGBA').resize((W, H))
            im = Image.alpha_composite(im.convert('RGBA'), o).convert('RGB')
    if a.url:
        # web address set into the bottom border, readable on a phone
        d = ImageDraw.Draw(im); f_u = font('sans', 30, 500)
        uw = int(tw(d, a.url, f_u, 3)); pad = 22
        d.rectangle((W // 2 - uw // 2 - pad, H - m - 20, W // 2 + uw // 2 + pad, H - m + 18), fill=BG)
        hgt = sum(f_u.getmetrics())
        draw_text(d, W // 2, H - m - hgt // 2 - 2, a.url, f_u, GREEN, track=3)
    return im

# ---------- elegant layouts (30 Dec): arch, journal, menucard ----------
SAGE = (110, 132, 108); PAPER = (243, 236, 220)

def _script(size):
    return ImageFont.truetype(os.path.join(FONTS, 'PinyonScript-Regular.ttf'), size)

def _asset(name, h):
    # NOTE (Catherine, 30 Dec): the logo is ALWAYS the established Briar leaf sprig (sprig.png), never redrawn.
    # rose-mark.png / rose-stem.png are decoration only and must never sit in the logo spot.
    im = Image.open(name if os.path.isabs(name) else os.path.join(HERE, name)).convert('RGBA')
    return im.resize((max(1, int(im.width * h / im.height)), int(h)), Image.LANCZOS)

def _cover(im, w, h):
    s = max(w / im.width, h / im.height)
    r = im.resize((int(im.width * s + 0.5), int(im.height * s + 0.5)), Image.LANCZOS)
    x = (r.width - w) // 2; y = (r.height - h) // 2
    return r.crop((x, y, x + w, y + h))

def _url_line(d, W, H, S, url, col):
    if url:
        draw_text(d, W // 2, H - 66 * S, url, font('sans', 26 * S, 500), col, track=3 * S)

def build_elegant(a):
    S = 2
    W, H = (1080, 1350) if a.size == 'portrait' else (1080, 1080)
    W *= S; H *= S; cx = W // 2; extra = (H - 1080 * S)
    v = a.variant
    photo = load_photo(a.photo) if a.photo not in ('-', '') else None
    if v == 'journal':
        im = Image.new('RGB', (W, H), PAPER)
        # faint paper grain
        import random
        rnd = random.Random(7); g = Image.new('L', (W // 8, H // 8))
        g.putdata([128 + rnd.randint(-6, 6) for _ in range(g.width * g.height)])
        g = g.resize((W, H), Image.BICUBIC)
        im = Image.composite(Image.new('RGB', (W, H), (236, 228, 210)), im, g.point(lambda p: max(0, (p - 120) * 6)))
    else:
        im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)

    if v == 'arch':
        d.rectangle((34 * S, 34 * S, W - 34 * S, H - 34 * S), outline=LINE, width=2 * S)
        mk = _asset(EMBLEM['path'], 62 * S); im.paste(mk, (cx - mk.width // 2, 70 * S), mk)
        draw_text(d, cx, 140 * S, a.brand, font('serif', 34 * S, 500), GREEN, track=12 * S)
        aw, ah = 470 * S, 530 * S + int(extra * 0.8); ax0 = cx - aw // 2; ay0 = 192 * S
        mask = Image.new('L', (aw, ah), 0); md = ImageDraw.Draw(mask)
        md.ellipse((0, 0, aw, aw), fill=255); md.rectangle((0, aw // 2, aw, ah), fill=255)
        if photo is not None:
            im.paste(_cover(photo, aw, ah), (ax0, ay0), mask)
        g = 14 * S
        d.arc((ax0 - g, ay0 - g, ax0 + aw + g, ay0 + aw + g), 180, 360, fill=SAGE, width=2 * S)
        d.line((ax0 - g, ay0 + aw // 2, ax0 - g, ay0 + ah + g), fill=SAGE, width=2 * S)
        d.line((ax0 + aw + g, ay0 + aw // 2, ax0 + aw + g, ay0 + ah + g), fill=SAGE, width=2 * S)
        d.line((ax0 - g, ay0 + ah + g, ax0 + aw + g, ay0 + ah + g), fill=SAGE, width=2 * S)
        y = ay0 + ah + g + 30 * S
        if a.kicker:
            y += draw_text(d, cx, y, a.kicker.upper(), font('sans', 22 * S, 500), MAUVE, track=6 * S) + 6 * S
        ft, tl = fit_lines(d, a.title, 'serif', 54 * S, 500, 860 * S, 1, 40 * S)
        for l in tl: y += draw_text(d, cx, y, l, ft, GREEN) - 4 * S
        if a.tagline:
            fi, ls = fit_lines(d, a.tagline, 'italic', 28 * S, 500, 820 * S, 2, 22 * S)
            for l in ls: y += draw_text(d, cx, y, l, fi, TEXT) - 6 * S
        y += 6 * S
        bits = [b for b in (a.price, a.hours) if b]
        if bits:
            draw_text(d, cx, y, '   ·   '.join(bits).upper(), font('sans', 22 * S, 500), MUTED, track=4 * S)
        _url_line(d, W, H, S, a.url, GREEN)

    elif v == 'journal':
        # tilted print with soft shadow
        pw, ph = 600 * S, 450 * S + extra // 3; b = 18 * S
        pr = Image.new('RGB', (pw + 2 * b, ph + 2 * b + 26 * S), (252, 250, 245))
        if photo is not None: pr.paste(_cover(photo, pw, ph), (b, b))
        ang = -3
        sh = Image.new('L', (pr.width + 80 * S, pr.height + 80 * S), 0)
        ImageDraw.Draw(sh).rectangle((40 * S, 40 * S, 40 * S + pr.width, 40 * S + pr.height), fill=110)
        sh = sh.rotate(ang, resample=Image.BICUBIC, expand=True).filter(ImageFilter.GaussianBlur(14 * S))
        prr = pr.convert('RGBA').rotate(ang, resample=Image.BICUBIC, expand=True)
        px = cx - prr.width // 2 - 40 * S; py = 70 * S
        im.paste((150, 135, 110), (px + 10 * S - 40 * S + 40 * S, py + 16 * S), sh)
        im.paste(prr, (px, py), prr)
        st = _asset('rose-stem.png', 300 * S); im.paste(st, (W - st.width - 40 * S, H - st.height - 60 * S), st)
        st2 = _asset(EMBLEM['path'], 62 * S); im.paste(st2, (W - 140 * S, 100 * S), st2)
        d = ImageDraw.Draw(im)
        y = py + prr.height + 8 * S
        if a.kicker:
            y += draw_text(d, cx - 40 * S, y, a.kicker.upper(), font('sans', 20 * S, 500), MAUVE, track=6 * S) + 4 * S
        fs = _script(78 * S)
        while d.textlength(a.title, font=fs) > 760 * S and fs.size > 46 * S: fs = _script(fs.size - 4 * S)
        y += draw_text(d, cx - 40 * S, y, a.title, fs, GREEN) - 10 * S
        if a.tagline:
            fi, ls = fit_lines(d, a.tagline, 'italic', 27 * S, 500, 700 * S, 2, 21 * S)
            for l in ls: y += draw_text(d, cx - 40 * S, y, l, fi, TEXT) - 6 * S
        y += 8 * S
        if a.price:
            y += draw_text(d, cx - 40 * S, y, a.price, font('serif', 46 * S, 600), GREEN) - 2 * S
        if a.hours:
            draw_text(d, cx - 40 * S, y, (a.brand + ' at Evergarde Estate  ·  ' + a.hours).upper(), font('sans', 19 * S, 500), MUTED, track=4 * S)
        _url_line(d, W, H, S, a.url, GREEN)

    elif v == 'menucard':
        m1, m2 = 56 * S, 68 * S
        d.rectangle((m1, m1, W - m1, H - m1), outline=GREEN, width=2 * S)
        d.rectangle((m2, m2, W - m2, H - m2), outline=GREEN, width=1 * S)
        def orn(y):
            d.line((cx - 150 * S, y, cx - 18 * S, y), fill=SAGE, width=2 * S)
            d.line((cx + 18 * S, y, cx + 150 * S, y), fill=SAGE, width=2 * S)
            d.polygon([(cx, y - 8 * S), (cx + 8 * S, y), (cx, y + 8 * S), (cx - 8 * S, y)], outline=SAGE, width=2 * S)
        y = 100 * S + extra // 3
        mk = _asset(EMBLEM['path'], 50 * S); im.paste(mk, (cx - mk.width // 2, y), mk); y += mk.height + 8 * S
        y += draw_text(d, cx, y, a.brand, font('serif', 40 * S, 500), GREEN, track=14 * S) - 4 * S
        y += draw_text(d, cx, y, a.sub, font('italic', 26 * S, 500), SUBC) + 18 * S
        orn(y); y += 30 * S
        if a.kicker:
            y += draw_text(d, cx, y, a.kicker, font('italic', 32 * S, 500), MAUVE) + 2 * S
        ft, tl = fit_lines(d, a.title, 'serif', 60 * S, 500, 800 * S, 2, 42 * S)
        for l in tl: y += draw_text(d, cx, y, l, ft, GREEN) - 6 * S
        y += 16 * S
        if photo is not None:
            dmt = 300 * S + extra // 3
            ph = _cover(photo, dmt, dmt); mk = Image.new('L', (dmt, dmt), 0); ImageDraw.Draw(mk).ellipse((0, 0, dmt, dmt), fill=255)
            im.paste(ph, (cx - dmt // 2, y), mk)
            d.ellipse((cx - dmt // 2 - 10 * S, y - 10 * S, cx + dmt // 2 + 10 * S, y + dmt + 10 * S), outline=SAGE, width=2 * S)
            y += dmt + 34 * S
        if a.tagline:
            fi, ls = fit_lines(d, a.tagline, 'italic', 28 * S, 500, 760 * S, 2, 22 * S)
            for l in ls: y += draw_text(d, cx, y, l, fi, TEXT) - 6 * S
        y += 12 * S
        if a.price:
            fp = font('serif', 50 * S, 600); fl = font('sans', 20 * S, 500)
            label = (a.line[0] if a.line else 'By the slice').upper()
            lw_ = tw(d, label, fl, 4 * S); pw_ = d.textlength(a.price, font=fp); gap = 300 * S
            x0 = cx - (lw_ + gap + pw_) // 2
            asc = fp.getmetrics()[0]; base = y + asc
            la = fl.getmetrics()[0]
            xx = x0
            for ch in label: d.text((xx, base - la - 4 * S), ch, font=fl, fill=MUTED); xx += d.textlength(ch, font=fl) + 4 * S
            dx = xx + 14 * S
            while dx < x0 + lw_ + gap - 14 * S:
                d.ellipse((dx, base - 10 * S, dx + 4 * S, base - 6 * S), fill=LINE); dx += 14 * S
            d.text((x0 + lw_ + gap, y), a.price, font=fp, fill=GREEN)
            y += asc + fp.getmetrics()[1] + 6 * S
        if a.hours:
            draw_text(d, cx, y, a.hours.upper(), font('sans', 20 * S, 500), MUTED, track=5 * S)
        if a.url:
            fu = font('sans', 24 * S, 500); uw = tw(d, a.url, fu, 3 * S)
            d.rectangle((cx - uw // 2 - 20 * S, H - m2 - 18 * S, cx + uw // 2 + 20 * S, H - m1 + 18 * S), fill=BG)
            draw_text(d, cx, H - m1 - sum(fu.getmetrics()) // 2 - 4 * S, a.url, fu, GREEN, track=3 * S)
    elif v == 'split':
        portrait = H > W
        if portrait:
            box = (0, 0, W, int(H * 0.56)); px0, py0, pw, ph = 0, 0, W, int(H * 0.56)
            tx0, ty0, tw_, th_ = 0, ph, W, H - ph
        else:
            pw, ph = int(W * 0.5), H; px0, py0 = 0, 0
            tx0, ty0, tw_, th_ = pw, 0, W - pw, H
        if photo is not None: im.paste(_cover(photo, pw, ph), (px0, py0))
        # fine sage rule along the seam and a thin inner border on the text panel
        if portrait: d.line((40 * S, ph + 22 * S, W - 40 * S, ph + 22 * S), fill=SAGE, width=2 * S)
        else: d.line((pw + 22 * S, 40 * S, pw + 22 * S, H - 40 * S), fill=SAGE, width=2 * S)
        pcx = tx0 + tw_ // 2; maxw = tw_ - 120 * S
        # measure the block so it sits centred in the panel
        def block(draw, y0, dry):
            y = y0
            mk = _asset(EMBLEM['path'], 58 * S)
            if not dry: im.paste(mk, (pcx - mk.width // 2, y), mk)
            y += mk.height + 10 * S
            y += (draw_text(draw, pcx, y, a.brand, font('serif', 32 * S, 500), GREEN, track=12 * S) if not dry else 40 * S) - 4 * S
            fs = font('italic', 22 * S, 500)
            y += (draw_text(draw, pcx, y, a.sub, fs, SUBC) if not dry else sum(fs.getmetrics())) + 26 * S
            if a.kicker:
                fk = font('sans', 20 * S, 500)
                y += (draw_text(draw, pcx, y, a.kicker.upper(), fk, MAUVE, track=6 * S) if not dry else sum(fk.getmetrics())) + 8 * S
            ft, tl = fit_lines(draw, a.title, 'serif', 56 * S, 500, maxw, 3, 38 * S)
            for l in tl: y += (draw_text(draw, pcx, y, l, ft, GREEN) if not dry else sum(ft.getmetrics())) - 8 * S
            y += 10 * S
            if a.tagline:
                fi, ls = fit_lines(draw, a.tagline, 'italic', 27 * S, 500, maxw, 4, 21 * S)
                for l in ls: y += (draw_text(draw, pcx, y, l, fi, TEXT) if not dry else sum(fi.getmetrics())) - 6 * S
            y += 16 * S
            if a.price:
                fp = font('serif', 50 * S, 600)
                y += (draw_text(draw, pcx, y, a.price, fp, GREEN) if not dry else sum(fp.getmetrics()))
            if a.hours:
                fh = font('sans', 19 * S, 500)
                y += (draw_text(draw, pcx, y, a.hours.upper(), fh, MUTED, track=5 * S) if not dry else sum(fh.getmetrics()))
            return y - y0
        hgt = block(d, 0, True)
        area_top = ty0 + (40 * S if portrait else 0); area_h = th_ - (40 * S if portrait else 0) - 70 * S
        block(d, area_top + max(20 * S, (area_h - hgt) // 2), False)
        if a.url:
            draw_text(d, pcx, H - 60 * S, a.url, font('sans', 24 * S, 500), GREEN, track=3 * S)
    return im.resize((W // S, H // S), Image.LANCZOS)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('photo'); ap.add_argument('title'); ap.add_argument('tagline'); ap.add_argument('variant', help='middle | top | special | card | arch | journal | menucard | split')
    ap.add_argument('-o', '--out', default='out.jpg')
    ap.add_argument('--size', default='square', choices=['square', 'portrait'])
    ap.add_argument('--hours', default='Open 10am – 4pm')
    ap.add_argument('--kicker', default=''); ap.add_argument('--price', default='')
    ap.add_argument('--line', action='append', default=[])
    ap.add_argument('--brand', default='BRIAR'); ap.add_argument('--sub', default=None, help='default: at Evergarde Estate (ROSEHIP: Gifts at Evergarde Estate)')
    ap.add_argument('--emblem', default=None, help='PNG to use instead of the leaf sprig; ROSEHIP defaults to rosehip-emblem.png')
    ap.add_argument('--footer', default='Evergarde Estate · 36 Main Road, Hogsback')
    ap.add_argument('--fill', action='store_true')
    ap.add_argument('--theme', default=None, choices=[None, 'kids-festive'], help='kids-festive: fine line-art border (stars, holly, roses, teddy, bunny) in the brand palette')
    ap.add_argument('--url', default=None, help='web address in the bottom border; Briar adverts default to evergarde.estate/briar, use --url "" for none')
    a = ap.parse_args()
    B = a.brand.upper()
    if a.sub is None:
        a.sub = 'Gifts at Evergarde Estate' if B == 'ROSEHIP' else 'at Evergarde Estate'
    if a.url is None:
        a.url = {'BRIAR': 'evergarde.estate/briar', 'ROSEHIP': 'evergarde.estate'}.get(B, '')
    if a.emblem is None and B == 'ROSEHIP':
        a.emblem = os.path.join(HERE, 'rosehip-emblem.png')
    if a.emblem:
        EMBLEM['path'] = a.emblem; EMBLEM['scale'] = 1.45
    for s in [a.title, a.tagline, a.kicker, a.price, a.hours] + a.line:
        if '—' in s: sys.exit('no em dashes please')
    im = build_elegant(a) if a.variant in ('arch', 'journal', 'menucard', 'split') else build(a)
    if a.out.lower().endswith('.png'): im.save(a.out)
    else: im.save(a.out, quality=92, subsampling=0)
    print(a.out)

if __name__ == '__main__':
    main()
