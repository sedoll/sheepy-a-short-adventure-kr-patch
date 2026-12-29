# -*- coding: utf-8 -*-
import json, os, sys, math, zipfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SCRATCH = r'C:\Users\donha\AppData\Roaming\orca\agy-sessions\1b16cbab7c7391ec1d70e24221196ad5\brain\d044b504-fd3a-4396-8cf5-3141d60fe1cb\scratch'
GAME_DIR = r'D:\SteamLibrary\steamapps\common\Sheepy A Short Adventure'
PKG_PATH = os.path.join(GAME_DIR, 'package.nw')
PKG_BAK = os.path.join(GAME_DIR, 'package.nw.bak')
FONT_PATH = os.path.join(SCRATCH, 'DungGeunMo.ttf')
OUT_IMG_DIR = os.path.join(SCRATCH, 'kr_images')
os.makedirs(OUT_IMG_DIR, exist_ok=True)

sys.path.insert(0, SCRATCH)
from translations_kr import KR_TRANSLATIONS

# ---------------------------------------------------------
# 1. Helper: Extract original icon glyphs (ⓎⓧⒺ♡ and CJK/Latin lang names)
# ---------------------------------------------------------
def extract_original_glyphs(orig_img, cw, ch, cset, chars_to_extract):
    """Return dict char -> RGBA PIL Image (cw x ch) cropped from original atlas."""
    cols = orig_img.width // cw
    result = {}
    for ch_want in chars_to_extract:
        idx = cset.find(ch_want)
        if idx != -1:
            gx = (idx % cols) * cw
            gy = (idx // cols) * ch
            if gy + ch <= orig_img.height:
                result[ch_want] = orig_img.crop((gx, gy, gx + cw, gy + ch))
    return result

# ---------------------------------------------------------
# 2. Helper: Build a crisp pixel SpriteFont atlas with glow
# ---------------------------------------------------------
def build_spritefont_atlas(
    chars,
    font_size,
    cell_w,
    cell_h,
    glow_color=None,     # None, (255,255,255), (0,204,255), (0,0,0)
    glow_radius=2.0,
    glow_strength=1.0,
    special_glyphs=None, # dict char -> PIL Image (already sized/styled or white mask)
    max_cols=32
):
    """
    Render all chars in `chars` using DungGeunMo.ttf into a PNG atlas.
    Returns (PIL.Image, charset_str, spacing_json_str).
    """
    font = ImageFont.truetype(FONT_PATH, font_size)
    # Deduplicate while preserving order
    seen = set()
    unique_chars = []
    for c in chars:
        if c not in seen and c not in ('\n', '\r', '\t'):
            seen.add(c)
            unique_chars.append(c)

    n = len(unique_chars)
    cols = min(max_cols, max(1, math.ceil(math.sqrt(n))))
    rows = math.ceil(n / cols)
    atlas_w = cols * cell_w
    atlas_h = rows * cell_h

    atlas = Image.new('RGBA', (atlas_w, atlas_h), (0, 0, 0, 0))
    width_buckets = {}

    for idx, ch in enumerate(unique_chars):
        gx = (idx % cols) * cell_w
        gy = (idx // cols) * cell_h

        # Use preserved special glyph if provided (e.g. ⓎⓧⒺ♡ or non-Korean lang names)
        if special_glyphs and ch in special_glyphs:
            gimg = special_glyphs[ch]
            # Resize/center into cell_w x cell_h
            cell = Image.new('RGBA', (cell_w, cell_h), (0, 0, 0, 0))
            ox = (cell_w - gimg.width) // 2
            oy = (cell_h - gimg.height) // 2
            cell.alpha_composite(gimg, (ox, oy))
            atlas.alpha_composite(cell, (gx, gy))
            # Estimate width from opaque pixels (alpha >= 180)
            alpha = cell.split()[3].point(lambda p: 255 if p >= 180 else 0)
            bb = alpha.getbbox()
            w_val = (bb[2] - bb[0]) if bb else (font_size // 2)
            if ch in ('Ⓨ', 'ⓧ', 'Ⓔ'):
                w_val = max(w_val, 13)
            elif ch == '♡':
                w_val = max(w_val, 9)
            width_buckets.setdefault(w_val, []).append(ch)
            continue

        if ch == ' ':
            space_w = max(4, round(font_size * 0.35))
            width_buckets.setdefault(space_w, []).append(ch)
            continue

        # Render crisp binary glyph on a temporary canvas
        tmp = Image.new('L', (cell_w, cell_h), 0)
        tdraw = ImageDraw.Draw(tmp)
        tdraw.fontmode = '1'  # 1-bit sharp pixel rendering!
        bb = font.getbbox(ch)
        if bb is None:
            width_buckets.setdefault(font_size // 2, []).append(ch)
            continue

        gw = bb[2] - bb[0]
        gh = bb[3] - bb[1]
        # Center horizontally in cell; align baseline consistently using font_size reference
        # For DungGeunMo 16px: Hangul y=[1..15], ASCII y=[4..13], so using fixed baseline offset keeps ASCII & Hangul perfectly aligned!
        draw_x = (cell_w - gw) // 2 - bb[0]
        # Reference box: top of 16px em-square at (cell_h - font_size) // 2
        draw_y = (cell_h - font_size) // 2
        tdraw.text((draw_x, draw_y), ch, font=font, fill=255)

        # Build RGBA cell with optional glow
        cell = Image.new('RGBA', (cell_w, cell_h), (0, 0, 0, 0))
        if glow_color is not None:
            blurred = tmp.filter(ImageFilter.GaussianBlur(radius=glow_radius))
            if glow_strength != 1.0:
                blurred = blurred.point(lambda p: min(255, int(p * glow_strength)))
            glow_layer = Image.new('RGBA', (cell_w, cell_h), glow_color + (0,))
            glow_layer.putalpha(blurred)
            cell.alpha_composite(glow_layer)

        # Composite crisp white foreground glyph on top
        fg = Image.new('RGBA', (cell_w, cell_h), (255, 255, 255, 0))
        fg.putalpha(tmp)
        cell.alpha_composite(fg)

        atlas.alpha_composite(cell, (gx, gy))

        # Spacing width: use ink width (clamped nicely for punctuation)
        ink_bb = tmp.getbbox()
        if ink_bb:
            ink_w = ink_bb[2] - ink_bb[0]
        else:
            ink_w = font_size // 2

        if ch in '.,:;\'`|!iIl':
            adv_w = max(ink_w + 1, round(font_size * 0.22))
        elif '\uac00' <= ch <= '\ud7a3':
            # Uniform crisp width for Hangul syllables
            adv_w = max(ink_w, font_size - 1)
        else:
            adv_w = max(ink_w, round(font_size * 0.45))

        width_buckets.setdefault(adv_w, []).append(ch)

    spacing_list = [[w, ''.join(chs)] for w, chs in sorted(width_buckets.items())]
    return atlas, ''.join(unique_chars), json.dumps(spacing_list, ensure_ascii=False)

# ---------------------------------------------------------
# 3. Helper: Draw crisp 48x32 pixel-art Taegeukgi (South Korean Flag)
# ---------------------------------------------------------
def build_kr_flag():
    w, h = 48, 32
    img = Image.new('RGBA', (w, h), (248, 248, 248, 255))
    draw = ImageDraw.Draw(img)

    # Subtle 1px dark gray border? Original flags have NO border (pure flat colors).
    # Draw Taegeuk circle in center (24, 16), radius 7
    cx, cy, r = 24, 16, 7
    red = (205, 46, 58, 255)
    blue = (0, 71, 160, 255)
    black = (20, 20, 20, 255)

    for y in range(h):
        for x in range(w):
            dx = x - cx + 0.5
            dy = y - cy + 0.5
            dist2 = dx * dx + dy * dy
            if dist2 <= r * r:
                # Rotate by ~33 deg for authentic Taegeuk S-curve
                ang = math.radians(33)
                rx = dx * math.cos(ang) + dy * math.sin(ang)
                ry = -dx * math.sin(ang) + dy * math.cos(ang)
                # S-curve: upper half red, lower half blue, with two half-circles
                d_left = (rx + r / 2) ** 2 + ry ** 2
                d_right = (rx - r / 2) ** 2 + ry ** 2
                if d_left <= (r / 2) ** 2:
                    img.putpixel((x, y), red)
                elif d_right <= (r / 2) ** 2:
                    img.putpixel((x, y), blue)
                elif ry < 0:
                    img.putpixel((x, y), red)
                else:
                    img.putpixel((x, y), blue)

    # 4 trigrams (simplified crisp pixel-art bars in 4 corners)
    def draw_trigram(cx_t, cy_t, angle_deg, bars):
        # bars: list of 3 bools (True = solid, False = broken)
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        for bi, solid in enumerate(bars):
            off_y = (bi - 1) * 2.4
            for t in [i * 0.5 for i in range(-8, 9)]:
                if not solid and abs(t) < 1.0:
                    continue
                px = round(cx_t + t * ca - off_y * sa)
                py = round(cy_t + t * sa + off_y * ca)
                if 1 <= px < w - 1 and 1 <= py < h - 1:
                    img.putpixel((px, py), black)

    # Top-left: Geon (3 solid)
    draw_trigram(10, 7, -33, [True, True, True])
    # Bottom-right: Gon (3 broken)
    draw_trigram(38, 25, -33, [False, False, False])
    # Top-right: Gam (broken, solid, broken)
    draw_trigram(38, 7, 33, [False, True, False])
    # Bottom-left: Ri (solid, broken, solid)
    draw_trigram(10, 25, 33, [True, False, True])

    return img

# ---------------------------------------------------------
# 4. Main build pipeline
# ---------------------------------------------------------
def main(apply_to_game=False):
    # Load original data.json and languages.json from backup (if exists) or package.nw
    src_pkg = PKG_BAK if os.path.exists(PKG_BAK) else PKG_PATH
    with zipfile.ZipFile(src_pkg, 'r') as z:
        data_json = json.loads(z.read('data.json').decode('utf-8'))
        lang_json = json.loads(z.read('languages.json').decode('utf-8'))
        with z.open('images/shared-10-sheet1.png') as f:
            orig_sheet10_1 = Image.open(f).convert('RGBA')
        with z.open('images/shared-10-sheet0.png') as f:
            orig_sheet10_0 = Image.open(f).convert('RGBA')

    # Update languages.json Col 1 with Korean
    for (z_idx, y_idx), text in KR_TRANSLATIONS.items():
        lang_json['data'][1][y_idx][z_idx] = text

    # Collect characters needed per group
    ascii_base = ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~'
    extra_punct = '…“”‘’·—–♡ⓎⓧⒺ'
    other_lang_chars = 'FrançaisEspañol简体中文繁體中文日本語'
    all_kr_chars = ''.join(sorted(set(''.join(KR_TRANSLATIONS.values()))))

    # Extract original icons (ⓎⓧⒺ♡) and non-Korean language labels from original font_UI & font_Credits
    proj = data_json['project']
    obj_types = proj[3]
    ot_by_name = {ot[0]: (idx, ot) for idx, ot in enumerate(obj_types)}

    # Get original charsets of font_UI and font_Credits from Intro_languages
    orig_csets = {}
    for lay in proj[5]:
        if lay[0] == 'Intro_languages':
            for layer in lay[9]:
                for inst in layer[14]:
                    oname = obj_types[inst[1]][0]
                    if oname in ('font_UI', 'font_Credits'):
                        orig_csets[oname] = inst[5][4]

    orig_ui_crop = orig_sheet10_1.crop((1, 513, 1 + 1024, 513 + 384))
    orig_cr_crop = orig_sheet10_0.crop((558, 1591, 558 + 1024, 1591 + 384))

    preserve_chars = 'ⓎⓧⒺ♡çñ简体中文繁體日本語'
    ui_special = extract_original_glyphs(orig_ui_crop, 32, 32, orig_csets['font_UI'], preserve_chars)
    cr_special = extract_original_glyphs(orig_cr_crop, 32, 32, orig_csets['font_Credits'], preserve_chars)

    # Group character sets
    ui_chars = ascii_base + extra_punct + other_lang_chars + all_kr_chars
    chapter_kr = ''.join(sorted(set(
        v for (z_idx, y_idx), v in KR_TRANSLATIONS.items() if z_idx == 1
    )))
    chapter_chars = ascii_base + chapter_kr

    # Generate atlases
    atlases = {}

    print('Building kr_font_ui.png...')
    atlases['images/kr_font_ui.png'] = build_spritefont_atlas(
        ui_chars, font_size=16, cell_w=32, cell_h=32,
        glow_color=(255, 255, 255), glow_radius=2.2, glow_strength=0.9,
        special_glyphs=ui_special, max_cols=32
    )

    print('Building kr_font_credits.png...')
    atlases['images/kr_font_credits.png'] = build_spritefont_atlas(
        ui_chars, font_size=16, cell_w=32, cell_h=32,
        glow_color=(0, 204, 255), glow_radius=2.5, glow_strength=1.1,
        special_glyphs=cr_special, max_cols=32
    )

    print('Building kr_font_notes.png...')
    atlases['images/kr_font_notes.png'] = build_spritefont_atlas(
        ascii_base + extra_punct + all_kr_chars, font_size=16, cell_w=32, cell_h=32,
        glow_color=(255, 255, 255), glow_radius=1.8, glow_strength=0.7,
        special_glyphs=None, max_cols=32
    )

    print('Building kr_font_subtitles.png...')
    atlases['images/kr_font_subtitles.png'] = build_spritefont_atlas(
        ascii_base + extra_punct + all_kr_chars, font_size=16, cell_w=32, cell_h=32,
        glow_color=(0, 0, 0), glow_radius=2.0, glow_strength=1.5,
        special_glyphs=None, max_cols=32
    )

    print('Building kr_font_subtitles_plain.png...')
    atlases['images/kr_font_subtitles_plain.png'] = build_spritefont_atlas(
        ascii_base + extra_punct + all_kr_chars, font_size=16, cell_w=32, cell_h=32,
        glow_color=None,
        special_glyphs=None, max_cols=32
    )

    print('Building kr_font_chapter.png...')
    atlases['images/kr_font_chapter.png'] = build_spritefont_atlas(
        chapter_chars, font_size=32, cell_w=95, cell_h=95,
        glow_color=(0, 204, 255), glow_radius=6.0, glow_strength=1.2,
        special_glyphs=None, max_cols=16
    )

    # Save all generated images & record file sizes
    img_bytes = {}
    for rel_path, (img, cset, sp_json) in atlases.items():
        local_path = os.path.join(OUT_IMG_DIR, os.path.basename(rel_path))
        img.save(local_path, format='PNG', optimize=True)
        with open(local_path, 'rb') as f:
            b = f.read()
        img_bytes[rel_path] = (b, img.width, img.height, cset, sp_json)
        print(f'  Saved {rel_path}: {img.width}x{img.height}, {len(b)} bytes, {len(cset)} glyphs')

    # Build Korean flag
    flag_img = build_kr_flag()
    flag_local = os.path.join(OUT_IMG_DIR, 'kr_flag.png')
    flag_img.save(flag_local, format='PNG')
    flag_img.resize((192, 128), Image.NEAREST).save(os.path.join(OUT_IMG_DIR, 'kr_flag_preview.png'))
    with open(flag_local, 'rb') as f:
        flag_bytes = f.read()
    print(f'  Saved images/kr_flag.png: 48x32, {len(flag_bytes)} bytes')

    # Mapping of SpriteFont object name -> (atlas_rel_path, cell_w, cell_h, scale, cspace, line_height)
    # Note: In Construct 3 SpriteFont, lineTotalHeight = charHeight * scale + lineHeight (lineHeight is NOT scaled!)
    font_config = {
        'font_UI':           ('images/kr_font_ui.png',              32, 32, 0.80, 1.5,  -8),
        'font_warnings':     ('images/kr_font_ui.png',              32, 32, 0.80, 1.5,  -8),
        'font_vhs':          ('images/kr_font_ui.png',              32, 32, 0.80, 1.5,  -8),
        'font_languages':    ('images/kr_font_ui.png',              32, 32, 1.00, 1.5, -10),
        'font_Credits':      ('images/kr_font_credits.png',         32, 32, 0.85, 1.5,  -8),
        'font_Credits2':     ('images/kr_font_credits.png',         32, 32, 0.85, 1.5,  -8),
        'font_TheEnd':       ('images/kr_font_credits.png',         32, 32, 1.00, 1.5, -10),
        'font_notes':        ('images/kr_font_notes.png',           32, 32, 0.58, 1.0, -7.5),
        'font_subtitles':    ('images/kr_font_subtitles.png',       32, 32, 0.75, 1.5,  -8),
        'font_subtitles2':   ('images/kr_font_subtitles_plain.png', 32, 32, 0.75, 1.5,  -8),
        'font_achievements': ('images/kr_font_subtitles_plain.png', 32, 32, 0.65, 1.5,  -7),
        'font_switch':       ('images/kr_font_subtitles.png',       32, 32, 0.85, 1.5,  -9),
        'font_switch2':      ('images/kr_font_subtitles_plain.png', 32, 32, 0.85, 1.5,  -9),
        'font_chapter21':    ('images/kr_font_chapter.png',         95, 95, 0.85, 2.0, -44),
        'font_chapter23':    ('images/kr_font_chapter.png',         95, 95, 1.00, 2.0, -53),
    }

    # Update ObjectType textures in data.json
    for oname, (rel_path, cw, ch, scale, cspace, lh) in font_config.items():
        oid, ot = ot_by_name[oname]
        b, aw, ah, cset, sp_json = img_bytes[rel_path]
        ot[6] = [rel_path, len(b), 0, 0, aw, ah, False]

    # Update flags animation '1' to images/kr_flag.png
    _, flags_ot = ot_by_name['flags']
    for anim in flags_ot[7]:
        if anim[0] == '1':
            # Frame format: [url, size, x, y, w, h, rotated, pixelRatio, originX, originY, poly, imgPts]
            anim[7][0] = ['images/kr_flag.png', len(flag_bytes), 0, 0, 48, 32, False, 1, 0.5, 0, [], []]

    # Update EVERY SpriteFont instance across ALL layouts
    updated_insts = 0
    note_boxes = []
    for lay in proj[5]:
        for layer in lay[9]:
            for inst in layer[14]:
                oid = inst[1]
                oname = obj_types[oid][0]
                if oname in font_config:
                    rel_path, cw, ch, scale, cspace, lh = font_config[oname]
                    b, aw, ah, cset, sp_json = img_bytes[rel_path]
                    props = inst[5]
                    props[2] = cw
                    props[3] = ch
                    props[4] = cset
                    props[5] = sp_json
                    props[6] = scale
                    props[7] = cspace
                    props[8] = lh
                    updated_insts += 1
                    # Also update initial text of font_languages on Intro_languages so it starts as '한국어'
                    if oname == 'font_languages' and props[0] == 'English':
                        props[0] = '한국어'
                    if oname == 'font_notes' and lay[0] != 'Intro_languages':
                        note_y = inst[3][4] if len(inst[3]) > 4 else None
                        note_boxes.append((lay[0], note_y, inst[0][3], inst[0][4]))

    print(f'Updated {updated_insts} SpriteFont instances across all layouts.')

    # Quick note box fit check using exact C3 formula: line_step = charHeight * scale + lineHeight
    print('\n=== Note Box Fit Check (scale=0.62, line_step=12.84px) ===')
    _, _, _, _, notes_sp_json = img_bytes['images/kr_font_notes.png']
    char_w_map = {}
    for w_val, chs in json.loads(notes_sp_json):
        for c in chs:
            char_w_map[c] = w_val
    scale_n, cspace_n, lh_n = 0.58, 1.0, -7.5
    line_step = 32 * scale_n + lh_n
    for lay_name, note_y, bw, bh in sorted(note_boxes):
        txt = KR_TRANSLATIONS.get((2, note_y), '')
        lines = 0
        for para in txt.split('\n'):
            if not para:
                lines += 1
                continue
            cur_w = 0
            lines += 1
            for word in para.split(' '):
                ww = sum(char_w_map.get(c, 15) * scale_n + cspace_n for c in word)
                spw = char_w_map.get(' ', 6) * scale_n + cspace_n
                if cur_w > 0 and cur_w + spw + ww > bw:
                    lines += 1
                    cur_w = ww
                else:
                    cur_w = cur_w + (spw if cur_w > 0 else 0) + ww
        needed_h = lines * line_step
        status = 'OK' if needed_h <= bh else f'TIGHT ({needed_h:.0f} > {bh:.0f})'
        if status != 'OK':
            print(f'  [{lay_name} y={note_y:2d}] box={bw:.0f}x{bh:.0f}, est_lines={lines}, est_h={needed_h:.0f} -> {status}')
    print('Note fit check done.')

    # Save patched json files to scratch
    patched_data_bytes = json.dumps(data_json, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    patched_lang_bytes = json.dumps(lang_json, ensure_ascii=False, separators=(',', ':')).encode('utf-8')

    with open(os.path.join(SCRATCH, 'data_patched.json'), 'wb') as f:
        f.write(patched_data_bytes)
    with open(os.path.join(SCRATCH, 'languages_patched.json'), 'wb') as f:
        f.write(patched_lang_bytes)

    if apply_to_game:
        import shutil
        if not os.path.exists(PKG_BAK):
            print(f'Backing up original package.nw -> {PKG_BAK}')
            shutil.copy2(PKG_PATH, PKG_BAK)

        tmp_pkg = os.path.join(GAME_DIR, 'package.nw.tmp')
        print(f'Writing patched package.nw...')
        new_files = {
            'data.json': patched_data_bytes,
            'languages.json': patched_lang_bytes,
            'images/kr_flag.png': flag_bytes,
        }
        for rel_path, (b, *_) in img_bytes.items():
            new_files[rel_path] = b

        with zipfile.ZipFile(PKG_BAK, 'r') as zin, zipfile.ZipFile(tmp_pkg, 'w') as zout:
            for item in zin.infolist():
                if item.filename in new_files:
                    continue
                # Copy original entry preserving compression
                raw = zin.read(item.filename)
                zout.writestr(item, raw)
            for fname, content in new_files.items():
                zout.writestr(fname, content, compress_type=zipfile.ZIP_DEFLATED)

        os.replace(tmp_pkg, PKG_PATH)
        print(f'Successfully patched {PKG_PATH}!')

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    main(apply_to_game=apply)
