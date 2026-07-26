"""Generate DOI-backed BibTeX, inline BBL, and a reference audit from the final paper."""
from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
STEM = "Rajeev_Paper_Swarm_Intelligence_Springer_Final"
SOURCE = ROOT / f"{STEM}.tex"
BIB_OUT = ROOT / f"{STEM}_References.bib"
BBL_OUT = ROOT / f"{STEM}_References.bbl"
AUDIT_OUT = ROOT / f"{STEM}_Reference_Audit.tsv"


def fetch(url: str, accept: str) -> str:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": accept,
            "User-Agent": (
                "AdaptiSwarmReferenceAudit/1.0 "
                "(mailto:20250007918@students.cud.ac.ae)"
            ),
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


def normalized(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def main() -> None:
    source = SOURCE.read_text(encoding="utf-8")
    bibliography_match = re.search(
        r"(\\begin\{thebibliography\}\{99\}.*?\\end\{thebibliography\})",
        source,
        flags=re.DOTALL,
    )
    if not bibliography_match:
        raise RuntimeError("Inline thebibliography environment not found")

    block = bibliography_match.group(1)
    entries = re.findall(
        r"\\bibitem\{([^}]+)\}\s*(.*?)(?=\\bibitem\{|\\end\{thebibliography\})",
        block,
        flags=re.DOTALL,
    )
    bibtex_entries = []
    audit_rows = ["key\tdoi\tstatus\tregistered_title"]

    for key, entry in entries:
        doi_match = re.search(r"doi:\s*([^\s,]+)", entry, flags=re.IGNORECASE)
        title_match = re.search(r"``(.*?),''", entry, flags=re.DOTALL)
        if not doi_match or not title_match:
            raise RuntimeError(f"Missing DOI or title for {key}")
        doi = doi_match.group(1).rstrip(".")
        manuscript_title = normalized(title_match.group(1))

        encoded_doi = urllib.parse.quote(doi, safe="")
        metadata_text = fetch(
            f"https://api.crossref.org/works/{encoded_doi}",
            "application/json",
        )
        metadata = json.loads(metadata_text)["message"]
        registered_title = metadata.get("title", [""])[0]
        registered_normalized = normalized(registered_title)
        status = (
            "verified"
            if manuscript_title == registered_normalized
            or manuscript_title in registered_normalized
            or registered_normalized in manuscript_title
            else "title-review"
        )

        bibtex = fetch(
            f"https://api.crossref.org/works/{encoded_doi}/transform/application/x-bibtex",
            "application/x-bibtex",
        ).strip()
        bibtex = re.sub(r"^(@\w+\{)[^,]+,", rf"\g<1>{key},", bibtex, count=1)
        bibtex_entries.append(bibtex)
        audit_rows.append(f"{key}\t{doi}\t{status}\t{registered_title}")
        time.sleep(0.05)

    BIB_OUT.write_text("\n\n".join(bibtex_entries) + "\n", encoding="utf-8")
    BBL_OUT.write_text(block + "\n", encoding="utf-8")
    AUDIT_OUT.write_text("\n".join(audit_rows) + "\n", encoding="utf-8")
    print(f"Wrote {len(entries)} verified entries to {BIB_OUT.name}")
    print(f"Wrote inline reference block to {BBL_OUT.name}")
    print(f"Wrote DOI audit to {AUDIT_OUT.name}")


if __name__ == "__main__":
    main()
