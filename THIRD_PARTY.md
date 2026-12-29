# Third-party components

Mozhou Docs includes an independent local converter, browser interface, command-line tools and an optional adapter for [Microsoft MarkItDown 0.1.10](https://github.com/microsoft/markitdown/tree/v0.1.10). MarkItDown is licensed under MIT. Its notice is in [MARKITDOWN-LICENSE.txt](MARKITDOWN-LICENSE.txt). Mozhou Docs is an independent project.

The source archive contains the application and dependency manifests. Package managers fetch dependencies separately. See LICENSE for Community License 1.0 and NOTICE.md for previously released MIT material. Third-party libraries and tools retain their original terms.

The Windows x64 portable build uses [CPython 3.13.17](https://www.python.org/downloads/release/python-31317/) with the application and package directories in its search path. See runtime/LICENSE.txt. The application uses pypdf, pdfminer.six, pypdfium2, Pillow and Windows Runtime for PDFs, images and local OCR. Other components include defusedxml, xlrd, olefile, tinytag, markdown-it-py, Beautiful Soup, Requests, youtube-transcript-api and the MCP Python SDK.

The standalone dependency list is in requirements.txt. In a compatibility build, compat-runtime.txt lists additional packages. Packaged components include their distribution metadata and license files under runtime/Lib/site-packages, with additional notices under compat-notices. Preserve notices and review corresponding source and redistribution obligations before distributing third-party runtimes, codecs or plugins.

## mdurl 0.1.2

The URL parser used by the Markdown preview includes the following notice.

~~~text
.parse() is based on Joyent's node.js `url` code:

Copyright Joyent, Inc. and other Node contributors. All rights reserved.
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to
deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or
sell copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS
IN THE SOFTWARE.
~~~
