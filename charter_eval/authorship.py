# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""Authorship metadata, printed on every report, run card and evidence pack the harness writes."""
from __future__ import annotations

AUTHOR = {
    "name": "KEYUR SHAILESHKUMAR PATEL",
    "orcid": "https://orcid.org/0009-0008-5261-043X",
    "affiliations": [
        "MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK",
        "Independent researcher",
    ],
    "note": "Conducted independently; not an official Brunel University London project.",
}


def author_line() -> str:
    """One line of Markdown for report headers."""
    a = AUTHOR
    return (f"**Author:** {a['name']} (ORCID {a['orcid']}); " + "; ".join(a["affiliations"]) + f". *{a['note']}*")


def author_html() -> str:
    a = AUTHOR
    return (f'<div class="author"><b>{a["name"]}</b> &middot; ORCID {a["orcid"]}<br>'
            + " &middot; ".join(f"{i}) {x}" for i, x in enumerate(a["affiliations"], 1))
            + f'<br><i>{a["note"]}</i></div>')
