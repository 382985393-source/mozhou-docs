"""Run the browser workspace or convert documents directly from the terminal."""
import argparse
import json
import logging
import sys
from pathlib import Path

from . import __version__
from .core import MAX_BYTES, DocumentError, convert


def main():
    logging.disable(logging.CRITICAL)
    if len(sys.argv) == 4 and sys.argv[1] in ("--worker","--second","--pictures"):
        try:
            raw=sys.stdin.buffer.read(MAX_BYTES+1)
            if sys.argv[1]=="--second":
                from .compatibility import local
                obj=local(raw,sys.argv[2])
            else:
                obj = convert(raw,sys.argv[2],sys.argv[3],sys.argv[1]=="--pictures")
        except DocumentError as exc:
            obj = {"error": str(exc)}
        except Exception:
            obj = {"error":"invalid"}
        sys.stdout.buffer.write(json.dumps(obj, ensure_ascii=False).encode("utf8"))
        return 0
    parser = argparse.ArgumentParser(prog="mozhou", description="Convert local documents to Markdown",
                                     epilog="墨舟文档 / Mozhou Docs · © 2026 Mozhou contributors · 社区许可 1.0 / Community License 1.0")
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--open", action="store_true", help="Open the browser and exit after 30 idle minutes")
    parser.add_argument("--port", type=int, default=18756)
    parser.add_argument("-o", "--out", type=Path, default=Path("markdown"))
    parser.add_argument("--lang", choices=("en", "zh"), default="zh", help="Page and slide labels")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--url", help="Fetch an HTTPS document or video captions")
    parser.add_argument("--stdin", metavar="EXT", help="Read one binary file from standard input")
    parser.add_argument("--mcp", type=Path, metavar="FOLDER", help="Start a folder-scoped stdio MCP server")
    parser.add_argument("--network", action="store_true", help="Also offer a public HTTPS tool via MCP")
    parser.add_argument("--stdout", action="store_true", help="Print Markdown instead of saving it")
    parser.add_argument("--engine",choices=("local","compat","pictures"),default="local")
    args = parser.parse_args()
    if args.mcp:
        from .bridge import start
        if not args.mcp.is_dir():
            parser.error("Choose a folder for MCP")
        start(args.mcp.resolve(),args.network,args.lang)
        return 0
    if args.url or args.stdin:
        try:
            if args.url:
                from .services import fetch_url
                doc=fetch_url(args.url,args.lang)
            else:
                from .web import isolated
                doc=isolated(sys.stdin.buffer.read(MAX_BYTES+1),args.stdin.lower().lstrip("."),args.lang,args.engine)
            sys.stdout.buffer.write(doc["text"].encode())
            return 0
        except DocumentError as exc:
            print(str(exc),file=sys.stderr)
            return 1
    if not args.files:
        from .web import serve
        return serve(args.port, args.open)
    from .web import isolated
    failed = False
    for src in args.files:
        try:
            with src.open("rb") as f:
                data = f.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise DocumentError("large")
            obj = isolated(data, src.suffix.lower().lstrip("."), args.lang,args.engine)
            if args.stdout:
                sys.stdout.buffer.write(obj["text"].encode())
                continue
            args.out.mkdir(exist_ok=True, parents=True)
            for number in range(1, 10001):
                dst = args.out / (src.stem + (f"-{number}" if number > 1 else "") + ".md")
                try:
                    with dst.open("x", encoding="utf8", newline="\n") as stream:
                        stream.write(obj["text"])
                    break
                except FileExistsError:
                    continue
            else:
                raise DocumentError("filename")
            print(dst, *obj["notes"])
        except (OSError, DocumentError) as exc:
            failed = True
            print(src.name, str(exc) if isinstance(exc, DocumentError) else "io", file=sys.stderr)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())

