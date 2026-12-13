import { describe, expect, it, vi } from 'vitest';
import menu from '@/data/navigation/menu.json';
import { BETA_SITES, OTHER_BETA_SITE, betaSiteOf } from '@/lib/beta-sites';
import { findNewDocumentsCategory, loadNewDocuments } from '@/lib/new-documents';
import { mockBetaCatalogFetch } from './beta-catalog-fetch';

vi.mock('@tanstack/react-start/server', () => ({ getRequest: () => new Request('http://localhost:8080/doc/test') }));

mockBetaCatalogFetch();

type Node = { label: string; href: string; children?: Node[] };

describe('Beta documents grouped by source site', () => {
  it('fetches catalog data from a static JSON asset instead of a bundled module', async () => {
    await loadNewDocuments('teacher-ac--top');
    const request = vi.mocked(fetch).mock.calls.find(([url]) => String(url).includes('/top.json'));
    expect(String(request?.[0])).toMatch(/\/top\.json(?:\?.*)?$/);
  });
  it('reports a failed catalog asset request rather than silently showing an empty collection', async () => {
    vi.mocked(fetch).mockResolvedValueOnce(new Response('Unavailable', { status: 503 }));
    await expect(loadNewDocuments('teacher-ac--top')).rejects.toThrow('Document catalog unavailable');
  });
  it.each([['ExoticNotes', 5583], ['TutorView', 11618], ['Teacher.ac', 3748]] as const)('includes every %s file exactly once in its site menu pages', async (label, expected) => {
    const beta = (menu as Node[]).find(node => node.label === 'New Documents (Beta)');
      const site = beta?.children?.find(node => node.label === label);
      const leaves = site?.children?.flatMap(section => section.children ?? []) ?? [];
      expect(leaves.length).toBeGreaterThan(0);
      const urls: string[] = [];
      const pages = await Promise.all(leaves.map(leaf => loadNewDocuments(leaf.href.replace('/new-documents/', ''))));
      for (const rows of pages) {
        expect(rows?.length).toBeGreaterThan(0);
        urls.push(...(rows ?? []).map(row => row.pdfUrl));
      }
      expect(urls).toHaveLength(expected);
      expect(new Set(urls).size).toBe(expected);
  }, 20000);
  it('assigns each link to its own site', () => {
    expect(betaSiteOf('https://www.mukalele.net/wp-content/a.pdf').label).toBe('Mukalele');
    expect(betaSiteOf('https://sharebility.b-cdn.net/a.pdf').label).toBe('Sharebility');
    expect(betaSiteOf('https://sharebility.net/download/a/?wpdmdl=1').label).toBe('Sharebility');
    expect(betaSiteOf('https://www.asbatdigitallibrary.org/api/cloudflare/view?key=a.pdf').label).toBe('Asbat');
    expect(betaSiteOf('https://mukalele.net.evil.example/a.pdf').label).toBe('Other Sites');
    expect(betaSiteOf('https://exoticnotes.com/notes/primary/download/file/a.pdf').label).toBe('ExoticNotes');
    expect(betaSiteOf('https://api.tutorview.net/api/v1/main/r2_file?file=a.pdf').label).toBe('TutorView');
    expect(betaSiteOf('https://teacher.ac/wp-content/uploads/a.pdf').label).toBe('Teacher.ac');
    expect(betaSiteOf('https://teacher.ac.evil.example/wp-content/uploads/a.pdf').label).toBe('Other Sites');
  });

  it('lists only one site per site page, and together they cover the whole category', async () => {
    const all = await loadNewDocuments('p1');
    let total = 0;
    for (const { id: site } of [...BETA_SITES, OTHER_BETA_SITE]) {
      const items = await loadNewDocuments(`${site}--p1`);
      expect(items?.every(item => betaSiteOf(item.pdfUrl).id === site)).toBe(true);
      total += items?.length ?? 0;
    }
    expect(total).toBe(all?.length);
    expect(findNewDocumentsCategory('mukalele--p1')?.label).toBe('P1 — Mukalele');
    expect(findNewDocumentsCategory('unknown--p1')).toBeUndefined();
  });

  it('shows the sites as separate menu groups whose pages all have documents', async () => {
    const beta = (menu as Node[]).find(node => node.label === 'New Documents (Beta)');
    expect(beta?.children?.map(node => node.label)).toEqual(expect.arrayContaining(['Asbat', 'Sharebility', 'Mukalele', 'ExoticNotes', 'TutorView', 'Teacher.ac']));
    const leaves = beta?.children?.flatMap(site => site.children ?? []).flatMap(section => section.children ?? []) ?? [];
    const sample = leaves.filter((_, index) => index % 25 === 0);
    for (const leaf of sample) expect((await loadNewDocuments(leaf.href.replace('/new-documents/', '')))?.length).toBeGreaterThan(0);
  });
});
