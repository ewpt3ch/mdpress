from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader

from htmltopdf import htmltopdf
from mdtohtml import mdtohtml

j2_env = Environment(loader=FileSystemLoader("templates"))

srcdir = Path("markdown")
destdir = Path("publish")


def read_sections(sections: list[str]) -> str:
    chunks = []
    for s in sections:
        md = f"{s}.md"
        print(f"processing module {md}")
        with (srcdir / md).open(encoding="utf-8") as f:
            chunks.append(f.read())
    return "".join(chunks)


def with_download_bar(doc_name: str, outputs: list[dict]) -> str:
    pdfs = [
        f"{out.get('name', f'{doc_name}-{out["template"]}')}.pdf"
        for out in outputs
        if out["type"] == "pdf"
    ]
    template = j2_env.get_template("download.template")
    return template.render(pdfs=pdfs)


def build_document(author: str, doc_name: str, doc: dict) -> None:
    rawhtml = mdtohtml(read_sections(doc["sections"]))
    pdfs = []
    for out in doc["outputs"]:
        template = j2_env.get_template(f"{out['template']}.template")
        if out["type"] == "pdf":
            filename = f"{out.get('name', f'{doc_name}-{out["template"]}')}.pdf"
            htmltopdf(
                template.render(author=author, content=rawhtml), destdir / filename
            )
            pdfs.append(filename)
        elif out["type"] == "html":
            download_template = j2_env.get_template("download.template")
            bar = download_template.render(pdfs=pdfs)  # see note below
            html = template.render(author=author, content=rawhtml, download=bar)
            (destdir / f"{doc_name}.html").write_text(html, encoding="utf-8")
        else:
            raise SystemExit(
                f"Error: unknown output type '{out['type']}' in '{doc_name}'"
            )


def main():
    print("Hello from mdpress document builder and publisher!")

    # load config, fallback to example config
    cfg_path = None
    for candidate in (Path("config.yaml"), Path("config.yaml.example")):
        if candidate.is_file():
            cfg_path = candidate
            break
    if cfg_path is None:
        raise SystemExit("Error: config.yaml or fallback not found - see README")
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    print(f"Loaded config: {cfg_path}")

    # validate config and environment
    if not srcdir.is_dir():
        raise SystemExit(f"Error: {srcdir} is not a directory or does not exist")

    for key in ("author", "documents"):
        if key not in cfg:
            raise SystemExit("Error: config.yaml missing required key '{key}'")

    for doc_name, doc in cfg["documents"].items():
        missing = [s for s in doc["sections"] if not (srcdir / f"{s}.md").is_file()]
        if missing:
            raise SystemExit(f"Error: '{doc_name}' sections with no md file: {missing}")

    if not destdir.is_dir():
        destdir.mkdir()

    for doc_name, doc in cfg["documents"].items():
        print(f"building document '{doc_name}'")
        build_document(cfg["author"], doc_name, doc)


if __name__ == "__main__":
    main()
