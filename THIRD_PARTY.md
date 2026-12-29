# Third-party components

Mozhou Docs includes an independent local converter, browser interface, command-line tools and an optional adapter for [Microsoft MarkItDown 0.1.10](https://github.com/microsoft/markitdown/tree/v0.1.10). MarkItDown is licensed under MIT. Its notice is in [MARKITDOWN-LICENSE.txt](MARKITDOWN-LICENSE.txt). Mozhou Docs is an independent project.

The source archive contains the application and dependency manifests. Package managers fetch dependencies separately. The MIT license in LICENSE covers the project's own files. Third-party libraries and tools retain their original terms.

The Windows x64 portable build uses [CPython 3.13.17](https://www.python.org/downloads/release/python-31317/) with the application and package directories in its search path. See runtime/LICENSE.txt. The application uses pypdf, pdfminer.six, pypdfium2, Pillow and Windows Runtime for PDFs, images and local OCR. Other components include defusedxml, xlrd, olefile, tinytag, markdown-it-py, Beautiful Soup, Requests, youtube-transcript-api and the MCP Python SDK.

The standalone dependency list is in requirements.txt. In a compatibility build, compat-runtime.txt lists additional packages. Packaged components include their distribution metadata and license files under runtime/Lib/site-packages, with additional notices under compat-notices. Preserve notices and review corresponding source and redistribution obligations before distributing third-party runtimes, codecs or plugins.
