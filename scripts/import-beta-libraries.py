"""Import fixed scraped snapshots into Beta categories; never fetch or prune existing data."""
import argparse
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

teacher_spec = importlib.util.spec_from_file_location("teacher_ac_harvest", Path(__file__).with_name("harvest-teacher-ac.py"))
teacher = importlib.util.module_from_spec(teacher_spec)
teacher_spec.loader.exec_module(teacher)


def category_for(class_key, section):
    """Use the source's class assignment, never guess a class from its title."""
    if class_key in ("baby", "middle", "top"):
        if section == "Past Papers":
            return f"{class_key}-class-past-papers"
        if section == "Holiday Packages":
            return f"packages-{class_key}"
        return class_key
    if re.fullmatch(r"p[1-7]|s[1-6]", class_key):
        if section == "Lesson Notes":
            return f"{class_key}-notes"
        if section == "Past Papers":
            return f"{class_key}-past-papers"
        if section == "Holiday Packages":
            return f"packages-{class_key}"
        return class_key
    if class_key.startswith("tertiary-") or class_key == "university":
        return "tertiary"
    if class_key.startswith("vocational-"):
        return "professional"
    return {
        "nursery": "nursery-general", "primary": "primary-general",
        "secondary-a-level": "alevel-general",
        "secondary-o-level": "olevel-general",
        "secondary-advanced-level-sciences": "alevel-general",
        "secondary-advanced-level-arts": "alevel-general",
        "secondary-ordinary-level": "olevel-general", "books": "general",
    }.get(class_key, "other")


def import_library(data, directory, site):
    index_path = directory / "index.json"
    index = json.loads(index_path.read_text())
    categories = {entry["key"] for entry in index}
    loaded = {}
    seen = {}
    rejected = []
    counts = Counter()
    unique = set()
    for class_key, class_data in data["classes"].items():
        for section, rows in class_data["sections"].items():
            category = category_for(class_key, section)
            if category not in categories:
                raise ValueError(f"Unknown destination category: {category}")
            for row in rows:
                url = row.get("pdfUrl", "")
                parsed = urlsplit(url)
                expected_host = {"exoticnotes": "exoticnotes.com", "tutorview": "api.tutorview.net", "teacher-ac": "teacher.ac"}[site]
                if parsed.scheme != "https" or parsed.hostname != expected_host or parsed.username or parsed.password or parsed.port or (site == "teacher-ac" and teacher.safe_teacher_url(url, document=True) != url):
                    rejected.append({"sourceClass": class_key, "sourceSection": section,
                                     "reason": "Missing or invalid public file URL", "record": row})
                    continue
                unique.add(url)
                if category not in loaded:
                    loaded[category] = json.loads((directory / f"{category}.json").read_text())
                    seen[category] = {r.get("pdfUrl", "") for r in loaded[category]}
                if url in seen[category]:
                    counts["duplicatePlacementsSkipped"] += 1
                    continue
                item = dict(row)
                item["title"] = (row.get("title") or "").strip()
                item["price"] = row.get("price") if row.get("price") is not None else ""
                # Preserve the precise course and document type when broad levels share a page.
                context = f"{class_data.get('title', class_key)} — {section}"
                description = (row.get("description") or "").strip()
                item["description"] = f"{context} — {description}" if description else context
                item["sourceClass"] = class_key
                item["sourceSection"] = section
                loaded[category].append(item)
                seen[category].add(url)
                counts["addedPlacements"] += 1
    for category, rows in loaded.items():
        path = directory / f"{category}.json"
        if json.loads(path.read_text()) != rows:
            path.write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")))
    for entry in index:
        if entry["key"] in loaded:
            entry["count"] = len(loaded[entry["key"]])
    if json.loads(index_path.read_text()) != index:
        index_path.write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")))
    return {"site": site, "uniqueLinkedFiles": len(unique), **counts,
            "recordsWithoutUsableFileLinks": len(rejected)}, rejected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exoticnotes", type=Path)
    parser.add_argument("--tutorview", type=Path)
    parser.add_argument("--teacher-ac", type=Path)
    parser.add_argument("--catalog", type=Path, default=Path("src/data/new-documents"))
    parser.add_argument("--report", type=Path, default=Path(".lovable/imports/beta-libraries"))
    args = parser.parse_args()
    args.report.mkdir(parents=True, exist_ok=True)
    summaries = []
    for site in ("exoticnotes", "tutorview", "teacher-ac"):
        snapshot = getattr(args, site.replace("-", "_"))
        if not snapshot:
            continue
        data = json.loads(snapshot.read_text())
        summary, rejected = import_library(data, args.catalog, site)
        summaries.append(summary)
        (args.report / f"{site}-unlinked.json").write_text(json.dumps(rejected, ensure_ascii=False, indent=2) + "\n")
    (args.report / "summary.json").write_text(json.dumps(summaries, indent=2) + "\n")
    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()