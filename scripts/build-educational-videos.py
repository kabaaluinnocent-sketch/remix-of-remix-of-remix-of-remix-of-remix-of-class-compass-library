"""Merge Beta lessons with the validated Glorious snapshot (676fc5ac).

Glorious source: youtube.html at commit 676fc5ac330688647b937ba44eb25281dae2c8c7.
The frozen source excludes four malformed YouTube IDs; no legacy code is executed.
"""
import glob
import json
import re
from pathlib import Path
from urllib.parse import urlparse, parse_qs

root = Path(__file__).resolve().parent.parent
excluded_ids = set(json.loads((root / 'src/data/freshflix/youtube-exclusions.json').read_text()))
videos = {}
for filename in sorted(glob.glob(str(root / 'src/data/new-documents/*.json'))):
    if filename.endswith('/index.json'):
        continue
    category = Path(filename).stem
    for item in json.loads(Path(filename).read_text()):
        url = urlparse(item.get('pdfUrl', ''))
        if url.scheme != 'https' or url.username or url.password or url.port:
            continue
        host = url.hostname
        key = url.path[1:] if host == 'youtu.be' else (parse_qs(url.query).get('v', [''])[0] if url.path == '/watch' else '') if host in ['youtube.com', 'www.youtube.com', 'm.youtube.com'] else ''
        if not re.fullmatch(r'[\w-]{11}', key) or key in excluded_ids:
            continue
        title = re.sub(r'^\s*(?:\[VIDEO\]|VIDEO:)\s*', '', item.get('title', ''), flags=re.I).strip()
        video = videos.setdefault(key, {'id': key, 'title': '', 'categories': [], 'description': item.get('description', '')})
        if title and not video['title']:
            video['title'] = title
        if category not in video['categories']:
            video['categories'].append(category)
for index, video in enumerate(videos.values(), 1):
    if not video['title']:
        video['title'] = f"{video['description'] or 'Educational video'} — Lesson {index}"
out = root / 'src/data/freshflix/educational-videos.json'
subjects = [
    ('Biology', r'\bbiology\b'), ('Science', r'\bscience\b'),
    ('Mathematics', r'\b(mathematics|maths?|numeracy)\b'), ('English', r'\b(english|literacy)\b'),
    ('Social Studies', r'\b(social studies|sst)\b'), ('Physics', r'\bphysics\b'),
    ('Chemistry', r'\bchemistry\b'), ('Geography', r'\bgeography\b'), ('History', r'\bhistory\b'),
    ('Economics', r'\beconomics\b'), ('Computer Studies', r'\b(computer|ict)\b'),
    ('Religious Education', r'\b(cre|ire|religious)\b'),
]
def assignment(category, subject='', topic=''):
    key = category.split('-')[0]
    level = 'nursery' if key in ['baby', 'middle', 'top', 'nursery'] else 'primary' if re.fullmatch(r'p[1-7]', key) or key == 'primary' else 'secondary'
    class_key = key if key in ['baby', 'middle', 'top'] or re.fullmatch(r'[ps][1-7]', key) else ''
    return {'level': level, 'classKey': class_key, 'subject': subject, 'topic': topic}
for video in videos.values():
    inferred = [name for name, pattern in subjects if re.search(pattern, video['title'], re.I)] or ['']
    video['curriculum'] = []
    for category in video['categories']:
        for subject in inferred:
            tag = assignment(category, subject)
            if tag not in video['curriculum']:
                video['curriculum'].append(tag)
class_keys = {'Primary ' + word: f'p{i}' for i, word in enumerate(['One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven'], 1)}
for item in json.loads((root / 'src/data/freshflix/glorious-videos.json').read_text()):
    key = item['src']
    if key in excluded_ids:
        continue
    category = class_keys.get(item['class'], 'primary-general')
    subject = {'Maths': 'Mathematics', 'ICT': 'Computer Studies'}.get(item['category'], item['category'])
    tag = assignment(category, subject, item['topic'].strip())
    video = videos.setdefault(key, {'id': key, 'title': item['title'], 'categories': [], 'description': ' · '.join(filter(None, [item['class'], subject, item['topic']])), 'curriculum': []})
    if category not in video['categories']:
        video['categories'].append(category)
    if tag not in video['curriculum']:
        video['curriculum'].append(tag)
out.write_text(json.dumps(list(videos.values()), ensure_ascii=False, indent=2) + '\n')
print(f'Merged {len(videos)} unique lessons')
