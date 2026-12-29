"""Optional second reader. Only used on explicit request."""
from io import BytesIO
import sys
from zipfile import ZipFile
from importlib.util import find_spec
from .core import MAX_BYTES,MAX_TEXT,DocumentError,check

TYPES=("docx","xlsx","xls","pptx","pdf","csv","html","htm","epub","zip","msg","xml","json","txt","md","png","jpeg","jpg","gif","bmp","webp")
def installed():
    return find_spec("markitdown") is not None

def local(data,ext):
    check(installed(),"notInstalled")
    check(ext in TYPES,"format")
    check(0<len(data)<=MAX_BYTES,"large")
    if ext in ("docx","xlsx","pptx","epub","zip"):
        from .extras import zip_check
        with ZipFile(BytesIO(data)) as archive:
            zip_check(archive)
            if ext=="zip":
                check(len(archive.infolist())<=100)
                check(not any(e.filename.lower().endswith('.zip') for e in archive.infolist()),"complex")
    if ext=="pdf":
        from pypdf import PdfReader
        pdf=PdfReader(BytesIO(data))
        check(not pdf.is_encrypted,"locked")
        check(len(pdf.pages)<=200)
    def offline(event,args):
        if event in ("socket.connect","socket.getaddrinfo","socket.sendto","subprocess.Popen","os.system"):
            raise PermissionError("blocked")
    sys.addaudithook(offline)
    from markitdown import MarkItDown,StreamInfo
    engine=MarkItDown(enable_plugins=False)
    result=engine.convert_stream(BytesIO(data),stream_info=StreamInfo(extension="."+ext))
    text=result.text_content.strip()
    check(text,"empty")
    check(len(text.encode())<MAX_TEXT,"textLimit")
    return {"text":text+"\n","notes":["reviewHidden"] if ext in ("xls","xlsx","pptx","zip") else []}
