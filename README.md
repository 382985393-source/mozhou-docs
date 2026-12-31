# Mozhou Docs · Batch PDF and Office to Markdown conversion on Windows

[墨舟文档 · 中文使用说明](README.zh-CN.md) · [Changes](CHANGELOG.md) · [Community License 1.0](LICENSE) · [Third-party notices](THIRD_PARTY.md)

## How do I combine a PDF, a Word document and an Excel sheet into one Markdown file?

Open the portable Windows build of Mozhou Docs. Drop in a PDF report, a DOCX document and an XLSX appendix, preview the results, arrange them in order and select **Merge into one**. Choose **Save ZIP** to keep each document separate.

**Local batch conversion.** Up to 20 files at a time, 25 MiB each. Scanned pages require the matching Windows OCR language pack.

[Get the portable Windows x64 build · v0.2.1](https://github.com/382985393-source/mozhou-docs/releases/tag/v0.2.1) · [Run from source](#quick-start) · [CLI, Python and MCP](#cli-python-and-mcp)

![Mozhou Docs converts a PDF, Word document and Excel workbook, then merges the reordered results](https://raw.githubusercontent.com/382985393-source/mozhou-docs/63e4cb6b3c89872512e24184aea90d63e0d42c2f/docs/demo/mozhou-docs-en.gif)

[View the still image](https://github.com/382985393-source/mozhou-docs/blob/63e4cb6b3c89872512e24184aea90d63e0d42c2f/docs/demo/cover-en.png) · *Three sample files converted with the Windows v0.2.1 portable build. The animation shows selected steps and an excerpt of the merged file.*

### Why did OCR skip some scanned PDF pages?

Mozhou Docs v0.2.1 uses Windows OCR. Install the recognition language pack that matches the document. Automatic OCR checks only pages without a text layer among the first 30 PDF pages.

### Does local conversion require an AI service?

Mozhou Docs converts local files without an AI service. Importing a URL contacts the website. For optional AI summaries and image descriptions, review the recipient and the content before sending.

### Do I need Python to batch convert files to Markdown on Windows?

The portable Windows build of Mozhou Docs includes Python. Extract the entire ZIP and launch Start-EN.cmd. Each batch accepts up to 20 files, each up to 25 MiB. The source download requires a separate setup.

### How do I extract text from screenshots in a Word document or PowerPoint deck?

Install the Windows OCR language pack for the text in the images. In Mozhou Docs, select Mozhou + Office OCR before importing the file. Compare the preview against the screenshots for names and numbers before exporting Markdown.

## Use the portable build

1. Extract the entire Windows ZIP. Python is included.
2. Run `Start-EN.cmd` for English or `Start-ZH.cmd` for Simplified Chinese.
3. Select files, review the preview and adjust the order. Choose **Merge into one** or **Save ZIP**.

PowerPoint and EPUB are supported too. The portable build uses the native reader. For optional MarkItDown support, follow the source setup below.

| Task | How to do it |
| --- | --- |
| Read scanned PDFs or images | Use local Windows OCR with an installed language pack. |
| Recover text from pictures in Office files | Choose **Mozhou + Office OCR** before importing. |
| Process a folder with an AI assistant | Run the included MCP server with access to a folder you choose. |
| Compare extraction results | Select either the native converter or the optional MarkItDown reader before importing. |

## Quick start

Download the source with **Code → Download ZIP**, extract it and open a terminal in the folder containing requirements.txt. These commands use Python 3.13 on Windows.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B -m mozhou --open
~~~

For both readers, use **requirements-compat.txt** in the install command. On macOS and Linux, use .venv/bin/python in place of the Windows interpreter path. Local OCR requires Windows.

Choose **Try an example** to convert the included market plan and inventory without using your own files. The CSV inventory becomes a Markdown table you can edit before exporting.

| Item | Quantity | Unit |
| --- | --- | --- |
| Postcards | 80 | cards |
| Tote bags | 20 | bags |
| Bouquets | 30 | bunches |

The workspace listens on loopback. Save your edits before closing the tab. A browser-launched session exits after about 30 idle minutes. If you already have a portable build containing the runtime folder, run **start.cmd** directly.

## Conversion

- Import up to 20 files at once. Each file may be up to 25 MiB. Text inputs and per-file results are limited to 2 MiB. The 240,000-byte preview limit does not truncate downloads. ZIP output accepts up to 25 MiB of uncompressed text.
- The native reader covers DOCX, PPTX, XLSX, XLS, PDF, EPUB, MSG, EML, HTML, delimited data, XML, JSON, notebooks, Markdown, images and audio metadata. ZIP inputs are read in memory, one level deep, with up to 100 files.
- Native XLSX extraction skips hidden sheets, rows and columns. Formulas use cached results when available. PowerPoint speaker notes are included. Windows OCR checks textless pages in the first 30 PDF pages. The pictures option also scans up to 30 embedded images in modern Office files, including possible hidden material.
- Select MarkItDown before importing for an alternate local reading of supported files. Other extensions use the native reader. The footer identifies the active reader. Review exports for hidden content, active Markdown and layout errors.
- Work with trusted documents. Native limits include 200 PDF pages, 300 slides, 100 columns, 80,000 cells and a 45-second timeout. Use an authorized unencrypted copy of a protected document.

## Network and AI

Explicit URL imports fetch public HTTPS pages, documents or existing video captions. Configure a compatible chat service using its base URL, model and optional key in **AI setup**. HTTPS and loopback services are supported. Settings live in this tab only.

Choose **AI tools** to summarize, translate, extract actions, clean up formatting or enter instructions. Review the destination and file count before sending. Text actions send current Markdown, limited to 260 KB per item. Image descriptions send resized JPEG data and require a vision model. Transcription sends original audio to a transcription model. These services may charge for use. Stopping a batch does not retract an in-flight request. Save results separately or append them to the corresponding document.

## CLI, Python and MCP

Run the examples below in the activated virtual environment. Use your own file and folder names.

~~~sh
python -m mozhou notes.docx table.xlsx --out converted
python -m mozhou --engine pictures slides.pptx --stdout
python -m mozhou --engine compat book.epub --stdout
python -m mozhou --stdin txt < notes.txt > result.md
python -m mozhou --mcp documents
~~~

~~~python
from mozhou import convert
print(convert("report.pdf", lang="en"))
print(convert(b"one,two\n1,2", extension="csv"))
~~~

The stdio MCP server reads relative document names inside a designated directory. Choose a dedicated folder. Pass --network only to explicitly allow public URL imports. The portable package provides convert.cmd as a CLI launcher.

The compatibility build includes advanced.cmd for the [official CLI](https://github.com/microsoft/markitdown/blob/v0.1.10/README.md). Its plug-ins, network requests, cloud document intelligence and multimodal content analysis follow their own configuration and permissions. Cloud accounts, credentials and optional third-party plugins are separate.

## Contributing

To run the tests, use `python -B -m unittest discover -s tests`. When reporting a conversion issue, include the file type, operating system and a small example with private data removed.

If Mozhou Docs saved you time, consider giving this repository a **Star** on GitHub.

## License and attribution

**v0.2.1 · Source available** · [Community License 1.0](LICENSE) · [Attribution and prior MIT notice](NOTICE.md)

Personal use, learning, modification, internal business use and free sharing are free of charge. Paid resale, rebranding for sale, bundling with a paid product and paid SaaS require a separate written commercial license. Optional official services may cost extra. Use this repository’s Issues to request a private contact channel. Do not post sensitive information.

See AI setup or --help for attribution. Modified versions must retain the original name, visible copyright credit, license and notices, describe changes and be labeled unofficial. Do not impersonate the project or misuse its name or logo. Prior MIT grants and third-party terms remain unchanged.
