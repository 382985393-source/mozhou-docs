import io
import json
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import requests
from mozhou.core import DocumentError,convert
from mozhou.services import assist,fetch_url
from mozhou.bridge import scoped_file
from mozhou.web import preview

def archive(parts):
    b=io.BytesIO()
    with ZipFile(b,"w") as z:
        for name,value in parts.items():
            z.writestr(name,value)
    return b.getvalue()

class Responses:
    status_code=200
    is_redirect=False
    headers={"Content-Type":"text/html"}
    def __init__(self,code=200,data=None):
        self.status_code=code
        self.data=data if data is not None else {"choices":[{"message":{"content":"brief"}}]}
    def __enter__(self):
        return self
    def __exit__(self,*a):
        pass
    def iter_content(self,size):
        yield self.data if isinstance(self.data,bytes) else json.dumps(self.data).encode()

class Tools(unittest.TestCase):
    def test_zip(self):
        r=convert(archive({"plan.txt":"第一项","b.csv":"x,y\n1,2","child.zip":"none"}),"zip")
        self.assertIn("第一项",r["text"])
        self.assertIn("| 1 | 2 |",r["text"])
        self.assertIn("partialArchive",r["notes"])
        for n in ("../doc.txt","/x.md","A:b.csv"):
            with self.assertRaises(DocumentError):
                convert(archive({n:"test"}),"zip")
    def test_html_links(self):
        r=convert(b'<a href="https://example.org/hello">yes</a><a href="javascript:void(0)">no</a>',"html")["text"]
        self.assertIn("[yes](https://example.org/hello)",r)
        self.assertNotIn("javascript",r)
        self.assertNotIn("href=",preview(r))
    def test_xml(self):
        self.assertIn("xml",convert(b"<a>A</a>","xml")["text"])
        with self.assertRaises(DocumentError):
            convert(b'<!DOCTYPE x><a></a>',"xml")
    def test_mail(self):
        x=convert(b'Subject: Budget\r\nFrom: Mei\r\nContent-Type: text/plain\r\n\r\nHello',"eml")
        self.assertIn("Budget",x["text"])
        self.assertIn("Hello",x["text"])
    def test_wav(self):
        b=io.BytesIO()
        with wave.open(b,'wb') as w:
            w.setparams((1,2,16000,0,"NONE","local"))
            w.writeframes(bytes(32000))
        self.assertIn("duration",convert(b.getvalue(),"wav")["text"])
    def test_mcp_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"note.txt"
            p.write_text("hi")
            self.assertEqual(scoped_file(folder,p.name),p.resolve())
            for name in ["../note.txt", ".config", str(p)]:
                with self.assertRaises(DocumentError):
                    scoped_file(folder,name)
    def test_links_restricted(self):
        for url in ["file:///notes.md","http://127.0.0.1:3333/path","https://127.0.0.1/","https://[::1]/"]:
            with self.assertRaises(DocumentError):
                fetch_url(url,"en")
    def test_url(self):
        with patch("mozhou.services.endpoint",return_value=type('U',(),dict(hostname='example.org'))), \
             patch.object(requests.Session,'get',return_value=Responses(data=b'<a href="/help">Guide</a>')):
            self.assertIn("https://example.org/help",fetch_url("https://example.org/a","en")["text"])

    def ask(self,**params):
        return assist(dict(base="http://127.0.0.1:1234/v1",model="unit",text="body",task="summary")|params)
    def test_ai_ok(self):
        with patch.object(requests.Session,'post',return_value=Responses()) as send:
            self.assertEqual(self.ask()["text"],"brief\n")
            self.assertFalse(send.call_args.kwargs["allow_redirects"])
            self.assertEqual(send.call_args.kwargs["json"]["messages"][1]["content"],"body")
            for task in ["todos","vision","clean","zh","en","custom"]:
                self.assertTrue(self.ask(task=task,blob="/9j/",custom="read")["text"])
        with patch.object(requests.Session,'post',return_value=Responses(data={"text":"speech"})):
            self.assertIn("speech",self.ask(task="transcribe",blob="ZmlsZQ==",ext="wav")["text"])
    def test_ai_errors(self):
        for status,key in [(401,"access"),(429,"rate"),(503,"service"),(301,"service")]:
            with patch.object(requests.Session,'post',return_value=Responses(status,b"raw-private-detail")):
                with self.assertRaisesRegex(DocumentError,"^"+key+"$"):
                    self.ask()
        for err,key in [(requests.ConnectionError,"service"),(requests.Timeout,"timeout")]:
            with patch.object(requests.Session,'post',side_effect=err("raw-private-detail")):
                with self.assertRaisesRegex(DocumentError,"^"+key+"$"):
                    self.ask()
        refusal=Responses(data={"choices":[{"message":{"refusal":"raw-private-detail"}}]})
        with patch.object(requests.Session,'post',return_value=refusal):
            with self.assertRaisesRegex(DocumentError,"^refusal$"):
                self.ask()
    def test_ai_restrictions(self):
        for cfg in [dict(base="http://example.org"),dict(base="https://user@example.org"),dict(text="x"*260001),dict(model="")]:
            with self.assertRaises(DocumentError):
                self.ask(**cfg)
