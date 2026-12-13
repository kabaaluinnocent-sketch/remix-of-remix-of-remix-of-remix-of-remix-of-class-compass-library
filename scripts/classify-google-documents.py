#!/usr/bin/env python3
"""Read-only dry-run classifier for the retained Google document catalog.

Class and resource type come from the source category. Subject comes from an
explicit description label, then from conservative title aliases. Ambiguous or
unknown metadata always receives a fallback shelf instead of a guessed value.
"""

import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlparse

GOOGLE_HOSTS = {"drive.google.com", "docs.google.com", "drive.usercontent.google.com"}
CLASSES = {
    "baby": "Baby Class", "middle": "Middle Class", "top": "Top Class",
    **{f"p{number}": f"P{number}" for number in range(1, 8)},
    **{f"s{number}": f"S{number}" for number in range(1, 7)},
}
LEVELS = {
    "nursery-general": "Nursery (All Classes)",
    "primary-general": "Primary (All Classes)",
    "olevel-general": "O-Level (All Classes)",
    "alevel-general": "A-Level (All Classes)",
    "tertiary": "Tertiary",
    "professional": "Professional",
    "select-level": "General Resources",
    "other": "General Resources",
    "general": "General Resources",
}


def normalized(value):
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    value = value.casefold().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


SUBJECT_LABELS = [
    "Accounting", "Agriculture", "Art", "Art and Design", "Biology",
    "Business and Management", "Chemistry", "Commerce", "Computer Studies",
    "Computing and IT", "CRE", "Economics", "Education and Pedagogy",
    "Engineering and Technical Trades", "English", "Entrepreneurship", "French",
    "General Paper", "Geography", "History", "ICT", "IRE", "Kiswahili", "Latin",
    "Law and Legal Studies", "Literature", "Local Language", "Luganda",
    "Mathematics", "Mathematics and Statistics", "Nutrition", "Physical Education",
    "Physics", "Records and Library Science", "Religious Education", "Science",
    "Social Sciences and Humanities", "Social Studies", "Technical Drawing",
    "Reading", "Writing", "Numbers", "Numeracy", "General Knowledge",
]
DESCRIPTION_SUBJECTS = {normalized(label): label for label in SUBJECT_LABELS}
DESCRIPTION_SUBJECTS.update({
    "accounts": "Accounting",
    "computer": "Computer Studies",
    "art and design": "Art and Design",
    "social studies with religious education": "Social Studies",
    "social studies and religious education": "Social Studies",
    "sst": "Social Studies",
    "sst and r e": "Social Studies",
    "sst and re": "Social Studies",
    "english language": "English",
    "integrated science": "Science",
    "science and technology": "Science",
})
AMBIGUOUS_DESCRIPTIONS = {
    "other subjects", "general tertiary resources", "all subjects", "general",
}

# Longest phrases are matched first. A title naming multiple distinct subjects is
# deliberately treated as mixed, not assigned to whichever keyword appears first.
TITLE_PATTERNS = {
    "Social Studies": [r"social studies(?: (?:with|and) religious education)?", r"sst(?:\s*(?:and|&|\+)\s*r\.?e\.?)?"],
    "Religious Education": [r"(?<!christian )(?<!islamic )religious education", r"\br\.?e\.?\b"],
    "CRE": [r"christian religious education", r"\bc\.?r\.?e\.?\b", r"\bdivinity\b"],
    "IRE": [r"islamic religious education", r"\bi\.?r\.?e\.?\b"],
    "Mathematics": [r"\bmathematics\b", r"\bmaths?\b", r"\bmtc\b", r"\bnumeracy\b", r"\bnumber work\b", r"\bnumbers\b"],
    "English": [r"\benglish\b", r"\beng\b"],
    "Science": [r"\bintegrated science\b", r"\bscience\b", r"\bscie\b", r"\bsci\b"],
    "Physics": [r"\bphysics\b", r"\bphy\b"],
    "Chemistry": [r"\bchemistry\b", r"\bchem\b"],
    "Biology": [r"\bbiology\b", r"\bbiol\b"],
    "Geography": [r"\bgeography\b", r"\bgeog\b"],
    "History": [r"\bhistory\b", r"\bhist\b"],
    "Agriculture": [r"\bagriculture\b", r"\bagric\b"],
    "ICT": [r"\bict\b", r"\bsub ict\b"],
    "Computer Studies": [r"\bcomputer studies\b", r"\bcomputer science\b", r"\bcomputer\b"],
    "Commerce": [r"\bcommerce\b"],
    "Accounting": [r"\baccounting\b", r"\baccounts\b"],
    "Economics": [r"\beconomics\b", r"\becon\b"],
    "Entrepreneurship": [r"\bentrepreneurship\b", r"\bent\b"],
    "Literature": [r"\bliterature\b", r"\blit\b"],
    "Kiswahili": [r"\bkiswahili\b", r"\bswahili\b"],
    "Luganda": [r"\bluganda\b"],
    "French": [r"\bfrench\b"],
    "Latin": [r"\blatin\b"],
    "Art and Design": [r"\bart and design\b", r"\bfine art\b"],
    "Art": [r"\bart\b"],
    "Physical Education": [r"\bphysical education\b", r"\bp\.?e\.?\b"],
    "Technical Drawing": [r"\btechnical drawing\b"],
    "General Paper": [r"\bgeneral paper\b", r"\bg\.?p\.?\b"],
    "Business and Management": [r"\bbusiness studies\b", r"\bbusiness and management\b"],
    "Reading": [r"\breading\b"],
    "Writing": [r"\bwriting\b"],
    "General Knowledge": [r"\bgeneral knowledge\b"],
}
TITLE_REGEXES = [(subject, re.compile(pattern, re.IGNORECASE)) for subject, patterns in TITLE_PATTERNS.items() for pattern in patterns]


def is_google(url):
    try:
        parsed = urlparse(url)
        return parsed.scheme == "https" and parsed.hostname in GOOGLE_HOSTS and not parsed.username and not parsed.password
    except ValueError:
        return False


def source_context(category):
    if category.startswith("packages-"):
        class_key = category.removeprefix("packages-")
        return class_key, CLASSES.get(class_key), "Holiday Packages"
    if category.startswith("exams-"):
        class_key = category.removeprefix("exams-")
        return class_key, CLASSES.get(class_key), "Examinations"
    for suffix, resource_type in (("-past-papers", "Past Papers"), ("-notes", "Lesson Notes")):
        if category.endswith(suffix):
            class_key = category.removesuffix(suffix)
            class_key = class_key.removesuffix("-class")
            return class_key, CLASSES.get(class_key), resource_type
    if category in CLASSES:
        return category, CLASSES[category], "Mixed Documents"
    return None, LEVELS.get(category, "General Resources"), "General Documents"


def description_subject(description):
    if "—" not in description:
        return None, False
    label = normalized(description.split("—", 1)[1])
    if label in AMBIGUOUS_DESCRIPTIONS:
        return None, True
    return DESCRIPTION_SUBJECTS.get(label), True


def title_subject(title):
    searchable = re.sub(r"[_]+", " ", title)
    found = {subject for subject, pattern in TITLE_REGEXES if pattern.search(searchable)}
    # Longer subject names include their shorter aliases; these are one subject,
    # not ambiguity. Social Studies with Religious Education is treated likewise.
    if "Art and Design" in found:
        found.discard("Art")
    if "Computer Studies" in found and re.search(r"\bcomputer science\b", searchable, re.IGNORECASE):
        found.discard("Science")
    if "Social Studies" in found and re.search(r"social studies (?:with|and) religious education|sst\s*(?:and|&|\+)\s*r\.?e\.?", searchable, re.IGNORECASE):
        found.discard("Religious Education")
    return next(iter(found)) if len(found) == 1 else None


def fallback_route(class_key, resource_type):
    if not class_key:
        return None
    suffix = {
        "Past Papers": "-past-papers", "Lesson Notes": "-notes",
        "Holiday Packages": "", "Examinations": "", "Mixed Documents": "",
    }[resource_type]
    if resource_type == "Holiday Packages":
        key = f"packages-{class_key}"
    elif resource_type == "Examinations":
        key = f"exams-{class_key}"
    else:
        key = f"{class_key}{suffix}"
    if resource_type == "Past Papers" and class_key in {"baby", "middle", "top"}:
        key = f"{class_key}-class-past-papers"
    return f"/more/{key}"


def classify(category, item):
    class_key, class_label, resource_type = source_context(category)
    description = item.get("description") or ""
    title = item.get("title") or ""
    subject, has_description_label = description_subject(description)
    subject_source = "description" if subject else None
    if not subject and not has_description_label:
        subject = title_subject(title)
        if subject:
            subject_source = "title"
    if not subject:
        subject_source = "fallback"
        subject_label = "Mixed or Unspecified Subjects"
    else:
        subject_label = subject

    if class_key and subject and resource_type != "Mixed Documents":
        placement = "class_resource_subject"
    elif class_key and subject:
        placement = "resource_fallback"
    elif class_key:
        placement = "subject_fallback"
    elif subject:
        placement = "class_resource_fallback"
    else:
        placement = "general_fallback"

    return {
        "category": category,
        "title": title,
        "description": description,
        "url": item["pdfUrl"],
        "classKey": class_key,
        "class": class_label,
        "resourceType": resource_type,
        "subject": subject,
        "subjectLabel": subject_label,
        "subjectSource": subject_source,
        "placement": placement,
        "destination": f"{class_label} → {resource_type} → {subject_label}",
        "fallbackRoute": fallback_route(class_key, resource_type),
    }


def collect_documents(catalog):
    records = []
    for path in sorted(catalog.glob("*.json")):
        if path.name == "index.json":
            continue
        rows = json.loads(path.read_text())
        if not isinstance(rows, list):
            raise ValueError(f"Expected a list in {path}")
        for item in rows:
            if is_google(item.get("pdfUrl", "")):
                records.append((path.stem, item))
    return records


def load_audit(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as handle:
        rows = json.load(handle)
    return {
        (row["category"], row.get("title") or "", row["url"]): row["status"]
        for row in rows
        if row.get("host") in GOOGLE_HOSTS and row.get("status") in {"available", "review"}
    }


def count(values):
    return dict(sorted(Counter(values).items()))


def build_report(catalog, audit_path, expected_total=None, expected_available=None, expected_review=None):
    source = collect_documents(catalog)
    audit = load_audit(audit_path)
    current_keys = {(category, item.get("title") or "", item["pdfUrl"]) for category, item in source}
    if len(current_keys) != len(source):
        raise ValueError("Google source records are not unique by category, title and URL")
    if current_keys != set(audit):
        missing = len(set(audit) - current_keys)
        unexpected = len(current_keys - set(audit))
        raise ValueError(f"Catalog differs from retained audit snapshot: {missing} missing, {unexpected} unexpected")

    statuses = Counter(audit[key] for key in current_keys)
    if expected_total is not None and len(source) != expected_total:
        raise ValueError(f"Expected {expected_total} retained Google records, found {len(source)}")
    if expected_available is not None and statuses["available"] != expected_available:
        raise ValueError(f"Expected {expected_available} available Google records, found {statuses['available']}")
    if expected_review is not None and statuses["review"] != expected_review:
        raise ValueError(f"Expected {expected_review} review Google records, found {statuses['review']}")

    placements = []
    for category, item in source:
        placement = classify(category, item)
        key = (category, item.get("title") or "", item["pdfUrl"])
        placement["auditStatus"] = audit[key]
        placements.append(placement)
    placements.sort(key=lambda row: (row["destination"], row["category"], row["title"], row["url"]))
    fingerprint = hashlib.sha256(json.dumps(sorted(current_keys), ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
    return {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "dryRun": True,
        "catalogModified": False,
        "sourceFingerprint": fingerprint,
        "total": len(placements),
        "audit": dict(sorted(statuses.items())),
        "subjectSources": count(row["subjectSource"] for row in placements),
        "placements": count(row["placement"] for row in placements),
        "classes": count(row["class"] for row in placements),
        "resourceTypes": count(row["resourceType"] for row in placements),
        "subjects": count(row["subjectLabel"] for row in placements),
        "categories": count(row["category"] for row in placements),
        "reviewRecords": [row for row in placements if row["auditStatus"] == "review"],
        "documents": placements,
    }


def markdown(report):
    lines = [
        "# Google document classification dry run", "",
        "No catalog records or application pages were changed. Class and resource type come from the source category; subjects come from the description, then conservative title matching; uncertain records retain a fallback shelf.", "",
        f"- Retained Google records: **{report['total']:,}**",
        f"- Audit available: **{report['audit'].get('available', 0):,}**",
        f"- Audit review retained: **{report['audit'].get('review', 0):,}**",
        f"- Description subjects: **{report['subjectSources'].get('description', 0):,}**",
        f"- Title subjects: **{report['subjectSources'].get('title', 0):,}**",
        f"- Mixed/unspecified subjects: **{report['subjectSources'].get('fallback', 0):,}**",
        f"- Source fingerprint: `{report['sourceFingerprint']}`", "",
    ]
    for heading, key in (("Placement outcomes", "placements"), ("Classes", "classes"), ("Resource types", "resourceTypes"), ("Subjects", "subjects"), ("Source categories", "categories")):
        lines.extend([f"## {heading}", "", "| Value | Documents |", "| --- | ---: |"])
        lines.extend(f"| {name} | {amount:,} |" for name, amount in report[key].items())
        lines.append("")
    lines.extend(["## Retained review records", "", "These remain in the dry run and must not be treated as confirmed missing.", ""])
    for row in report["reviewRecords"]:
        lines.append(f"- **{row['category']}** — {row['title'] or '(untitled)'} — {row['url']}")
    lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path("src/data/new-documents"))
    parser.add_argument("--audit", type=Path, default=Path(".lovable/audits/google-prune-20261213/audit-results.json.gz"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-total", type=int)
    parser.add_argument("--expected-available", type=int)
    parser.add_argument("--expected-review", type=int)
    args = parser.parse_args()
    report = build_report(args.catalog, args.audit, args.expected_total, args.expected_available, args.expected_review)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "placements.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    (args.output / "README.md").write_text(markdown(report))
    print(json.dumps({key: value for key, value in report.items() if key not in {"documents", "reviewRecords"}}, indent=2))


if __name__ == "__main__":
    main()
