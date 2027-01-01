"""Shape text the way Android does (HarfBuzz, one word at a time) and check what is hidden.

Run: python test.py              checks the lists below
     python test.py words.txt    also lists which words of a plain word list get hidden, for a human to review
"""
import re, sys, time
from pathlib import Path
import uharfbuzz as hb

ROOT = Path(__file__).parent


def load(path):
    return hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))


FONT, BASE = load(ROOT / "dist/Sater.ttf"), load(ROOT / "base/Vazirmatn.ttf")


def check_artwork():
    from fontTools.ttLib import TTFont

    with TTFont(ROOT / "dist/Sater.ttf") as font:
        bars = ["cs.start", "cs.mid", "cs.end", "ar.start", "ar.mid", "ar.end"]
        first = font.getGlyphID(bars[0])
        assert [font.getGlyphID(g) for g in bars] == list(range(first, first + 6))
        assert font["name"].getDebugName(1) == "Sater"
        for glyph in bars:
            assert font["glyf"][glyph].numberOfContours > 0
            layers = font["COLR"].ColorLayers[glyph]
            assert [layer.colorID for layer in layers] == [0, 1, 2, 3, 4]
            assert all(font["glyf"][layer.name].numberOfContours for layer in layers)
        assert all(color.alpha == 255 for color in font["CPAL"].palettes[0])


check_artwork()


def shape(font, word, lang="en"):
    buf = hb.Buffer()
    buf.add_str(word)
    buf.guess_segment_properties()
    buf.language = lang
    hb.shape(font, buf)
    return [(font.glyph_to_string(i.codepoint), i.cluster, p.x_advance) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def masked(text, lang="en"):
    """Replace every hidden character with #. Android's Minikin splits at spaces before shaping."""
    out = []
    for word in re.split(r"( )", text):
        clusters = {}  # a letter and its harakat share one cluster
        for name, cluster, _ in shape(FONT, word, lang) if word else []:
            clusters.setdefault(cluster, []).append(name.startswith(("cs.", "ar.")))
            assert not name.startswith(("cs.rep", "cs.kashida", "cs.tag")), f"leftover {name} in {text!r}"
        for start, end in zip(sorted(clusters), [*sorted(clusters)[1:], len(word)]):
            out.append("#" * (end - start) if all(clusters[start]) else word[start:end])
    return "".join(out)


HIDE = """shit SHIT sh!t $hit shiiit s.h.i.t f*ck fuckyou a$$ bitch f-u-c-k hell
a7a A7A a7aaaa 5ara kosomak kosssomak sharmoota sharmouta s.h.a.r.m.o.o.t 9a7ba teezak 3ars
elsharmouta elSharmoota elka7ba bteezak 3teezi bkosak bkosik kosekhtak kosardak ksmak mab3ous y5ra baneekak fkn btch fvck beotch
كس كسك كسها كسمك كسمكم كسختك ينيكني نيكني نيكنا طيز طيزك طيزها زب زبي زبك نيك خرا شرموط شرموطة شرموطه شرموطين شراميط قحبة قحبه قحبات
منيوك منيوكة منيك متناك متناكة عرص خول خولات احا أحا آحا لوطي عاهرة سكس سكسي
كســـك كـــس شـرمـوطـة كسسسس كسسك طيييييز طيييزك شرمووووطة شررموووطه قحبببة خراااا احاااا مناييك
كُس كُسّك طِيز شَرْمُوطَة قَحْبَة كـُـســّـك
ك*س ش.ر.م.و.ط ق-ح-ب-ة ش*موطة شر**طة ڪس کس ﻛﺲ""".split()
# prefix stays visible, the rest is hidden
PREFIXED = {"الشرموطة": 2, "والشرموطة": 3, "للشرموطة": 2, "وكس": 1, "بكسك": 1, "الكس": 2, "بالطيز": 3, "وطيزك": 1,
            "ياشرموطة": 2, "ياخول": 2, "ياعرص": 2, "الزبي": 2, "بكسها": 1, "وللعاهرات": 3, "المتناكة": 2, "اللوطي": 2, "للوطي": 1, "وَالشرموطة": 4}
SHOW = """+1.75 +17575550123 71+5 717$ cu.m Shatha Azza Azzam Assaad Assil Shatnawi Shtayyeh Hellal Azzedine Fagiri Dicko Butt
hello class Scunthorpe cockpit assets shiitake 80085 9a7a2f 3a7a9 cosmos kosher khaki sharma Kosovo
بكس فنيك وللعاهر كسهم ومكرنا كنيكت كسمة الزبى كسر كسرة كسب كسل كسول كسوة كسوف كسرى بكسل كسكس كسكسي عكس عكسك تاكسي بوكس اكس نكس مكسب باكستان مكسيك تكسي
زبون زبونك زبدة زبالة زبيب زبادي الزبير الزبيدي زبائن عزب كزب حزب حزبي
نيكاراغوا نيكول نيكولا نيكون نيكوتين نيكل تقنيك كلينيك تكنيك ميكانيكي
خراب خرائط خراسان خرافة خراطيم فخرا الفخراني اخرا
خولة خوله الخولي خوليو مخول تخول احاديث احاول أحادي احاطة مراحا صباحا
عرصات معرض سكسونيا للوطن لوطن لوطنهم الوطن محاكاة عاهد قحطان طيران شرم الشيخ
ألكس ألكسندر فلكس فينيكس يانيك كانيكي بانيك كايري كسمكة فلاحا تناكر كوادر Phuket Assad Fukushima Cummins XXL
الكلب حمار السلام عليكم مرحبا الله محمد مُحَمَّد مـــرحـــبـــا ممممم ههههههه لا الآن والله اللهم تلللللل ٢٠٢٦ 2026""".split()

fails = 0


def check(text, got, want):
    global fails
    if got != want:
        fails += 1
        print(f"FAIL {text!r} -> {got!r}, want {want!r}")


for lang in ("en", "ar", "fa", "ur", "tr"):  # each picks a different language system inside the font
    for w in HIDE:
        check(w, masked(w, lang), "#" * len(w))
    for w, n in PREFIXED.items():
        check(w, masked(w, lang), w[:n] + "#" * (len(w) - n))
    for w in SHOW:
        check(w, masked(w, lang), w)
        # ordinary words must look exactly as they do in the untouched base font
        check(w + " glyphs", shape(FONT, w, lang), shape(BASE, w, lang))
check("sentence", masked("يا كس امك روح"), "يا ## امك روح")
glyphs = [g for g, _, _ in shape(FONT, "شرموطة")]  # visual order, left to right
check("caps", (glyphs[0], glyphs[-1]), ("ar.end", "ar.start"))

# Every listed word, in each case style.
for name, styles in (("words.txt", (str, str.upper, str.title)), ("words-arabizi.txt", (str, str.upper, str.title)), ("words-ar.txt", (str,))):
    words = [l.strip().strip("+*~=") for l in (ROOT / name).read_text(encoding="utf-8").splitlines() if l.strip() and l[0] != "#"]
    for w in words:
        for f in styles:
            check(f(w), masked(f(w)), "#" * len(w))
print(f"{fails} failed")

if len(sys.argv) > 1:
    real = Path(sys.argv[1]).read_text(encoding="utf-8").split()
    t = time.perf_counter(); hit = [w for w in real if "#" in masked(w)]; t = time.perf_counter() - t
    b = time.perf_counter(); [shape(BASE, w) for w in real]; b = time.perf_counter() - b
    print(f"{len(hit)} of {len(real)} hidden. Per word: {t / len(real) * 1e6:.0f} us, base font {b / len(real) * 1e6:.0f} us")
    print(*hit)
raise SystemExit(bool(fails))
