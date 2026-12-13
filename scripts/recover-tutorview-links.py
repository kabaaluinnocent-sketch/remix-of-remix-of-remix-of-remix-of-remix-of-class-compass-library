"""Read-only, resumable recovery of public TutorView metadata into an offline snapshot.

Run with --output /tmp/tutorview-recovery; importing is a separate, reviewed step.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

import requests


def decode_metadata(text, expected_id):
    # TutorView appends a second JSON object when its thumbnail generator fails.
    payload, end = json.JSONDecoder().raw_decode(text.lstrip())
    data = payload.get("data")
    if payload.get("status") != 200 or not isinstance(data, dict):
        raise ValueError("Metadata unavailable")
    if str(data.get("ID")) != str(expected_id):
        raise ValueError("Metadata belongs to another record")
    url = data.get("pdf_url", "")
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or parsed.hostname != "api.tutorview.net"
            or parsed.username or parsed.password or parsed.port
            or parsed.path.rstrip("/") != "/api/v1/main/r2_file"
            or not parse_qs(parsed.query).get("file")):
        raise ValueError("Missing or invalid public file URL")
    return data, bool(text.lstrip()[end:].strip())


def recover(entry, output):
    record = entry["record"]
    path = output / f'{record["tutorviewId"]}.json'
    if path.exists():
        return json.loads(path.read_text())
    number = parse_qs(urlsplit(record["sourcePage"]).query).get("id", [""])[0]
    result = {"sourceClass": entry["sourceClass"], "sourceSection": entry["sourceSection"],
              "record": record, "recovered": False}
    if not number:
        return {**result, "reason": "Missing source identifier"}
    for attempt in range(3):
        try:
            response = requests.get(
                "https://api.tutorview.net/api/v1/main/pdf-info/" + quote(number, safe=""),
                headers={"Accept": "application/json"}, timeout=(5, 20))
            response.raise_for_status()
            data, noise = decode_metadata(response.text, record["tutorviewId"])
            recovered = {**record, "pdfUrl": data["pdf_url"]}
            filename = data.get("file_name", "")
            recovered["format"] = Path(filename).suffix.lstrip(".").lower()
            result.update(record=recovered, recovered=True, trailingServerNoise=noise)
            break
        except (requests.RequestException, ValueError, TypeError, AttributeError) as error:
            result["reason"] = type(error).__name__
            result["attempts"] = attempt + 1
    if result["recovered"]:
        path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(".lovable/imports/beta-libraries/tutorview-unlinked.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    entries = json.loads(args.input.read_text())
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda entry: recover(entry, args.output), entries))
    (args.output / "recovered.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    summary = {"tested": len(results), "recovered": sum(r["recovered"] for r in results),
               "unresolved": sum(not r["recovered"] for r in results),
               "responsesWithTrailingNoise": sum(r.get("trailingServerNoise", False) for r in results)}
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()