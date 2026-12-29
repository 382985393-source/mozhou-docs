"""Read XML parts of modern Office documents. No macros, media or external relationships."""
from datetime import datetime, timedelta
from io import BytesIO
from pathlib import PurePosixPath
import re
from zipfile import ZipFile

from defusedxml import ElementTree as XML

from .core import MAX_COLS, MAX_CELLS, check, literal, table, text_block, link_target


def tag(element):
    return element.tag.rsplit("}", 1)[-1]


def attr(element, name, default=""):
    if element is not None:
        return next((v for k, v in element.attrib.items() if k.rsplit("}", 1)[-1] == name), default)
    return default


def all_text(element):
    return "".join(x.text or "" for x in element.iter() if tag(x) == "t")


def read(archive, path):
    check(path in archive.NameToInfo, "invalid")
    check(archive.getinfo(path).file_size <= 16 * 1024**2)
    return XML.fromstring(archive.read(path), forbid_dtd=True)


def parts(archive, path, element, prefix):
    folder, file = path.rsplit("/", 1)
    main = read(archive, path)
    rel = read(archive, f"{folder}/_rels/{file}.rels")
    paths = {attr(r, "Id"): attr(r, "Target") for r in rel if attr(r, "TargetMode") != "External"}
    for entry in main.iter():
        if tag(entry) != element:
            continue
        rel_id = next((v for k,v in entry.attrib.items() if k.endswith("}id")), None)
        target = paths.get(rel_id)
        if not target:
            continue
        p = str(PurePosixPath(target.lstrip("/") if target.startswith("/") else folder + "/" + target))
        if re.fullmatch(re.escape(folder + "/" + prefix) + r"[A-Za-z0-9_-]+\.xml", p):
            yield entry, p


def paragraph(p, links):
    style = attr(p.find("./{*}pPr/{*}pStyle"), "val").lower()
    outline = attr(p.find("./{*}pPr/{*}outlineLvl"), "val")
    num = p.find("./{*}pPr/{*}numPr")
    match = re.match(r"(?:heading|标题)\s*([1-6])", style)
    depth = 1 if style in ("title", "标题") else int(match[1]) if match else 0
    if outline in ("0", "1", "2", "3", "4", "5"):
        depth = int(outline) + 1
    runs = []
    anchors = {}
    for link in p.iterfind(".//{*}hyperlink"):
        dest = links.get(attr(link, "id"))
        if dest:
            for r in link.iterfind(".//{*}r"):
                anchors[r] = dest
    for run in p.iterfind(".//{*}r"):
        raw = "".join((x.text or "") if tag(x) == "t" else "  \n" if tag(x) in ("br", "cr")
                      else "    " if tag(x) == "tab" else "" for x in run)
        if not raw:
            continue
        s = literal(raw)
        if not depth and s.strip():
            for prop, flag in (("b", "**"), ("i", "*")):
                setting = run.find("./{*}rPr/{*}" + prop)
                if setting is not None and attr(setting, "val") not in ("0", "false", "off"):
                    core = s.strip()
                    s = s.replace(core, flag + core + flag, 1)
        runs.append(f"[{s}]({anchors[run]})" if run in anchors else s)
    content = "".join(runs).strip()
    if not content:
        return ""
    if depth:
        return "#" * depth + " " + content
    if num is not None or style.startswith(("listbullet", "listnumber")):
        level = attr(p.find("./{*}pPr/{*}numPr/{*}ilvl"), "val", "0")
        marker = "1. " if style.startswith("listnumber") else "- "
        return "  " * min(6, int(level)) + marker + content
    if style.startswith("quote"):
        return "> " + content.replace("\n", "\n> ")
    return content


def word(archive):
    body = read(archive, "word/document.xml").find("./{*}body")
    check(body is not None, "invalid")
    rel = "word/_rels/document.xml.rels"
    links = {attr(r,"Id"):link_target(attr(r,"Target")) for r in read(archive,rel)
             if attr(r,"Type").endswith("/hyperlink")} if rel in archive.NameToInfo else {}
    blocks = []
    for item in body:
        if tag(item) == "p":
            value = paragraph(item, links)
        elif tag(item) == "tbl":
            rows = []
            for tr in item.findall("./{*}tr"):
                rows.append([" ".join(all_text(p) for p in c.findall("./{*}p")) for c in tr.findall("./{*}tc")])
            value = table(rows)
        else:
            continue
        if value:
            if blocks and re.match(r"^\s*(?:- |1\. )", value) and re.match(r"^\s*(?:- |1\. )", blocks[-1]):
                blocks[-1] += "\n" + value
            else:
                blocks.append(value)
    return "\n\n".join(blocks)


def slides(archive, lang, notes):
    groups = []
    for index, (entry, path) in enumerate(parts(archive, "ppt/presentation.xml", "sldId", "slides/"), 1):
        check(index <= 300)
        doc = read(archive, path)
        if attr(doc, "show") in ("0", "false"):
            notes.add("hidden")
            continue
        blocks, title = [], ""
        for shape in doc.iter():
            if tag(shape) == "tbl":
                body = table([[all_text(c) for c in row.findall("./{*}tc")] for row in shape.findall("./{*}tr")])
                if body:
                    blocks.append(body)
            if tag(shape) != "sp":
                continue
            kind = attr(shape.find("./{*}nvSpPr/{*}nvPr/{*}ph"), "type")
            if kind in ("dt", "ftr", "sldNum"):
                continue
            for p in shape.findall("./{*}txBody/{*}p"):
                line = literal(all_text(p).strip())
                if not line:
                    continue
                if not title and kind in ("title", "ctrTitle"):
                    title = line
                else:
                    bullet = p.find("./{*}pPr/{*}buChar") is not None
                    blocks.append(("- " if bullet else "") + line)
        rel = "ppt/slides/_rels/" + PurePosixPath(path).name + ".rels"
        if rel in archive.NameToInfo:
            for r in read(archive,rel):
                match = re.fullmatch(r"(?:\.\./|/ppt/)(notesSlides/notesSlide[0-9]+\.xml)",attr(r,"Target"))
                if not match or not attr(r,"Type").endswith("/notesSlide") or attr(r,"TargetMode")=="External":
                    continue
                parts_notes=[]
                for shape in read(archive,"ppt/"+match[1]).iterfind(".//{*}sp"):
                    ph=shape.find("./{*}nvSpPr/{*}nvPr/{*}ph")
                    if attr(ph,"type")!="body":
                        continue
                    parts_notes.extend(text_block(all_text(p).strip()) for p in shape.findall("./{*}txBody/{*}p") if all_text(p).strip())
                if parts_notes:
                    notes.add("speaker")
                    blocks.append(("### 演讲备注" if lang=="zh" else "### Speaker notes")+"\n\n"+"\n".join(parts_notes))
        if title or blocks:
            label = f"第 {index} 张" if lang == "zh" else f"Slide {index}"
            groups.append("## " + (f"{label} · {title}" if title else label) + "\n\n" + "\n\n".join(blocks))
    return "\n\n".join(groups)


def column(ref):
    match = re.fullmatch(r"([A-Z]{1,3})[1-9]\d{0,6}", ref.upper())
    check(match, "invalid")
    value = 0
    for c in match[1]:
        value = value * 26 + ord(c) - 64
    check(1 <= value <= MAX_COLS)
    return value - 1


def spreadsheet(archive, notes):
    strings, date_styles = [], {}
    if "xl/sharedStrings.xml" in archive.NameToInfo:
        strings = [all_text(i) for i in read(archive, "xl/sharedStrings.xml") if tag(i) == "si"]
    if "xl/styles.xml" in archive.NameToInfo:
        styles = read(archive, "xl/styles.xml")
        custom = {int(attr(f, "numFmtId")): attr(f, "formatCode").lower()
                  for f in styles.findall("./{*}numFmts/{*}numFmt")}
        for i, fmt in enumerate(styles.findall("./{*}cellXfs/{*}xf")):
            n = int(attr(fmt, "numFmtId", "0"))
            if n in (14, 15, 16, 17, 22) or re.search(r"y+[-/年 ]*m|d+[-/ ]+m", custom.get(n, "")):
                date_styles[str(i)] = True
    dates = read(archive, "xl/workbook.xml").find("./{*}workbookPr")
    is_1904 = attr(dates, "date1904") in ("1", "true")
    blocks, size = [], 0
    for sheet, path in parts(archive, "xl/workbook.xml", "sheet", "worksheets/"):
        if attr(sheet, "state", "visible") != "visible":
            notes.add("hidden")
            continue
        doc = read(archive, path)
        hidden = set()
        for col in doc.findall("./{*}cols/{*}col"):
            if attr(col, "hidden") in ("1", "true"):
                hidden.update(range(max(0, int(attr(col, "min"))-1), min(MAX_COLS, int(attr(col, "max")))))
                notes.add("hidden")
        rows = []
        for row in doc.findall("./{*}sheetData/{*}row"):
            if attr(row, "hidden") in ("1", "true"):
                notes.add("hidden")
                continue
            values = []
            for cell in row.findall("./{*}c"):
                typ = attr(cell, "t", "n")
                value = cell.findtext("./{*}v", default="")
                formula = cell.find("./{*}f")
                if typ == "inlineStr":
                    value = all_text(cell)
                if not value and formula is None:
                    continue
                pos = column(attr(cell, "r")) if attr(cell, "r") else len(values)
                if pos in hidden:
                    continue
                if formula is not None and not value:
                    value = "=" + (formula.text or "…")
                    notes.add("formula")
                elif typ == "s":
                    check(0 <= int(value) < len(strings), "invalid")
                    value = strings[int(value)]
                elif typ == "b":
                    value = "TRUE" if value == "1" else "FALSE"
                elif typ == "n" and attr(cell, "s", "0") in date_styles:
                    serial = float(value)
                    base = datetime(1904, 1, 1) if is_1904 else datetime(1899, 12, 30)
                    dt = base + timedelta(days=serial + int(not is_1904 and 0 < serial < 60))
                    value = dt.isoformat(" ", timespec="seconds") if serial % 1 else dt.date().isoformat()
                check(pos < MAX_COLS)
                values.extend([""] * max(0, pos + 1 - len(values)))
                values[pos] = value
            if values:
                size += len(values)
                check(size <= MAX_CELLS)
                rows.append(values)
        text = table(rows)
        if text:
            blocks.append("## " + literal(attr(sheet, "name")) + "\n\n" + text)
    return "\n\n".join(blocks)


def office(data, ext, lang, notes, media_ocr=False):
    with ZipFile(BytesIO(data)) as archive:
        files = archive.infolist()
        check(len(files) < 3000 and sum(f.file_size for f in files) <= 80*1024**2)
        check(len(files) == len(archive.NameToInfo), "invalid")
        check(not any(f.flag_bits & 1 for f in files), "locked")
        check("[Content_Types].xml" in archive.NameToInfo, "invalid")
        pictures=[f for f in files if "/media/" in f.filename]
        if ext == "docx":
            result=word(archive)
        elif ext == "xlsx":
            result=spreadsheet(archive, notes)
        else:
            result=slides(archive,lang,notes)
        if pictures and not media_ocr:
            notes.add("media")
        if pictures and media_ocr:
            from .vision import recognize
            from PIL import Image,ImageOps
            notes.add("reviewHidden")
            for i,picture in enumerate(pictures[:30],1):
                if picture.file_size>16*1024**2:
                    notes.add("mediaSkip")
                    continue
                try:
                    with Image.open(BytesIO(archive.read(picture))) as im:
                        check(im.width*im.height<=24000000)
                        words=recognize(ImageOps.exif_transpose(im),lang).strip()
                    if words:
                        words=re.sub(r"(?<=[\u3400-\u9fff]) +(?=[\u3400-\u9fff])","",words)
                        heading=f"图片 {i}" if lang=="zh" else f"Image {i}"
                        result+="\n\n## "+heading+"\n\n"+text_block(words)
                        notes.add("ocr")
                    else:
                        notes.add("mediaSkip")
                except Exception:
                    notes.add("mediaSkip")
            if len(pictures)>30:
                notes.add("mediaSkip")
        return result

