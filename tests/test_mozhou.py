"""Self-contained test fixtures. No user documents, external services or browser required."""
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from http.client import HTTPConnection
from zipfile import ZipFile

from mozhou.core import convert, DocumentError, MAX_BYTES, MAX_TEXT
from mozhou.web import App, KEY, make_archive, preview, isolated


def office(parts):
    data = BytesIO()
    with ZipFile(data, "w") as dst:
        dst.writestr("[Content_Types].xml", "<Types/>")
        for k, v in parts.items():
            dst.writestr(k, v)
    return data.getvalue()


def as_md(raw, ext):
    return convert(raw, ext)["text"]


class Documents(unittest.TestCase):
    def test_text_encodings(self):
        for enc in ["utf-8-sig", "utf-16", "gb18030"]:
            self.assertEqual(as_md("荷塘\r\n秋色".encode(enc), ".TXT"), "荷塘\n秋色\n")

    def test_markdown(self):
        self.assertEqual(as_md(b"# notes\n\n- list", "md"), "# notes\n\n- list\n")

    def test_csv(self):
        md = as_md(b'a,b\n"hello, world",a|b\nx\n', "csv")
        self.assertIn("| hello, world | a\\|b |", md)
        self.assertIn("| x |  |", md)

    def test_tsv(self):
        self.assertIn("| A | B |", as_md(b"A\tB\n1\t2", "tsv"))

    def test_json(self):
        text = json.dumps({"emoji": "🍵", "content": "\x60\x60\x60"}, ensure_ascii=False)
        self.assertTrue(as_md(text.encode(), "json").startswith("\x60"*4+"json\n"))
        with self.assertRaisesRegex(DocumentError, "invalid"):
            as_md(b"[not json]", "json")

    def test_html(self):
        content = b"<head><title>x</title></head><h2>T</h2><ul><li>one</li></ul><script>alert(1)</script>"
        for ext in ("html", "htm"):
            self.assertEqual(as_md(content, ext), "## T\n\n- one\n")

    def test_docx(self):
        doc = """<document><body><p><pPr><pStyle val="Heading2"/></pPr>
        <r><t>Next</t></r></p><p><r><rPr><b/></rPr><t>Bold</t></r></p>
        <tbl><tr><tc><p><r><t>Header</t></r></p></tc></tr></tbl></body></document>"""
        md = as_md(office({"word/document.xml": doc}), "docx")
        self.assertIn("## Next\n\n**Bold**", md)
        self.assertIn("| Header |", md)

    def test_slides_use_declared_order(self):
        parts = {
            "ppt/presentation.xml": '<root xmlns:r="urn:r"><sldId id="200" r:id="b"/><sldId id="201" r:id="a"/></root>',
            "ppt/_rels/presentation.xml.rels": '<rels><x Id="a" Target="slides/slide1.xml"/><x Id="b" Target="slides/slide2.xml"/></rels>'
        }
        for n in [1,2]:
            parts[f"ppt/slides/slide{n}.xml"] = f"<root><sp><txBody><p><r><t>line{n}</t></r></p></txBody></sp></root>"
        md = convert(office(parts), "pptx", "en")["text"]
        self.assertTrue(md.startswith("## Slide 1\n\nline2"))
        self.assertIn("## Slide 2\n\nline1", md)

    def test_xlsx(self):
        parts = {
            "xl/workbook.xml": '<book xmlns:r="urn:r"><sheet name="Tea" r:id="a"/><sheet state="hidden" name="no" r:id="b"/></book>',
            "xl/_rels/workbook.xml.rels": '<rels><x Id="a" Target="/xl/worksheets/sheet1.xml"/><x Id="b" Target="worksheets/sheet2.xml"/></rels>',
            "xl/sharedStrings.xml": "<sst><si><t>Name</t></si></sst>",
            "xl/worksheets/sheet1.xml": """<ws><sheetData><row><c t="s" r="A1"><v>0</v></c><c r="C1"><v>3</v></c></row>
            <row><c r="A2" t="inlineStr"><is><t>Green</t></is></c><c r="C2"><f>1+2</f></c></row>
            <row hidden="1"><c t="n"><v>125</v></c></row></sheetData></ws>"""
        }
        result = convert(office(parts), "xlsx")
        self.assertIn("| Name |  | 3 |", result["text"])
        self.assertIn("| Green |  | =1+2 |", result["text"])
        self.assertNotIn("125", result["text"])
        self.assertEqual(result["notes"], ["formula", "hidden"])

    def test_no_entities_or_unknown_formats(self):
        doc = '<!DOCTYPE doc [<!ENTITY unit "sample">]><doc><body>&unit;</body></doc>'
        for data, fmt, key in [(office({"word/document.xml":doc}), "docx","invalid"),
                                (b"oops","pdf","invalid"),(b"","txt","empty"),(b"x","bin","format"),
                                (b"a"*(MAX_BYTES+1),"txt","large"),(b"a"*(MAX_TEXT+1),"txt","textLimit")]:
            with self.assertRaisesRegex(DocumentError, key):
                convert(data, fmt)

    def test_encrypted_and_blank_pdf(self):
        from pypdf import PdfWriter
        writer = PdfWriter()
        writer.add_blank_page(144, 144)
        for locked in [False, True]:
            if locked:
                writer.encrypt("test")
            buf = BytesIO()
            writer.write(buf)
            with self.assertRaisesRegex(DocumentError, "locked" if locked else "scan"):
                convert(buf.getvalue(), "pdf")

    def test_preview_is_inert(self):
        fragment = preview('<script>bad()</script>\n\n![picture](https://example.invalid/i.png) [read](https://example.invalid)')
        for forbidden in ["<script", "<img", "src=", "href=", "example.invalid"]:
            self.assertNotIn(forbidden, fragment)
        self.assertIn("read", fragment)

    def test_zip(self):
        raw = make_archive([{"name":"墨舟.md","text":"hello"}])
        with ZipFile(BytesIO(raw)) as z:
            self.assertEqual(z.read("墨舟.md"), b"hello")
        for n in ["../foo.md", "COM1.md", "a.exe", ".hidden.md"]:
            with self.assertRaisesRegex(DocumentError, "filename"):
                make_archive([{"name":n,"text":"ok"}])
        with self.assertRaisesRegex(DocumentError, "filename"):
            make_archive([{"name":"Report.md","text":""},{"name":"report.md","text":""}])

    def test_timeout(self):
        with patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("unit",45)):
            with self.assertRaisesRegex(DocumentError, "timeout"):
                isolated(b"hello","txt","zh")

    def test_cli_keeps_existing(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            f = root / "note.txt"
            f.write_text("today",encoding="utf-8")
            original = root / "note.md"
            original.write_text("previous",encoding="utf-8")
            subprocess.run([sys.executable,"-B","-m","mozhou",str(f),"-o",td],check=True,capture_output=True)
            self.assertEqual(original.read_text(),"previous")
            self.assertEqual((root/"note-2.md").read_text(),"today\n")


class Loopback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = App(0)
        threading.Thread(target=cls.app.serve_forever,daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.app.shutdown()
        cls.app.server_close()

    def post(self, headers, data=b"hello"):
        c = HTTPConnection(self.app.host,timeout=12)
        try:
            c.request("POST","/api/convert",body=data,headers=headers)
            res = c.getresponse()
            return res.status,json.loads(res.read())
        finally:
            c.close()

    def test_no_cross_site_posts(self):
        for headers in [{"Origin":self.app.url},{"X-Mozhou":KEY,"Origin":"https://example.invalid"}]:
            self.assertEqual(self.post(headers)[0],403)

    def test_conversion(self):
        h={"Origin":self.app.url,"X-Mozhou":KEY,"X-Format":"txt"}
        self.assertEqual(self.post(h),(200,{"text":"hello\n","notes":[]}))
        h["X-Format"]="pptx"
        self.assertEqual(self.post(h,b"bad"),(422,{"error":"invalid"}))


if __name__=="__main__":
    unittest.main()

