"""Read-only, resumable harvest of Teacher.ac's public Ugandan document links.

Run with --output /tmp/teacher-ac-harvest; importing the reviewed snapshot is separate.
Only source-assigned classes are used: mixed sets stay in their broad source level.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import time
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup
import requests

UGANDA_INDEX = "https://teacher.ac/resources-for-ugandan-schools/"
PRIMARY_INDEX = "https://teacher.ac/uganda-primary-schools-resources/"
DOCUMENT_EXTENSIONS = {"pdf", "doc", "docx", "ppt", "pptx", "xls", "xlsx", "pps", "ppsx", "odt", "ods", "odp", "rtf", "txt", "zip", "rar", "7z", "tar", "gz", "tgz", "bz2", "xz", "zipx"}
CLASS_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}
SECTION_NAMES = {"Notes": "Lesson Notes", "Exams": "Past Papers", "Schemes of Work": "Schemes Of Work"}


def safe_teacher_url(url, base=UGANDA_INDEX, document=False):
    """Return a normalized public Teacher.ac URL, or None for another host/path."""
    try:
        absolute = urljoin(base, url.strip())
        parsed = urlsplit(absolute)
        if (parsed.scheme != "https" or parsed.netloc != "teacher.ac"
                or parsed.username or parsed.password or parsed.port):
            return None
        path = re.sub(r"/{2,}", "/", parsed.path)
        decoded = unquote(path)
        if "\\" in decoded or any(ord(char) < 32 for char in decoded) or any(segment in {".", ".."} for segment in decoded.split("/")):
            return None
        if document:
            extension = Path(path).suffix.lstrip(".").lower()
            if not path.startswith("/wp-content/uploads/") or extension not in DOCUMENT_EXTENSIONS:
                return None
        return urlunsplit(("https", parsed.netloc, path, parsed.query, ""))
    except (TypeError, ValueError):
        return None


def source_pages(html, page_url, index_kind):
    """Read class and section assignments from source link labels, never file titles."""
    soup = BeautifulSoup(html, "html.parser")
    content = soup.select_one(".entry-content") or soup
    pages = []
    seen = set()
    for anchor in content.find_all("a", href=True):
        label = anchor.get_text(" ", strip=True)
        compact = re.sub(r"\s+", " ", label)
        assignment = None
        if index_kind == "uganda":
            if compact.upper() == "NURSERY NOTES FOR TOP CLASS":
                assignment = ("top", "Top Class", "Lesson Notes", compact)
            elif re.fullmatch(r"PRIMARY RESOURCES(?: SET)? \d+", compact, re.I):
                assignment = ("primary", "Primary School", "Other Documents", compact)
            elif re.fullmatch(r"O-LEVEL RESOURCES SET \d+", compact, re.I):
                assignment = ("secondary-o-level", "Ordinary Level", "Other Documents", compact)
        else:
            match = re.fullmatch(r"Primary (One|Two|Three|Four|Five|Six|Seven) P\.([1-7]) (Notes|Exams|Schemes of Work)", compact, re.I)
            if match:
                word, number, source_section = match.groups()
                if CLASS_WORDS[word.lower()] == int(number):
                    class_key = f"p{number}"
                    section = next(value for key, value in SECTION_NAMES.items() if key.lower() == source_section.lower())
                    assignment = (class_key, f"Primary {word.title()}", section, compact)
        if not assignment:
            continue
        url = safe_teacher_url(anchor["href"], page_url)
        if not url or url in seen:
            continue
        seen.add(url)
        class_key, class_title, section, collection = assignment
        pages.append({"url": url, "sourceClass": class_key, "classTitle": class_title,
                      "sourceSection": section, "sourceCollection": collection})
    return pages


def document_links(html, page):
    """Extract unique direct public documents and retain their source-page context."""
    soup = BeautifulSoup(html, "html.parser")
    content = soup.select_one(".entry-content") or soup
    title = soup.title.get_text(" ", strip=True).removesuffix(" – Teacher.ac") if soup.title else page["sourceCollection"]
    rows = {}
    rejected = []
    for anchor in content.find_all("a", href=True):
        raw = anchor["href"]
        url = safe_teacher_url(raw, page["finalUrl"], document=True)
        if not url:
            # Report only links that look like documents; navigation links are irrelevant.
            if Path(urlsplit(raw).path).suffix.lstrip(".").lower() in DOCUMENT_EXTENSIONS:
                rejected.append({"sourcePage": page["finalUrl"], "url": raw, "reason": "Not a public Teacher.ac upload URL"})
            continue
        label = re.sub(r"\s+", " ", anchor.get_text(" ", strip=True))
        if url in rows:
            if label and not rows[url]["title"]:
                rows[url]["title"] = label
            continue
        fallback = unquote(Path(urlsplit(url).path).name)
        rows[url] = {"title": label or fallback, "description": f"{page['sourceCollection']} — Teacher.ac",
                     "price": "", "pdfUrl": url, "format": Path(urlsplit(url).path).suffix.lstrip(".").lower(),
                     "sourcePage": page["finalUrl"], "sourceCollection": page["sourceCollection"],
                     "sourcePageTitle": title}
    return list(rows.values()), rejected


def fetch_source(url):
    """Validate every redirect before requesting it and bound streamed page bytes."""
    target = safe_teacher_url(url)
    for _ in range(6):
        if not target:
            raise ValueError("Source outside Teacher.ac")
        with requests.get(target, headers={"User-Agent": "KyengeraParentsSchoolLibrary/1.0"},
                          timeout=(8, 35), allow_redirects=False, stream=True) as response:
            if response.status_code in {301, 302, 303, 307, 308}:
                target = safe_teacher_url(response.headers.get("Location", ""), target)
                continue
            response.raise_for_status()
            body = bytearray()
            for chunk in response.iter_content(65536):
                body.extend(chunk)
                if len(body) > 3_000_000:
                    raise ValueError("Source page exceeded the size bound")
            return target, response.status_code, body.decode(response.encoding or "utf-8", errors="replace")
    raise ValueError("Too many source redirects")


def fetch_page(page, cache, retries=3):
    key = hashlib.sha256(page["url"].encode()).hexdigest()[:24]
    body_path = cache / f"{key}.html"
    meta_path = cache / f"{key}.json"
    if body_path.exists() and meta_path.exists():
        return {**page, **json.loads(meta_path.read_text()), "html": body_path.read_text()}
    result = dict(page)
    for attempt in range(retries):
        try:
            final_url, status, html = fetch_source(page["url"])
            result.update(finalUrl=final_url, httpStatus=status)
            body_path.write_text(html)
            meta_path.write_text(json.dumps({"finalUrl": final_url, "httpStatus": status}, indent=2) + "\n")
            result["html"] = html
            return result
        except (requests.RequestException, ValueError) as error:
            result["error"] = type(error).__name__
            result["attempts"] = attempt + 1
            if attempt + 1 < retries:
                time.sleep(0.5 * (attempt + 1))
    return result


def harvest(output, workers=3):
    cache = output / "pages"
    cache.mkdir(parents=True, exist_ok=True)
    indexes = [{"url": UGANDA_INDEX, "kind": "uganda"}, {"url": PRIMARY_INDEX, "kind": "primary"}]
    with ThreadPoolExecutor(max_workers=2) as pool:
        fetched_indexes = list(pool.map(lambda page: fetch_page(page, cache), indexes))
    failures = [page for page in fetched_indexes if "html" not in page]
    if failures:
        raise RuntimeError(f"Could not fetch {len(failures)} source index pages")
    pages = []
    for index in fetched_indexes:
        pages.extend(source_pages(index["html"], index["finalUrl"], index["kind"]))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        fetched = list(pool.map(lambda page: fetch_page(page, cache), pages))
    classes = {}
    rejected = []
    empty_pages = []
    failed_pages = []
    source_links = 0
    for page in fetched:
        if "html" not in page:
            failed_pages.append({key: value for key, value in page.items() if key != "html"})
            continue
        rows, bad = document_links(html=page["html"], page=page)
        rejected.extend(bad)
        source_links += len(rows)
        if not rows:
            empty_pages.append(page["finalUrl"])
        class_data = classes.setdefault(page["sourceClass"], {"title": page["classTitle"], "sections": {}})
        section = class_data["sections"].setdefault(page["sourceSection"], [])
        existing = {row["pdfUrl"] for row in section}
        section.extend(row for row in rows if row["pdfUrl"] not in existing)
    snapshot = {"source": "Teacher.ac", "sourceIndexes": [UGANDA_INDEX, PRIMARY_INDEX], "classes": classes}
    (output / "teacher-ac.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n")
    (output / "rejected-links.json").write_text(json.dumps(rejected, ensure_ascii=False, indent=2) + "\n")
    placements = [row for group in classes.values() for rows in group["sections"].values() for row in rows]
    urls = [row["pdfUrl"] for row in placements]
    summary = {"sourcePages": len(pages), "fetchedPages": len(fetched) - len(failed_pages),
               "failedPages": failed_pages, "emptyPages": empty_pages, "sourceLinks": source_links,
               "placements": len(placements), "uniqueLinkedFiles": len(set(urls)),
               "duplicatePlacements": len(urls) - len(set(urls)), "rejectedFileLinks": len(rejected),
               # Counts are keyed by source class, derived without inspecting document titles.
               "placementsByClass": {key: sum(len(rows) for rows in group["sections"].values()) for key, group in sorted(classes.items())}}
    (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=3, choices=range(1, 5))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    print(json.dumps(harvest(args.output, args.workers), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
