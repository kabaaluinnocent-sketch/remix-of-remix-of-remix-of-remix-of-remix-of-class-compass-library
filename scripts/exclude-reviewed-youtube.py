"""Explicit, archived YouTube review exclusions; never automatic missing-file pruning."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

HOSTS = {'youtube.com', 'www.youtube.com', 'm.youtube.com', 'youtu.be'}

def video_id(url):
    parsed = urlsplit(url)
    if parsed.hostname not in HOSTS:
        raise ValueError('Exclusion is not a YouTube URL')
    return parsed.path[1:] if parsed.hostname == 'youtu.be' else parse_qs(parsed.query).get('v', [''])[0]

def exclude(catalog, snapshot, results, archive, expected, apply=False):
    if expected is None:
        raise ValueError('Explicit expected count required')
    key = lambda row: (row['category'], row['title'], row['url'])
    categories = json.loads((catalog / 'index.json').read_text())
    documents = {c['key']: json.loads((catalog / (c['key'] + '.json')).read_text()) for c in categories}
    current = Counter((c, i['title'], i['pdfUrl']) for c, items in documents.items() for i in items)
    if current != Counter(key(r) for r in snapshot):
        raise ValueError('Catalog differs from full audited snapshot')
    youtube = Counter(k for k, count in current.items() for _ in range(count) if urlsplit(k[2]).hostname in HOSTS)
    if youtube != Counter(key(r) for r in results):
        raise ValueError('YouTube report does not match the complete current YouTube catalog')
    removals = [r for r in results if r['status'] == 'review']
    if len(removals) != expected:
        raise ValueError(f'Expected {expected} approved exclusions, found {len(removals)}')
    if any(current[key(r)] != 1 for r in removals):
        raise ValueError('Ambiguous duplicate removal')
    # Malformed URLs are excluded as exact records, not guessed valid IDs.
    ids = sorted({video_id(r['url']) for r in removals if len(video_id(r['url'])) == 11})
    selected = {key(r): r for r in removals}
    archived = []
    for category, items in documents.items():
        for position, item in enumerate(items):
            record = selected.get((category, item['title'], item['pdfUrl']))
            if record:
                archived.append({'category': category, 'position': position, 'item': item, 'audit': record})
    summary = {'dryRun': not apply, 'excludedYouTubeRecords': len(archived), 'excludedVideoIds': ids,
               'remainingCatalogRecords': sum(current.values()) - len(archived),
               'remainingYouTubeRecords': sum(youtube.values()) - len(archived), 'confirmedMissingRemoved': 0}
    if apply:
        if archive.exists():
            raise ValueError('Archive already exists; refusing to overwrite restoration evidence')
        archive.mkdir(parents=True)
        (archive / 'removed-records.json').write_text(json.dumps(archived, indent=2) + '\n')
        with gzip.open(archive / 'catalog-snapshot.json.gz', 'wt') as output:
            json.dump(snapshot, output)
        (archive / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
        for c in categories:
            category = c['key']
            kept = [i for i in documents[category] if (category, i['title'], i['pdfUrl']) not in selected]
            if len(kept) != len(documents[category]):
                (catalog / (category + '.json')).write_text(json.dumps(kept, separators=(',', ':')) + '\n')
            c['count'] = len(kept)
        (catalog / 'index.json').write_text(json.dumps(categories, indent=1) + '\n')
    return summary

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--results', type=Path, required=True)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--expected', type=int, required=True)
    parser.add_argument('--catalog', type=Path, default=Path('src/data/new-documents'))
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    print(json.dumps(exclude(args.catalog, json.loads(args.snapshot.read_text()), json.loads(args.results.read_text()), args.archive, args.expected, args.apply), indent=2))
