import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createSlugifier } from '../lib/headings';
import pagesData from '../data/pages.json';

export const prerender = true;

interface Item {
  page: string;
  title: string;
  url: string;
  excerpt: string;
}

const BASE = (import.meta.env.BASE_URL ?? '').replace(/\/$/, '');

function stripMarkdown(text: string): string {
  return text
    .replace(/!\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/<[^>]+>/g, ' ')
    .replace(/[*_`~#>]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

function indexFile(page: string, route: string, relPath: string, fallbackTitle: string): Item[] {
  let raw = '';
  // The bundled endpoint's import.meta.url does not point at src/pages, so
  // resolve candidate paths from the project root (cwd during build). Pick
  // the first candidate that exists, then read it exactly once.
  const base = relPath.split('/').pop() ?? relPath;
  const strippedRel = relPath.replace(/^\.\.\/\.\.\//, '').replace(/^\.\//, '');
  const candidates = [
    fileURLToPath(new URL(relPath, import.meta.url)),
    join(process.cwd(), 'src/pages', relPath.replace(/^\.\//, '').replace(/^\.\.\/\.\.\//, '')),
    join(process.cwd(), 'src/pages', base),
    join(process.cwd(), base),
    join(process.cwd(), strippedRel),
  ];
  const found = candidates.find((c) => existsSync(c));
  if (found) {
    raw = readFileSync(found, 'utf-8');
  } else {
    console.warn(`[search-index] no source file found for ${page} (${candidates.join(', ')})`);
  }
  if (!raw) return [{ page, title: fallbackTitle, url: `${BASE}${route}`, excerpt: '' }];
  const lines = raw.split('\n');
  const slugify = createSlugifier();
  const items: Item[] = [];
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^(#{1,3})\s+(.+?)\s*$/);
    if (!m) continue;
    const depth = m[1].length;
    const title = stripMarkdown(m[2]);
    const slug = slugify(m[2]);
    if (depth === 1 && items.length > 0) continue;
    let excerpt = '';
    for (let j = i + 1; j < lines.length && j < i + 6; j++) {
      const l = lines[j].trim();
      if (!l || l.startsWith('#') || l.startsWith('---')) continue;
      excerpt = stripMarkdown(l).slice(0, 170);
      break;
    }
    items.push({ page, title, url: `${BASE}${route}#${slug}`, excerpt });
  }
  return items;
}

function videoItems(guideRaw: string): Item[] {
  const items: Item[] = [];
  const blockRe = /<VideoCard([\s\S]*?)\/>/g;
  let m: RegExpExecArray | null;
  while ((m = blockRe.exec(guideRaw)) !== null) {
    const attrs = Object.fromEntries(
      [...m[1].matchAll(/(\w+)="([^"]*)"/g)].map((a) => [a[1], a[2]]),
    );
    if (!attrs.title) continue;
    items.push({
      page: 'Watch - Videos',
      title: attrs.title,
      url: `${BASE}/guide/#watch---videos-on-the-december-2026-rsa-scare-annotated`,
      excerpt: stripMarkdown(attrs.good ?? attrs.meta ?? '').slice(0, 170),
    });
  }
  return items;
}

export function GET() {
  interface PageEntry { page?: string; route: string; searchPath?: string; fallbackTitle?: string }
  const searchable = (pagesData as PageEntry[]).filter(
    (entry): entry is PageEntry & { page: string; searchPath: string; fallbackTitle: string } =>
      Boolean(entry.page && entry.searchPath && entry.fallbackTitle),
  );
  const items: Item[] = [
    ...searchable.flatMap((entry) => indexFile(entry.page, entry.route, entry.searchPath, entry.fallbackTitle)),
    ...videoItems(readFileSync(join(process.cwd(), 'src/pages/guide.mdx'), 'utf-8')),
  ];
  return new Response(JSON.stringify(items), {
    headers: { 'content-type': 'application/json' },
  });
}
