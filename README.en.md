# Sater font (ساتر)

[العربية](README.md)

A font that hides swear words in Arabic, English and Arabic written in Latin letters. A folded navy curtain with a red and gold trim appears in colour-capable renderers. Other renderers use the original solid outlines.

![Rendered by Android 16's text engine](docs/preview.png)

The hiding happens inside the font file, so no app has to read your messages. It is based on
[Childsafe](https://github.com/therealharpaljadeja/childsafe), which covers English only.

To cover swear words in most apps on any phone with Android 13 or newer, use the [Sater app](https://github.com/mustafahasan06/satr/blob/main/README.en.md).
It uses this font as its word list.

The word lists in this repository contain offensive words in plain text.

## Download

[Font (TTF)](https://github.com/mustafahasan06/satr-font/releases/download/v0.3.0/Sater.ttf) · [Xiaomi theme (MTZ)](https://github.com/mustafahasan06/satr-font/releases/download/v0.3.0/Sater.mtz) · [Offline demo](https://github.com/mustafahasan06/satr-font/releases/download/v0.3.0/try.html) · [Font licence](https://github.com/mustafahasan06/satr-font/releases/download/v0.3.0/OFL.txt)

## Try it without installing

Send `try.html` to the phone and open it in Chrome. The font is inside the page, so it works offline.

## Install on a phone

Android has no standard "install a font" setting, so the route depends on the brand.

| Phone | Route | Root |
|---|---|---|
| Xiaomi, Redmi, POCO (HyperOS, MIUI) | `install_poco.py` over USB, see below. | No |
| Samsung (One UI 8 and later) | zFont 3 or SamFonts, plus a Samsung Cloud settings restore ([guide](https://www.androidsage.com/2026/09/22/how-to-install-custom-fonts-on-samsung-one-ui-9/)). Samsung keeps closing these routes, and a reboot or update can undo the font. | No |
| Pixel and others | A Magisk or KernelSU module that replaces `Roboto-Regular.ttf`. | Yes |
| Your own app | Copy `Sater.ttf` to `res/font/sater.ttf` and set it as the `fontFamily`. Works on every phone. | No |

### POCO, Redmi, Xiaomi

Newer Global versions of the Themes app (HyperOS 3 and later) no longer import `.mtz` files. This works around it from a computer,
with no extra apps on the phone:

1. On the computer: `winget install Google.PlatformTools`, then open a new terminal.
2. On the phone: tap the OS version in Settings > About phone seven times, then turn on USB debugging in
   Settings > Additional settings > Developer options.
3. Put `Sater.ttf` in a folder called `dist` next to the script. Connect the phone by USB, allow the computer, run `python install_poco.py` and follow what it says.

The script swaps one free store font for Sater inside the Themes app's own folder, keeping a copy in `backup/`.
HyperOS may put the old font back after hours or days. To undo it yourself, apply the Default font in Themes.
Turn USB debugging off afterwards.

If your Themes app still has an Import button (My profile > Themes), import `Sater.mtz` instead,
then apply it under My profile > Fonts > Local.

None of the phone routes has been tried with this font on a real device yet.

## What it can't do

- It hides words on screen only. Copying, screen readers and notifications read aloud still reveal them.
- Apps that ship their own font ignore the phone's font, so nothing is hidden there.
- Android shapes each word separately, so words spelled with spaces (`f u c k`) stay visible. The Sater app does catch these.
- A font sees one word at a time. So insults that are also everyday words (كلب, حمار) stay visible, and so do insults made of everyday
  words (ابن كلب). The Sater app always covers the phrases, and covers the everyday words if you want.
- Some words have a clean meaning too and are still hidden: نيك is also the name Nick.
- No list has every swear word. If one is missing, or an ordinary word is hidden, please [report it](https://github.com/mustafahasan06/satr-font/issues).

## Change the words

Write one entry per line in the right file. The top of each file explains the format.

- `words-ar.txt`: Arabic
- `words-arabizi.txt`: Arabizi
- `words.txt`: English
- `phrases.txt`: phrases and mild insults, used only by the Sater app

If a normal Arabic word gets hidden, add it to `real-ar.txt`, with `=` if endings turn it back into a swear word. In the other two files, change the sign after the entry that hid it.
Then rebuild:

```sh
pip install -r requirements.txt
python build.py
python test.py
python test.py some-word-list.txt   # also lists which of those words get hidden
```

## Credits

- Method, English rules and word lists: [Childsafe](https://github.com/therealharpaljadeja/childsafe) by Harpal Jadeja, MIT. The scripts here are under the same [licence](LICENSE).
- Letters: [Vazirmatn](https://github.com/rastikerdar/vazirmatn), [SIL Open Font License](OFL.txt). Sater is released under the same licence.
- POCO font swap: [ios-emoji-font-hyperos](https://github.com/chigarow/ios-emoji-font-hyperos).
- POCO theme layout: [hyperos-font-mtz](https://github.com/zhangswings/hyperos-font-mtz), MIT.
- Word lists: based in part on [LDNOOBW](https://github.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words)
  by Shutterstock and contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with changes.
- Single words also came from other published lists and datasets, among them [profanity-filter](https://github.com/IEvangelist/profanity-filter), [arabic-profanity](https://github.com/Salem-qahtani/arabic-profanity), [iraqi-dialect-bad-words](https://github.com/karam-fikre/iraqi-dialect-bad-words), [bad-words-AR](https://github.com/ASammour/bad-words-AR), [ArabicSlangProfanity](https://github.com/AhmedRedaAmin/ArabicSlangProfanity) (all MIT),
  [MAGHREB-HOF](https://doi.org/10.5281/zenodo.19048126) (CC BY 4.0), [SudaHate](https://github.com/ismailateam/-SudaHate-Sudanese-Hate-Speech-and-Abusive-Dataset) (CC0), [L-HSAB](https://github.com/Hala-Mulki/L-HSAB-First-Arabic-Levantine-HateSpeech-Dataset), [T-HSAB](https://github.com/Hala-Mulki/T-HSAB-A-Tunisian-Hate-Speech-and-Abusive-Dataset)
  and [Wiktionary](https://en.wiktionary.org/wiki/Category:Arabic_vulgarities).
