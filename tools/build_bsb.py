#!/usr/bin/env python3
"""Convert the BSB USJ folder into Resources/bsb.json for NET Study."""
import json, os, re, sys

CODE_TO_NAME = {
    "GEN": "Genesis", "EXO": "Exodus", "LEV": "Leviticus", "NUM": "Numbers",
    "DEU": "Deuteronomy", "JOS": "Joshua", "JDG": "Judges", "RUT": "Ruth",
    "1SA": "1 Samuel", "2SA": "2 Samuel", "1KI": "1 Kings", "2KI": "2 Kings",
    "1CH": "1 Chronicles", "2CH": "2 Chronicles", "EZR": "Ezra", "NEH": "Nehemiah",
    "EST": "Esther", "JOB": "Job", "PSA": "Psalms", "PRO": "Proverbs",
    "ECC": "Ecclesiastes", "SNG": "Song of Songs", "ISA": "Isaiah", "JER": "Jeremiah",
    "LAM": "Lamentations", "EZK": "Ezekiel", "DAN": "Daniel", "HOS": "Hosea",
    "JOL": "Joel", "AMO": "Amos", "OBA": "Obadiah", "JON": "Jonah", "MIC": "Micah",
    "NAM": "Nahum", "HAB": "Habakkuk", "ZEP": "Zephaniah", "HAG": "Haggai",
    "ZEC": "Zechariah", "MAL": "Malachi", "MAT": "Matthew", "MRK": "Mark",
    "LUK": "Luke", "JHN": "John", "ACT": "Acts", "ROM": "Romans",
    "1CO": "1 Corinthians", "2CO": "2 Corinthians", "GAL": "Galatians",
    "EPH": "Ephesians", "PHP": "Philippians", "COL": "Colossians",
    "1TH": "1 Thessalonians", "2TH": "2 Thessalonians", "1TI": "1 Timothy",
    "2TI": "2 Timothy", "TIT": "Titus", "PHM": "Philemon", "HEB": "Hebrews",
    "JAS": "James", "1PE": "1 Peter", "2PE": "2 Peter", "1JN": "1 John",
    "2JN": "2 John", "3JN": "3 John", "JUD": "Jude", "REV": "Revelation",
}

def extract(path):
    doc = json.load(open(path, encoding="utf-8"))
    chapters = {}
    state = {"chapter": None, "verse": None, "buf": []}

    def flush():
        if state["chapter"] is not None and state["verse"] is not None:
            text = re.sub(r"\s+", " ", "".join(state["buf"])).strip()
            chapters.setdefault(str(state["chapter"]), {})[str(state["verse"])] = text
        state["buf"] = []

    def walk(node):
        if isinstance(node, str):
            state["buf"].append(node)
            return
        if isinstance(node, list):
            for child in node:
                walk(child)
            return
        kind = node.get("type")
        if kind == "chapter":
            flush()
            state["chapter"] = node.get("number")
            state["verse"] = None
            return
        if kind == "verse":
            flush()
            state["verse"] = node.get("number")
            return
        # Footnotes carry translators' notes and cross references, not verse text.
        if kind in ("note", "ref"):
            return
        if kind == "para":
            state["buf"].append(" ")
        for child in node.get("content", []):
            walk(child)

    walk(doc.get("content", []))
    flush()
    return chapters

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "bsb_usj")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "..", "resources", "bsb.json")
    books = {}
    for code, name in CODE_TO_NAME.items():
        path = os.path.join(src, code + ".usj")
        if not os.path.exists(path):
            raise SystemExit(f"missing {path}")
        books[name] = extract(path)
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"books": books}, f, ensure_ascii=False, separators=(",", ":"))
    total = sum(len(vs) for chs in books.values() for vs in chs.values())
    print(f"wrote {out}: {len(books)} books, {total} verses, {os.path.getsize(out):,} bytes")

if __name__ == "__main__":
    main()
