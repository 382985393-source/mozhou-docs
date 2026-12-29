"""Mozhou Docs. Local document conversion with explicit online actions."""
__version__ = "0.2.1"


def convert(source, extension="", lang="zh", engine="local"):
    """Return Markdown for bytes, a binary stream, or a local path."""
    from pathlib import Path
    from .core import MAX_BYTES
    from .web import isolated
    if isinstance(source,bytes):
        data=source
    elif hasattr(source,"read"):
        data=source.read(MAX_BYTES+1)
    else:
        path=Path(source)
        extension=extension or path.suffix
        with path.open("rb") as stream:
            data=stream.read(MAX_BYTES+1)
    return isolated(data,extension.lower().lstrip("."),lang,engine)["text"]

