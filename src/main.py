from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader

from htmltopdf import htmltopdf
from mdtohtml import mdtohtml

j2_env = Environment(loader=FileSystemLoader("templates"))

srcdir = Path("markdown")
destdir = Path("publish")


def render_pdf(author: str, content: str, template_name: str):
    template = j2_env.get_template(template_name)
    html = template.render(author=author, content=content)
    assert template.name is not None
    pdf_path = destdir / f"{Path(template.name).stem}.pdf"
    htmltopdf(html, pdf_path)


def main():
    print("Hello from mdpress document builder and publisher!")

    # load config, if config.yaml does not exist load example config
    cfg_path = None
    for candidate in (Path("config.yaml"), Path("config.yaml.example")):
        if candidate.is_file():
            cfg_path = candidate
            break
    if cfg_path is None:
        raise SystemExit("Error: config.yaml or fallback not found - see README")
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    print(f"Loaded config: {cfg_path}")

    # html
    # process configured md modules from srcdir into html and pdf document(s)

    if not srcdir.is_dir():
        raise SystemExit(f"Error: {srcdir} is not a directory or does not exist")

    # mk destdir if not exist
    if not destdir.is_dir():
        destdir.mkdir()

    # validate config
    for key in ("author", "publish"):
        if key not in cfg:
            raise SystemExit("Error: config.yaml missing required key '{key}'")

    author = cfg["author"]
    srclist = [f"{s}.md" for s in cfg["publish"]["sections"]]

    # check that configured modules exist
    missing = [md for md in srclist if not (srcdir / md).is_file()]
    if missing:
        raise SystemExit(f"Error: config sections with no md file: {missing}")

    chunks = []
    for md in srclist:
        print(f"processing module {md}")

        file = Path.joinpath(srcdir, md)
        with file.open(mode="r", encoding="utf-8") as f:
            chunks.append(f.read())

    mdsrc = "".join(chunks)
    rawhtml = mdtohtml(mdsrc)
    base_name = "resume"

    # pretty pdf
    render_pdf(author, rawhtml, "resume-web.template")

    # ats friendly pdf
    render_pdf(author, rawhtml, "resume-ats.template")

    # generate web html with download bar
    download_template = j2_env.get_template("download.template")
    html_template = j2_env.get_template("resume-web.template")
    download_bar = download_template.render(
        web_pdf=f"{base_name}-web.pdf", ats_pdf=f"{base_name}-ats.pdf"
    )

    pubhtml = html_template.render(
        author=author, content=rawhtml, download=download_bar
    )
    html_path = destdir / f"{base_name}.html"
    with html_path.open(mode="w", encoding="utf-8") as f:
        f.write(pubhtml)


if __name__ == "__main__":
    main()
