"""Local image metadata and character recognition using the installed language packs."""
import asyncio
from io import BytesIO
from .core import check, DocumentError, text_block, MAX_TEXT

def recognize(image, lang):
    try:
        from winrt.windows.media.ocr import OcrEngine
        from winrt.windows.globalization import Language
        from winrt.windows.graphics.imaging import SoftwareBitmap, BitmapPixelFormat, BitmapAlphaMode
        from winrt.windows.storage.streams import DataWriter
    except ImportError:
        raise DocumentError("noOCR") from None
    async def scan():
        selection = "zh-Hans-CN" if lang=="zh" else "en-US"
        engine = OcrEngine.try_create_from_language(Language(selection)) or OcrEngine.try_create_from_user_profile_languages()
        check(engine, "noOCR")
        gray=image.convert('L')
        gray.thumbnail((4096,4096))
        writer=DataWriter()
        writer.write_bytes(gray.tobytes())
        bitmap=SoftwareBitmap.create_copy_from_buffer(writer.detach_buffer(), BitmapPixelFormat.GRAY8,
                   gray.width,gray.height,BitmapAlphaMode.IGNORE)
        try:
            result=await engine.recognize_async(bitmap)
            return "\n".join(line.text for line in result.lines)
        finally:
            bitmap.close()
            writer.close()
    try:
        return asyncio.run(scan())
    except DocumentError:
        raise
    except Exception:
        raise DocumentError("noOCR") from None


def image_text(raw,lang):
    from PIL import Image, ImageOps, ExifTags
    with Image.open(BytesIO(raw)) as image:
        check(0<image.width*image.height<=24000000)
        tags=image.getexif()
        facts=[(ExifTags.TAGS[key],str(tags[key])[:200]) for key in (271,272,306,33434,33437,34855,36867,37386)
               if tags.get(key) is not None]
        image=ImageOps.exif_transpose(image)
        if "A" in image.getbands():
            background=Image.new("RGB",image.size,"white")
            background.paste(image,mask=image.getchannel("A"))
            image=background
        dims=f"{image.width} × {image.height}"
        notes=[]
        try:
            import re
            body=re.sub(r"(?<=[\u3400-\u9fff]) +(?=[\u3400-\u9fff])","",recognize(image,lang))
            notes.append("ocr" if body.strip() else "noText")
        except DocumentError:
            body=""
            notes.append("noOCR")
        summary="## "+("图像信息" if lang=="zh" else "Image info")+"\n\n"+dims
        for k,v in facts:
            summary+="\n\n- "+k+" · "+text_block(v)
        return {"text":((text_block(body)+"\n\n") if body else "")+summary+"\n", "notes":notes}


def pdf_markdown(raw,lang,notes,reader):
    from pdfminer.high_level import extract_text
    import re
    try:
        pages=extract_text(BytesIO(raw),maxpages=200).split("\f")
    except Exception:
        pages=[]
    content=[]
    size=0
    bitmap_doc=None
    try:
        for i, page in enumerate(reader.pages):
            text=pages[i].strip() if i<len(pages) else ""
            if not text or "(cid:" in text:
                text=(page.extract_text() or "").strip()
            if not text and i<30:
                try:
                    import pypdfium2 as pdfium
                    if bitmap_doc is None:
                        bitmap_doc=pdfium.PdfDocument(raw)
                    p=bitmap_doc[i]
                    try:
                        w,h=p.get_size()
                        check(w>0 and h>0)
                        scale=min(3,3500/max(w,h))
                        bitmap=p.render(scale=scale)
                        try:
                            text=recognize(bitmap.to_pil(),lang)
                        finally:
                            bitmap.close()
                    finally:
                        p.close()
                    if text.strip():
                        notes.add("ocr")
                except Exception:
                    notes.add("noOCR")
            if not text.strip():
                notes.add("emptyPages")
                continue
            text=re.sub(r"(?<=[\u3400-\u9fff]) +(?=[\u3400-\u9fff])","",text.strip())
            size+=len(text)
            check(size<=MAX_TEXT)
            title = f"第 {i+1} 页" if lang=="zh" else f"Page {i+1}"
            content.append("## "+title+"\n\n"+text_block(text))
    finally:
        if bitmap_doc is not None:
            bitmap_doc.close()
    check(content,"scan")
    return "\n\n".join(content)
