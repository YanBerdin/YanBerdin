"""Shared by humanize.py and detect.py: language detection and lexicon loading."""

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
EN_LEX = os.path.join(HERE, "slop.json")
FR_LEX = os.path.join(HERE, "slop_fr.json")

# Function words that are distinctive enough to tell the two languages apart.
_FR_HINTS = set("le la les des une est et que qui pour dans pas vous nous je il elle "
                "avec cette mais sont être ça du au aux sur mon ma mes notre votre "
                "l j qu c".split())
_EN_HINTS = set("the and is to of that it for with was are this but be have you not "
                "my your we i".split())


def detect_lang(text):
    tokens = re.findall(r"[^\W\d_]+", text.lower())
    fr = sum(t in _FR_HINTS for t in tokens)
    en = sum(t in _EN_HINTS for t in tokens)
    return "fr" if fr > en else "en"


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_lexicon(lang="en", path=None):
    """English lexicon by default; `fr` swaps in slop_fr.json. An explicit path wins."""
    if path:
        lex = _read(path)
    else:
        lex = _read(EN_LEX)
        if lang == "fr":
            fr = _read(FR_LEX)
            keep = set(fr.get("keep_invisible", []))
            lex["invisible"] = [e for e in lex["invisible"] if e["cp"] not in keep]
            for key in ("typographic", "words", "phrases", "structures"):
                lex[key] = fr[key]
            lex["note"] = fr.get("note", lex.get("note", ""))
    lex["lang"] = lang
    return lex


def find_pattern(find, swallow=False):
    """Compile a lexicon entry. Matches straight and curly apostrophes, and oe for the oe ligature.

    swallow=True also eats a trailing comma and captures the next letter, so
    deleting an opener ("Soyons honnetes, c'est ...") leaves a clean sentence.
    """
    p = re.escape(find).replace(r"\ ", r"\s+").replace("'", "['’]").replace("œ", "(?:œ|oe)")
    p = r"\b" + p + r"\b"
    if swallow:
        p += r"(?:[ \t]*,)?[ \t]*(\w)?"
    return re.compile(p, re.IGNORECASE)
