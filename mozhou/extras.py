"""Additional local readers. Never unpack an input on disk or follow external links."""
from io import BytesIO
import posixpath
import re
import zipfile
from defusedxml import ElementTree as ET
from pathlib import PurePosixPath
from .core import MAX_BYTES, MAX_TEXT, DocumentError, check, literal, text_block, table, codeblock, decode

from .core import PICTURES, SOUND

def zip_check(archive):
    items=archive.infolist()
    check(len(items)<=1600)
    check(sum(r.file_size for r in items)<=80*1024**2)
    seen=set()
    for entry in items:
        name=entry.filename
        check(not entry.flag_bits & 1,"locked")
        check(entry.file_size<=MAX_BYTES and len(name)<=512)
        check(not name.startswith(("/","\\")) and ".." not in PurePosixPath(name).parts
              and "\\" not in name and ":" not in name and not re.search(r"[\x00-\x1f]",name),"invalid")
        check(name not in seen,"invalid")
        seen.add(name)

def archive_text(raw,lang):
    from .core import FORMATS,convert
    with zipfile.ZipFile(BytesIO(raw)) as z:
        zip_check(z)
        rows=[]
        skipped=False
        notes=set()
        total=0
        entries=[f for f in z.infolist() if not f.is_dir()]
        check(len(entries)<=100)
        for f in entries:
            ext=PurePosixPath(f.filename).suffix[1:].lower()
            if ext not in FORMATS or ext=="zip" or f.filename.startswith("__MACOSX/"):
                skipped=True
                continue
            try:
                result=convert(z.read(f),ext,lang)
            except DocumentError:
                skipped=True
                continue
            block="## "+literal(f.filename)+"\n\n"+result["text"]
            total+=len(block.encode())
            check(total<=MAX_TEXT,"textLimit")
            rows.append(block)
            notes.update(result["notes"])
        check(rows,"empty")
        if skipped:
            notes.add("partialArchive")
        return {"text":"\n\n---\n\n".join(rows),"notes":sorted(notes)}

def epub(raw):
    from .core import Article
    from urllib.parse import unquote
    with zipfile.ZipFile(BytesIO(raw)) as z:
        zip_check(z)
        def xml(name):
            check(z.getinfo(name).file_size<2*1024**2)
            return ET.fromstring(z.read(name),forbid_dtd=True)
        path=xml('META-INF/container.xml').find('.//{*}rootfile').get('full-path')
        root=xml(path)
        htmls={n.get('id'):n.get('href') for n in root.findall('.//{*}manifest/{*}item')
               if n.get('media-type') in ('application/xhtml+xml','text/html')}
        title=root.findtext(".//{*}metadata/{*}title")
        pages=[]
        count=0
        for item in root.findall(".//{*}spine/{*}itemref"):
            ref=htmls.get(item.get('idref'))
            if not ref:
                continue
            name=posixpath.normpath(posixpath.join(posixpath.dirname(path),unquote(ref.split('#')[0])))
            check(name in z.NameToInfo and not name.startswith("../"),"invalid")
            count+=z.getinfo(name).file_size
            check(count<=16*1024**2)
            page=Article()
            page.feed(decode(z.read(name)))
            page.close()
            text=re.sub(r"\n{3,}","\n\n","".join(page.out)).strip()
            if text:
                pages.append(text)
        check(pages,"empty")
        return ("# "+literal(title)+"\n\n" if title else "")+"\n\n".join(pages)

def xls(raw):
    import xlrd
    book=xlrd.open_workbook(file_contents=raw,on_demand=True)
    sheets=[]
    cells=0
    try:
        for name in book.sheet_names():
            s=book.sheet_by_name(name)
            if s.visibility:
                continue
            cells+=s.nrows*s.ncols
            check(cells<=80000 and s.ncols<=100)
            rows=[]
            for r in range(s.nrows):
                values=[]
                for cell in s.row(r):
                    v=cell.value
                    if cell.ctype==xlrd.XL_CELL_DATE:
                        v=xlrd.xldate_as_datetime(v,book.datemode).isoformat(sep=' ')
                    if isinstance(v,float) and v.is_integer():
                        v=int(v)
                    values.append(str(v))
                rows.append(values)
            if rows:
                sheets.append("## "+literal(name)+"\n\n"+table(rows))
            book.unload_sheet(name)
    finally:
        book.release_resources()
    return "\n\n".join(sheets)

def mail(raw,ext):
    if ext=="eml":
        from email import policy
        from email.parser import BytesParser
        message=BytesParser(policy=policy.default).parsebytes(raw)
        meta=[(k,str(message[k])) for k in ("Subject","From","To","Date","Cc") if message[k]]
        body=message.get_body(preferencelist=("plain","html"))
        content=body.get_content() if body else ""
        if body and body.get_content_type()=="text/html":
            from .core import convert
            content=convert(content.encode(),"html")["text"]
        else:
            content=text_block(content)
    else:
        import olefile
        with olefile.OleFileIO(BytesIO(raw)) as z:
            def field(k):
                for suffix,encoding in (('001F','utf-16le'),('001E','cp1252')):
                    name='__substg1.0_'+k+suffix
                    if z.exists(name):
                        return z.openstream(name).read(MAX_TEXT+1).decode(encoding,errors="replace").rstrip('\0')
                return ""
            meta=[("Subject",field("0037")),("From",field("0C1A")),("To",field("0E04")),("Cc",field("0E03"))]
            content=text_block(field("1000"))
            if not content and z.exists("__substg1.0_10130102"):
                from .core import convert
                content=convert(z.openstream("__substg1.0_10130102").read(MAX_TEXT+1),"html")["text"]
    return "\n\n".join(["**"+k+"**  "+literal(v) for k,v in meta if v]+[content])

def notebook(raw):
    import json
    d=json.loads(decode(raw))
    cells=[]
    for cell in d['cells']:
        text=''.join(cell['source'])
        cells.append(text if cell['cell_type']=='markdown' else codeblock(text,''))
    return '\n\n'.join(cells)

def read(raw,ext,lang):
    notes=[]
    if ext in PICTURES:
        from .vision import image_text
        return image_text(raw,lang)
    if ext in SOUND:
        from tinytag import TinyTag
        tag=TinyTag.get(file_obj=BytesIO(raw))
        out="\n\n".join("**"+k+"**  "+literal(str(v)) for k,v in tag.as_dict().items() if v and k not in ('filename','images','other'))
        notes.append("audioLocal")
    elif ext=="zip":
        return archive_text(raw,lang)
    elif ext=="epub":
        out=epub(raw)
    elif ext=="xls":
        out=xls(raw)
        notes.append("reviewHidden")
    elif ext in ("msg","eml"):
        out=mail(raw,ext)
    elif ext=="xhtml":
        from .core import convert
        return convert(raw,"html",lang)
    elif ext=="ipynb":
        out=notebook(raw)
    else:
        check(len(raw)<=MAX_TEXT,"textLimit")
        if ext=="xml":
            ET.fromstring(raw,forbid_dtd=True)
        out=codeblock(decode(raw),ext)
    return {"text":out,"notes":notes}
