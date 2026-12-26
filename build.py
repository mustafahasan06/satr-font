"""Build Sater: Vazirmatn (Latin + Arabic) plus substitutions that hide swear words.

Adapted from Childsafe by Harpal Jadeja (MIT), https://github.com/therealharpaljadeja/childsafe
Setup: pip install -r requirements.txt    Run: python build.py
"""
import base64
import unicodedata
import zipfile
from itertools import product
from pathlib import Path
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.merge import layout  # noqa: F401  adds mapLookups() to the GSUB tables
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables

ROOT = Path(__file__).parent
FAMILY = "Sater"
W, LO, HI, R, EDGE, LAP = 1147, 82, 1147, 266, 102, 31  # bar cell width, bottom, top, radius, margin, overlap
# Roboto is 1900/-500. A deeper descent gives Arabic tails room but makes every line in every app taller.
ASCENT, DESCENT = 1900, -650
LEET = {"a": "@4", "e": "3", "i": "1!|", "l": "1|", "o": "0", "s": "$"}
# Only for words of 4+ letters, so "A55" and "c*m" stay visible.
LONG_LEET = {"a": "*", "b": "8", "e": "*", "g": "69", "i": "*", "o": "*", "s": "5", "t": "7+", "u": "*vV"}
LOOKALIKE = dict(zip("øđıłØĐŁ", "odilodl"))  # Latin letters Unicode does not decompose
SEPS = ".-_*,/~\u00b7\u2022"
MAX_STRETCH = 4  # extra copies of one letter

AR_ALIKE = dict(zip("ٱىیېةہھۃکڪگڤپٮں", "اييي" "هههه" "ككك" "فببن"))
AR_PREFIXES = "و ف ب ك ل ال وال فال بال كال هال عال وبال لل ولل فلل وب فب ول فل وك فك".split()
AR_SUFFIXES = [("ه", "م", "ا"), ("ه", "امن"), ("ك", "منو"), ("ن", "اي"), ("هكي",)]  # هما / ها هم هن / كم كن كو / نا ني / ه ك ي
AR_SEPS = ".-_,/~\u00b7\u2022\u060c"


def bar(left, right):
    pen, k = TTGlyphPen(None), R
    x0, x1 = (EDGE if left else -LAP), (W - EDGE if right else W + LAP)  # overlap hides seams
    pen.moveTo((x0 + (k if left else 0), LO))
    if left:
        pen.qCurveTo((x0, LO), (x0, LO + k)); pen.lineTo((x0, HI - k))
        pen.qCurveTo((x0, HI), (x0 + k, HI))
    else:
        pen.lineTo((x0, HI))
    if right:
        pen.lineTo((x1 - k, HI)); pen.qCurveTo((x1, HI), (x1, HI - k))
        pen.lineTo((x1, LO + k)); pen.qCurveTo((x1, LO), (x1 - k, LO))
    else:
        pen.lineTo((x1, HI)); pen.lineTo((x1, LO))
    pen.closePath()
    return pen.glyph()


def curtain_layers():
    """One pleat per replaced letter. The original six outlines remain the monochrome fallback."""
    colors = ("1A2749", "31477D", "4966A3", "F3BD66", "E96870")
    palette = buildCPAL([[tuple(channel / 255 for channel in bytes.fromhex(c)) + (1.,) for c in colors]])
    parts, layers = {}, {}
    for section in ("left", "middle", "right"):
        x0 = EDGE if section == "left" else -LAP
        x1 = W - EDGE if section == "right" else W + LAP
        stripes = [(0, x0, LO, x1, HI), (1, x0 + 120, LO, x1 - 155, HI),
                   (2, x0 + 300, LO, x1 - 395, HI), (3, x0, HI - 85, x1, HI),
                   (4, x0, LO + 85, x1, LO + 205)]
        layers[section] = []
        for index, left, bottom, right, top in stripes:
            name = f"fold.{section}.{index}"
            pen = TTGlyphPen(None)
            pen.moveTo((left, bottom))
            pen.lineTo((left, top))
            pen.lineTo((right, top))
            pen.lineTo((right, bottom))
            pen.closePath()
            parts[name] = pen.glyph()
            layers[section].append((name, index))
    mapping = {"cs.start": "left", "cs.mid": "middle", "cs.end": "right",
               "ar.start": "right", "ar.mid": "middle", "ar.end": "left"}
    return parts, buildCOLR({glyph: layers[section] for glyph, section in mapping.items()}, version=0), palette


def add_glyphs(font, new, marks):
    order = list(font.getGlyphOrder()) + list(new)
    glyf = font["glyf"]
    for name, glyph in new.items():
        glyf[name] = glyph
        glyph.recalcBounds(glyf)
        font["hmtx"][name] = (0 if name in marks else W, getattr(glyph, "xMin", 0))
        font["gvar"].variations[name] = []
        font["GDEF"].table.GlyphClassDef.classDefs[name] = 3 if name in marks else 1
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    del font["HVAR"]  # optional table; advances still vary through gvar


def merge_gsub(font, base):
    """Put our lookups in front of the font's own, in every script and language.

    They have to run first: they match plain letters, before Arabic joining picks other shapes."""
    ours, base = font["GSUB"].table, base.table
    n = len(ours.LookupList.Lookup)
    base.LookupList.mapLookups({i: i + n for i in range(len(base.LookupList.Lookup))})
    base.FeatureList.mapLookups({i: i + n for i in range(len(base.LookupList.Lookup))})
    mine = next(r.Feature.LookupListIndex for r in ours.FeatureList.FeatureRecord if r.FeatureTag == "ccmp")
    records = base.FeatureList.FeatureRecord
    for r in records:
        if r.FeatureTag == "ccmp":
            r.Feature.LookupListIndex = mine + r.Feature.LookupListIndex
    extra = otTables.FeatureRecord()
    extra.FeatureTag, extra.Feature = "ccmp", otTables.Feature()
    extra.Feature.FeatureParams, extra.Feature.LookupListIndex = None, list(mine)
    records.append(extra)
    for s in base.ScriptList.ScriptRecord:
        for lang in [s.Script.DefaultLangSys, *(l.LangSys for l in s.Script.LangSysRecord)]:
            if lang and not any(records[i].FeatureTag == "ccmp" for i in lang.FeatureIndex):
                lang.FeatureIndex.append(len(records) - 1)
    base.LookupList.Lookup = ours.LookupList.Lookup + base.LookupList.Lookup
    font["GSUB"].table = base


def read(name):
    lines = (l.strip() for l in (ROOT / name).read_text(encoding="utf-8").splitlines())
    return {l for l in lines if l and not l.startswith("#")}


def flagged(entries, flag):
    return {e.strip("+*~=") for e in entries if flag(e)}


def is_arabic(c):
    return "ARABIC" in unicodedata.name(c, "")


def hide(classes, prefix):
    parts = ["start"] + ["mid"] * (len(classes) - 2) + ["end"]
    return " ".join(f"{g}' lookup {prefix}_{p}" for g, p in zip(classes, parts))


def tables(rules, size=400):
    """Start a new table now and then, because one table cannot be larger than 64 KB."""
    return [x for i in range(0, len(rules), size) for x in ["subtable;", *rules[i:i + size]]]


def stretch(options, letters):
    """Repeat one letter up to MAX_STRETCH more times, then repeat all of them (sshhiitt)."""
    for i, c in enumerate(letters):
        if not i or letters[i - 1] != c:
            for n in range(1, MAX_STRETCH + 1):
                yield options[:i] + [options[i]] * n + options[i:]
    for n in (2, 3):
        yield [x for x in options for _ in range(n)]


def latin(cmap, cls):
    entries = read("words.txt")
    words = flagged(entries, lambda e: True)
    disguised = flagged(entries, lambda e: e.startswith("+"))
    anywhere = flagged(entries, lambda e: e.endswith("*"))
    alone = flagged(entries, lambda e: e.endswith("~"))
    for w in words:
        if len(w) < 2 or not (w.isascii() and w.isalnum() and w.islower()):
            raise SystemExit(f"bad entry in words.txt: {w!r}")
    for w in list(alone):  # plurals; other words already hide whatever follows
        if not w.endswith("s"):
            words.add(w + "s"); alone.add(w + "s")

    alike = {d: [d] for d in "0123456789"}
    for u in cmap:
        c = chr(u)
        base = LOOKALIKE.get(c) or unicodedata.normalize("NFKD", c)[0].lower()
        if unicodedata.category(c)[0] == "L" and base.isascii() and base.isalpha():
            alike.setdefault(base, []).append(c)

    def options(w):
        return [alike[c] + list(LEET.get(c, "")) + (list(LONG_LEET.get(c, "")) if len(w) > 3 else []) for c in w]

    def rules(opts, alone):
        """Hide the sequence. Alone: only if no letter follows."""
        s = [cls(o) for o in opts]
        marked = " ".join(g + "'" for g in s)
        digits = [[x for x in o if x in "0123456789+$" or x in SEPS + " "] for o in opts]
        if all(digits):  # "80085" and "+1.75" are numbers
            yield "ignore sub " + " ".join(cls(d) + "'" for d in digits) + ";"
        if alone:
            yield f"ignore sub {marked} @L;"
        yield f"sub {hide(s, 'cs')};"

    def split(w):
        # No plain spaces inside words here: Android shapes each word on its own, so they can never match.
        o = options(w)
        seps = list(SEPS) + (["\u00a0"] if len(w) > 3 else [])
        full = [o[0]]
        for x in o[1:]:
            full += [seps, x]
        yield full
        for i in range(1, len(w)):
            yield o[:i] + [list(SEPS if len(w) > 3 else SEPS.replace(".", ""))] + o[i:]  # "cu.m" is a unit

    def lookup(name, items, left=True):
        # Longest first: an "ignore" for a short word would otherwise block a longer one.
        body = [r for opts, alone in sorted(items, key=lambda x: -len(x[0])) for r in rules(opts, alone)]
        first = ["ignore sub @L @W';"] if left else []
        return [f"lookup {name} useExtension {{", *first, *body, f"}} {name};"]

    letters = [chr(u) for u in cmap if unicodedata.category(chr(u))[0] in "LM" and not is_arabic(chr(u))]
    src = [c for cs in alike.values() for c in cs] + list("@$!|+" + SEPS + "\u00a0")
    fea = [f"@L = {cls(letters)};", f"@D = {cls('0123456789')};", f"@SRC = {cls(src)};", "@W = [@L @SRC];"]
    fea += [f"lookup cs_{p} {{ sub @SRC by cs.{p}; }} cs_{p};" for p in ("start", "mid", "end")]
    # Browsers reuse shaped glyphs while typing. This matches every neighbouring pair and
    # changes nothing, which marks words as unsafe to split so they are reshaped in full.
    fea.append("lookup join { ignore sub @W @W'; } join;")
    fea += lookup("whole", [(options(w), w in alone) for w in sorted(words - anywhere)])
    fea += lookup("split", [(o, w in alone) for w in sorted(disguised) for o in split(w)])
    fea += lookup("stretched", [(o, w in alone) for w in sorted(disguised - anywhere) for o in stretch(options(w), w)])
    fea += lookup("anywhere", [(o, False) for w in sorted(anywhere) for o in
                               [options(w), *(stretch(options(w), w) if w in disguised else [])]], left=False)
    fea += arabizi(cmap, cls, alike)
    # Hide letters typed straight after a hidden word, then move the rounded end cap to the last one.
    fea += ["lookup cs_tail { sub @W by cs.end; } cs_tail;",
            "lookup tail { sub [cs.start cs.mid cs.end] @L' lookup cs_tail; } tail;",
            "lookup cs_join { sub cs.end by cs.mid; } cs_join;",
            "lookup caps { sub cs.end' lookup cs_join [cs.end cs.mid]; } caps;"]
    print(f"latin: {len(words)} words")
    return fea, ["join", "whole", "split", "stretched", "anywhere", "lz_repeat", "lz_words", "lz_restore", "tail", "caps"]


def arabizi(cmap, cls, alike):
    """Like arabic(): the whole list shares one table, and repeated letters are skipped as marks."""
    entries = read("words-arabizi.txt")

    def plain(w):
        return "".join(c for i, c in enumerate(w) if not i or w[i - 1] != c)

    whole = flagged(entries, lambda e: e.endswith("="))
    words = flagged(entries, lambda e: True)
    for w in words:
        if len(plain(w)) < 3 or w.isdigit() or not (w.isascii() and w.isalnum() and w.islower()):
            raise SystemExit(f"bad entry in words-arabizi.txt: {w!r}")
    leet = {"a": "@", "i": "!", "o": "0", "s": "$"}
    letter = {c: cls([*alike[c], *leet.get(c, "")]) for c in alike if c != "0"}
    body = []
    forms = {(tuple(letter[c] for c in plain(w)), w in whole) for w in words}
    forms |= {(tuple(x for c in v for x in ("@SEP", letter[c]))[1:], w in whole) for w in words if len(w) > 3 for v in (w, plain(w))}
    for classes, alone in sorted(forms, key=lambda f: (-len(f[0]), f)):
        if alone:
            body.append(f"ignore sub {' '.join(c + chr(39) for c in classes)} [@L @D];")
        body.append(f"sub {hide(classes, 'cs')};")
    pairs = [(cmap[ord(c)], cmap[ord(c.upper())]) for c in sorted(set("".join(words)))]
    one = [g for p in pairs for g in sorted(set(p))]
    print(f"arabizi: {len(words)} words")
    return [f"@SEP = {cls(SEPS)};", f"@LR1 = [{' '.join(one)}];", f"@LR2 = [{' '.join('cs.rep.' + g for g in one)}];",
            "lookup lz_rep { sub @LR1 by @LR2; } lz_rep;", "lookup lz_repeat { lookupflag IgnoreMarks;",
            *(f"sub [{a} {b}] [{a} {b}]' lookup lz_rep;" for a, b in pairs), "} lz_repeat;",
            "lookup lz_words useExtension { lookupflag IgnoreMarks;", "ignore sub [@L @D] @W';", *tables(body), "} lz_words;",
            "lookup lz_restore { sub @LR2 by @LR1; } lz_restore;"]


def arabic(cmap, cls):
    """Every word is a few rules in a shared table, so the list can grow to thousands of words.

    fontTools only builds such a table (format 2) when no letter is in two of its classes. Endings and
    the word "يا" would break that rule, so they are first replaced by tag glyphs, and put back at the end."""
    entries = read("words-ar.txt")
    closed = flagged(entries, lambda e: e.endswith("~"))
    exact = flagged(entries, lambda e: e.endswith("="))
    opened = flagged(entries, lambda e: True) - closed - exact

    alike, letters, marks = {}, [], []
    for c in map(chr, cmap):
        if not is_arabic(c):
            continue
        cat = unicodedata.category(c)
        if cat == "Mn":
            marks.append(c)
        if cat == "Lo":
            letters.append(c)
            base = [x for x in unicodedata.normalize("NFKD", c) if unicodedata.category(x) == "Lo"]
            if len(base) == 1:
                alike.setdefault(AR_ALIKE.get(base[0], base[0]), []).append(c)

    def plain(w):
        return "".join(c for c, _ in folded(w))

    def folded(w):
        """Each letter that counts, and the letter as it was written."""
        w = [(AR_ALIKE.get(c, c), x) for x in w for c in unicodedata.normalize("NFKD", x) if unicodedata.category(c) == "Lo"]
        return [p for i, p in enumerate(w) if p[0] == "ل" or not i or w[i - 1][0] != p[0]]  # see ar_repeat

    closed, exact, opened = ({plain(w) for w in g} for g in (closed, exact, opened))
    words = closed | exact | opened
    endings = {e for s in AR_SUFFIXES for e in map("".join, product(*s))}
    for w in words:
        if len(w) < 2 or not set(w) <= set(alike) or any(e.endswith(w) for e in endings):
            raise SystemExit(f"bad entry in words-ar.txt: {w!r}")

    tagged = {c: cls(alike[c])[1:-1].split() for c in sorted(set("".join(endings)) | set("يا"))}
    letter = {c: f"[{cls(alike[c])[1:-1]} {' '.join('cs.tag.' + g for g in tagged.get(c, []))}]" for c in alike}

    def left_edge():
        """Skip a letter unless a word starts there, or only known prefixes come before it."""
        back = {p[::-1] for p in AR_PREFIXES}
        prefix = {**alike, "ا": ["ا", "ٱ"]}  # "الكس" has the article, "ألكس" is the name Alex
        for node in sorted({""} | back):
            nexts = {p[len(node)] for p in back if p.startswith(node) and p != node}
            stop = set(letters) - {c for x in nexts for c in prefix[x]}
            yield f"ignore sub {cls(stop)} {' '.join(cls(prefix[c]) for c in node[::-1])} @AL';"
        ya, alif = (f"[{' '.join('cs.tag.' + g for g in tagged[c])}]" for c in "يا")
        yield f"ignore sub {ya} {alif}';"  # in ياعرص the alif belongs to "يا"
        assert all(p[:n] in back for p in back for n in range(1, len(p))), "every tail of a prefix must be a prefix"

    def real_words(listed):
        for entry in sorted(read("real-ar.txt")):
            r = plain(entry.rstrip("="))
            shape = [f"[{cmap[ord(x)]} cs.tag.{cmap[ord(x)]}]" if x in "ىئ" else letter[c]  # الزبى is in a proverb, الزبي is not
                     for c, x in folded(entry)]
            for w in sorted(listed):
                for i in range(len(r)):
                    if r.startswith(w, i):
                        if entry[-1] == "=" and r[i:] == w and w not in exact:  # بكس= is a carton, بكسك is not
                            after = "[@AL @AT]" if w in opened else "@AT"
                            yield f"sub {' '.join(shape[:i])} {hide(shape[i:], 'ar')} {after};"
                        yield f"ignore sub {' '.join(c + chr(39) * (i <= n < i + len(w)) for n, c in enumerate(shape))};"

    def rules(w, classes):
        marked = " ".join(c + "'" for c in classes)
        after = [] if w in opened else ["@AL"] if w in closed else ["@AL", "@AT"]
        return [*(f"ignore sub {marked} {x};" for x in after), f"sub {hide(classes, 'ar')};"]

    def lookup(name, listed):
        body = []
        for w in sorted(listed, key=lambda w: (-len(w), w)):
            body += rules(w, [letter[c] for c in w])
            for sep in ["asterisk", "@AS"] if len(w) > 2 else ["asterisk"]:  # "ك.س" can be initials
                body += rules(w, [x for c in w for x in (sep, letter[c])][1:])
        return [f"lookup {name} useExtension {{ lookupflag IgnoreMarks;", *left_edge(), *tables(list(real_words(listed))), *tables(body), f"}} {name};"]

    def masked_middles(name):
        """ق**ة: any middle letter may be a star. These cannot share a table, so keep them few and separate."""
        listed = sorted((w for w in words if len(w) > 3), key=lambda w: (-len(w), w))
        body = [r for w in listed for r in
                rules(w, [letter[w[0]], *(f"[{letter[c][1:-1]} asterisk]" for c in w[1:-1]), letter[w[-1]]])]
        return [f"lookup {name} useExtension {{ lookupflag IgnoreMarks;", *left_edge(), *tables(list(real_words(listed))), *tables(body), f"}} {name};"]

    # ل is left out because "للوطي" is the prefix ل plus لوطي, not a stretched letter.
    repeats = {c: cls(alike[c])[1:-1].split() for c in sorted(set("".join(words)) - {"ل"})}
    singles, tags = ([g for gs in x.values() for g in gs] for x in (repeats, tagged))
    fea = [f"@AL = {cls(letters)};", f"@R1 = [{' '.join(singles)}];", f"@R2 = [{' '.join('cs.rep.' + g for g in singles)}];",
           f"@T1 = [{' '.join(tags)}];", f"@AT = [{' '.join('cs.tag.' + g for g in tags)}];",
           f"@AM = [{cls(marks)[1:-1]} cs.kashida @R2];", f"@AS = {cls(AR_SEPS)};", "@AH = [ar.start ar.mid ar.end];"]
    fea += [f"lookup ar_{p} {{ sub [@AL @AT @AS asterisk] by ar.{p}; }} ar_{p};" for p in ("start", "mid", "end")]
    # Kashida and repeated letters briefly become marks, so IgnoreMarks skips them along with harakat.
    fea += ["lookup ar_kashida { sub uni0640 by cs.kashida; } ar_kashida;", "lookup ar_rep { sub @R1 by @R2; } ar_rep;",
            "lookup ar_repeat { lookupflag IgnoreMarks;",
            *(f"sub [{' '.join(g)}] [{' '.join(g)}]' lookup ar_rep;" for g in repeats.values()), "} ar_repeat;",
            "lookup ar_tag { sub @T1 by @AT; } ar_tag;"]
    ya, alif = (f"[{' '.join(tagged[c])}]" for c in "يا")
    fea += [f"lookup ar_ya {{ lookupflag IgnoreMarks; ignore sub @AL {ya}' {alif}';",
            f"sub {ya}' lookup ar_tag {alif}' lookup ar_tag @AL; }} ar_ya;", "lookup ar_ending { lookupflag IgnoreMarks;"]
    for s in AR_SUFFIXES:  # in "ignore" only the first letter is marked, so that كني is still checked for ني after كن
        parts = [f"[{' '.join(g for c in part for g in tagged[c])}]'" for part in s]
        fea += [f"ignore sub {parts[0]} {' '.join(p[:-1] for p in parts[1:])} @AL;",
                f"sub {' '.join(p + ' lookup ar_tag' for p in parts)};"]
    fea += ["} ar_ending;", *lookup("ar_open", opened), *lookup("ar_closed", closed), *lookup("ar_exact", exact), *masked_middles("ar_star"),
            "lookup ar_tail { lookupflag IgnoreMarks; sub @AH [@AL @AT]' lookup ar_end;",
            "ignore sub @AH [@AS asterisk]' [@AL @AT]' [@AL @AT];",  # the last letters of a split word: ق-ح-ب-ة
            "sub @AH [@AS asterisk]' lookup ar_mid [@AL @AT]' lookup ar_end; } ar_tail;",
            "lookup ar_join { sub ar.end by ar.mid; } ar_join;",
            "lookup ar_caps { lookupflag IgnoreMarks; sub ar.end' lookup ar_join ar.end; } ar_caps;",
            "lookup ar_gone { sub @AM by cs.gone; } ar_gone;",
            "lookup ar_marks { sub [@AH cs.gone] @AM' lookup ar_gone; } ar_marks;",
            "lookup ar_restore { sub [cs.kashida @R2 @AT] by [uni0640 @R1 @T1]; } ar_restore;"]
    print(f"arabic: {len(words)} words")
    return fea, ["ar_kashida", "ar_repeat", "ar_ya", "ar_ending", "ar_open", "ar_closed", "ar_exact", "ar_star",
                 "ar_tail", "ar_caps", "ar_marks", "ar_restore"]


def write_mtz(font_file, weights):
    """Wrap the font as a Xiaomi / POCO theme. Layout: https://github.com/zhangswings/hyperos-font-mtz"""
    def both(tag, text):
        return f"<{tag}s>" + "".join(f'<{tag} locale="{l}">{text}</{tag}>' for l in ("zh_CN", "en_US")) + f"</{tag}s>"

    about = "Hides swear words in Arabic and English. Based on Childsafe and Vazirmatn."
    xml = (f'<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n<theme><version>5.6</version><uiVersion>10</uiVersion>'
           f"<author>{FAMILY}</author><designer>{FAMILY}</designer><title>{FAMILY}</title><description>{about}</description>"
           f"<fontWeight>{','.join(map(str, weights))}</fontWeight>{both('author', FAMILY)}{both('designer', FAMILY)}"
           f"{both('title', FAMILY)}{both('description', about)}</theme>\n")
    out = font_file.with_suffix(".mtz")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("description.xml", xml)
        z.write(font_file, "fonts/Roboto-Regular.ttf")  # the theme engine expects this name
        for i in range(4):
            z.write(ROOT / "docs/theme-preview.jpg", f"preview/preview_fonts_{i}.jpg")
        z.write(ROOT / "docs/theme-small.png", "preview/preview_fonts_small_0.png")
    print(f"saved {out}")


def write_try_page(font_file):
    """One web page with the font inside, for trying it on a phone without installing anything."""
    font = base64.b64encode(font_file.read_bytes()).decode()
    out = font_file.with_name("try.html")
    out.write_text((ROOT / "try-template.html").read_text(encoding="utf-8").replace("FONT_DATA", font), encoding="utf-8")
    print(f"saved {out}")


def main():
    font = TTFont(ROOT / "base/Vazirmatn.ttf")
    font.ensureDecompiled()  # gvar must load before the glyph count changes
    cmap = font.getBestCmap()
    # Arabic runs right to left, so its first letter carries the right-hand cap.
    own = sorted({g for u, g in cmap.items() if is_arabic(chr(u)) or chr(u).isascii() and chr(u).isalnum()})
    empty = ["cs.kashida", "cs.gone", *(f"cs.rep.{g}" for g in own)]
    folds, colr, cpal = curtain_layers()
    add_glyphs(font, {"cs.start": bar(True, False), "cs.mid": bar(False, False), "cs.end": bar(False, True),
                      "ar.start": bar(False, True), "ar.mid": bar(False, False), "ar.end": bar(True, False),
                      **{g: TTGlyphPen(None).glyph() for g in [*empty, *(f"cs.tag.{g}" for g in own)]}, **folds}, marks=empty)
    font["COLR"], font["CPAL"] = colr, cpal

    def cls(chars):
        return "[" + " ".join(sorted({cmap[ord(x)] for x in chars if ord(x) in cmap})) + "]"

    lat, lat_uses = latin(cmap, cls)
    ara, ara_uses = arabic(cmap, cls)
    # ccmp cannot be switched off by apps, unlike calt, and it runs before Arabic joining.
    uses = " ".join(f"lookup {n};" for n in lat_uses + ara_uses)
    base = font["GSUB"]
    del font["GSUB"]
    addOpenTypeFeaturesFromString(font, "\n".join([*lat, *ara, f"feature ccmp {{ {uses} }} ccmp;"]), tables=["GSUB"])
    merge_gsub(font, base)

    for t, up, down, gap in (("hhea", "ascent", "descent", "lineGap"), ("OS/2", "sTypoAscender", "sTypoDescender", "sTypoLineGap")):
        setattr(font[t], up, ASCENT); setattr(font[t], down, DESCENT); setattr(font[t], gap, 0)
    font["post"].underlinePosition = -150  # Roboto's; the base font's -730 lands on the next line of a link
    names = font["name"]
    for i in (16, 17, 21, 22, 25):
        names.removeNames(nameID=i)
    for i, text in {1: FAMILY, 2: "Regular", 3: f"{FAMILY}-Regular", 4: f"{FAMILY} Regular", 6: f"{FAMILY}-Regular"}.items():
        names.removeNames(nameID=i)
        names.setName(text, i, 3, 1, 0x409)
    (ROOT / "dist").mkdir(exist_ok=True)
    out = ROOT / f"dist/{FAMILY}.ttf"
    font.save(out)
    print(f"saved {out} ({out.stat().st_size // 1024} KB)")
    write_try_page(out)
    write_mtz(out, sorted({int(i.coordinates["wght"]) for i in font["fvar"].instances}))


if __name__ == "__main__":
    main()
