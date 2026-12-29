"""Bounded, in-memory conversion. Inputs are documents, never paths or URLs."""
import csv
import io
import json
import re
from urllib.parse import urlsplit, quote
from html.parser import HTMLParser

BASE = ("pdf", "docx", "xlsx", "pptx", "txt", "md", "csv", "tsv", "html", "htm", "json")
PICTURES = {"jpg","jpeg","png","webp","tif","tiff","bmp","gif"}
SOUND = {"wav","mp3","m4a","flac","ogg","opus","wma","aiff"}
MORE = PICTURES | SOUND | {"xml","zip","epub","xls","msg","eml","xhtml","rst","log","yaml","yml","jsonl","srt","vtt","ipynb"}
FORMATS = BASE + tuple(sorted(MORE))
MAX_BYTES = 25 * 1024 * 1024
MAX_TEXT = 2 * 1024 * 1024
MAX_COLS = 100
MAX_CELLS = 80000


class DocumentError(Exception):
    """Only a fixed error key may cross the local HTTP boundary."""


def link_target(value):
    if not isinstance(value, str) or len(value)>2048 or re.search(r"[\x00-\x1f\\]", value):
        return ""
    try:
        u=urlsplit(value)
        if u.scheme not in ("http","https") or not u.hostname or u.username or u.password:
            return ""
        return quote(value,safe=":/?=&;!@$,%#~*+_-.")
    except ValueError:
        return ""


def check(condition, key="complex"):
    if not condition:
        raise DocumentError(key)


def literal(text):
    s = str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\\x60*_\[\]])", r"\\\1", s)


def text_block(text):
    escaped = literal(text)
    return re.sub(r"^(\s*)(#{1,6}|[-+])(?=\s)", r"\1\\\2", escaped, flags=re.M)


def codeblock(source, language=""):
    n = max([2] + [len(t) for t in re.findall(r"\x60+", source)]) + 1
    fence = "\x60" * n
    return f"{fence}{language}\n{source.rstrip()}\n{fence}"


def table(rows):
    rows = [row for row in rows if any(str(x).strip() for x in row)]
    if not rows:
        return ""
    width = max(map(len, rows))
    check(width <= MAX_COLS and width * len(rows) <= MAX_CELLS)

    def line(row):
        clean = [literal(str(x).strip()).replace("|", r"\|").replace("\r", "").replace("\n", " / ") for x in row]
        return "| " + " | ".join(clean + [""] * (width - len(clean))) + " |"

    return "\n".join([line(rows[0]), line(["---"] * width), *[line(r) for r in rows[1:]]])


def decode(raw):
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        encodings = ["utf-16"]
    else:
        encodings = ["utf-8-sig", "gb18030"]
    for enc in encodings:
        try:
            s = raw.decode(enc)
            check("\x00" not in s, "encoding")
            return s.replace("\r\n", "\n").replace("\r", "\n")
        except UnicodeError:
            continue
    raise DocumentError("encoding")


class Article(HTMLParser):
    """Keep readable text. No network lookups, scripts, raw tags or interactive embeds."""
    SKIP = {"head", "style", "script", "svg", "iframe", "noscript", "template", "object"}
    BLOCK = {"p", "div", "article", "section", "aside", "header", "footer", "blockquote", "ul", "ol"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.cells, self.rows = [], [], [], []
        self.pre = None
        self.cell = None
        self.link = ""

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip.append(tag)
        if self.skip:
            return
        if tag == "pre":
            self.pre = []
        elif tag == "a" and self.pre is None and self.cell is None:
            self.link = link_target(dict(attrs).get("href"))
            if self.link:
                self.out.append("[")
        elif tag == "tr":
            self.cells = []
        elif tag in ("td", "th"):
            self.cell = []
        elif tag == "li":
            self.out.append("\n- ")
        elif tag == "br":
            self.out.append("  \n")
        elif tag in self.BLOCK:
            self.out.append("\n\n")
        elif re.fullmatch("h[1-6]", tag):
            self.out.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag in ("b", "strong", "em", "i") and self.cell is None and self.pre is None:
            self.out.append("**" if tag in ("b", "strong") else "*")

    def handle_data(self, text):
        if self.skip:
            return
        if self.pre is not None:
            self.pre.append(text)
        elif self.cell is not None:
            self.cell.append(text)
        else:
            line = re.sub(r"\s+", " ", text)
            if line.strip() or (self.out and not self.out[-1].endswith("\n")):
                self.out.append(literal(line))

    def handle_endtag(self, tag):
        if self.skip:
            if tag == self.skip[-1]:
                self.skip.pop()
            return
        if tag == "pre" and self.pre is not None:
            self.out.extend(["\n\n", codeblock("".join(self.pre)), "\n\n"])
            self.pre = None
        elif tag == "a" and self.link:
            self.out.append("](" + self.link + ")")
            self.link = ""
        elif tag in ("td", "th") and self.cell is not None:
            self.cells.append("".join(self.cell))
            self.cell = None
        elif tag == "tr":
            self.rows.append(self.cells)
        elif tag == "table":
            self.out.extend(["\n\n", table(self.rows), "\n\n"])
            self.rows = []
        elif tag in self.BLOCK or re.fullmatch("h[1-6]", tag):
            self.out.append("\n\n")
        elif tag in ("b", "strong", "em", "i") and self.cell is None and self.pre is None:
            self.out.append("**" if tag in ("b", "strong") else "*")


def pdf_text(raw, lang, notes):
    from pypdf import PdfReader
    check(raw.startswith(b"%PDF-"), "invalid")
    reader = PdfReader(io.BytesIO(raw), strict=False)
    check(not reader.is_encrypted, "locked")
    check(len(reader.pages) <= 200)
    from .vision import pdf_markdown
    return pdf_markdown(raw,lang,notes,reader)


def convert(data, ext, lang="zh", media_ocr=False):
    ext = ext.lower().lstrip(".")
    check(ext in FORMATS, "format")
    check(data, "empty")
    check(len(data) <= MAX_BYTES, "large")
    notes = set()
    try:
        if ext not in BASE:
            from .extras import read
            doc = read(data,ext,lang)
            notes.update(doc["notes"])
            result = doc["text"]
        elif ext == "pdf":
            result = pdf_text(data, lang, notes)
        elif ext in ("docx", "pptx", "xlsx"):
            from .office import office
            result = office(data, ext, lang, notes, media_ocr)
        else:
            check(len(data) <= MAX_TEXT, "textLimit")
            s = decode(data)
            if ext in ("csv", "tsv"):
                sep = "\t" if ext == "tsv" else ","
                if ext == "csv":
                    try:
                        sep = csv.Sniffer().sniff(s[:8192], delimiters=",;\t").delimiter
                    except csv.Error:
                        pass
                rows = []
                count = 0
                for row in csv.reader(io.StringIO(s), delimiter=sep, strict=True):
                    count += max(len(row), 1)
                    check(len(row) <= MAX_COLS and count <= MAX_CELLS)
                    rows.append(row)
                result = table(rows)
            elif ext in ("html", "htm"):
                page = Article()
                page.feed(s)
                page.close()
                result = re.sub(r"\n{3,}", "\n\n", "".join(page.out))
            elif ext == "json":
                json.loads(s, parse_constant=lambda _: check(False, "invalid"))
                result = codeblock(s, "json")
            elif ext == "txt":
                result = text_block(s)
            else:
                result = s
        result = result.strip("\n") + "\n"
        check(result.strip(), "empty")
        check(len(result.encode("utf-8")) <= MAX_TEXT, "textLimit")
        return {"text": result, "notes": sorted(notes)}
    except DocumentError:
        raise
    except (MemoryError, RecursionError):
        raise DocumentError("complex") from None
    except Exception:
        raise DocumentError("invalid") from None



