"""Serve only documents inside an explicitly chosen folder over stdio."""
from pathlib import Path
from . import convert
from .core import FORMATS, DocumentError

def scoped_file(root,name):
    root=Path(root).resolve(strict=True)
    if not name or ":" in name or Path(name).is_absolute() or any(p.startswith(".") for p in Path(name).parts):
        raise DocumentError("blocked")
    path=(root/name).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file() or path.suffix.lower()[1:] not in FORMATS:
        raise DocumentError("blocked")
    return path

def start(root,network=False,lang="zh"):
    from mcp.server import MCPServer
    app=MCPServer("Mozhou Docs")
    @app.tool()
    def document_to_markdown(relative_file:str)->str:
        """Read a supported document inside the selected folder, by relative name."""
        try:
            return convert(scoped_file(root,relative_file),lang=lang)
        except Exception:
            raise ValueError("Document unavailable") from None
    if network:
        @app.tool()
        def public_url_to_markdown(url:str)->str:
            """Fetch an HTTPS document or existing video transcript."""
            from .services import fetch_url
            try:
                return fetch_url(url,lang)["text"]
            except Exception:
                raise ValueError("Link unavailable") from None
    app.run(transport='stdio')
