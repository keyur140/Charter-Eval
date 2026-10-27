# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""HTML rendering (jinja2) and optional PDF output (Playwright with Chromium, if installed)."""
from __future__ import annotations
import base64
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent / "templates"


def img64(path) -> str:
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()


def render_html(template: str, **kw) -> str:
    try:
        import jinja2
    except ImportError as e:  # pragma: no cover
        raise SystemExit("The evidence packs need jinja2: pip install jinja2") from e
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(str(TEMPLATES)), autoescape=False)
    env.globals["zip"] = zip
    from ..authorship import author_html
    env.globals["author_html"] = author_html()
    return env.get_template(template).render(**kw)


def html_to_pdf(html, pdf, header: str) -> str | None:
    """Write a PDF with Playwright if it is available. Returns a message if it is not (the HTML is still written;
    it can be printed to PDF from any browser)."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return (f"PDF not written (Playwright is not installed). Open {html} in a browser and print it to PDF, or run: "
                "pip install playwright && python -m playwright install chromium")
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page()
            pg.goto(Path(html).resolve().as_uri())
            pg.wait_for_timeout(300)
            pg.pdf(path=str(pdf), format="A4", print_background=True, display_header_footer=True,
                   margin=dict(top="18mm", bottom="16mm", left="16mm", right="16mm"),
                   header_template=('<div style="font-size:7px;width:100%;text-align:right;padding-right:16mm;'
                                    f'color:#777;font-family:serif">{header}</div>'),
                   footer_template=('<div style="font-size:7px;width:100%;text-align:center;color:#777;font-family:serif">'
                                    '<span class="pageNumber"></span> / <span class="totalPages"></span></div>'))
            b.close()
    except Exception as e:  # browser missing or failed
        return f"PDF not written ({type(e).__name__}: {e}). The HTML report is complete; print it to PDF from a browser."
    return None
