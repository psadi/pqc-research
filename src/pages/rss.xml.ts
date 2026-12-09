import changelog from '../data/changelog.json';
import { createSlugifier } from '../lib/headings';

export const prerender = true;

const SITE = 'https://psadi.github.io/pqc-research';
const CHANGELOG_URL = `${SITE}/changelog/`;

interface ChangelogEntry {
  date: string;
  title: string;
  summary: string;
  href?: string;
}

function esc(text: string): string {
  return text
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&apos;');
}

function pubDate(date: string): string {
  return new Date(`${date}T00:00:00Z`).toUTCString();
}

// RSS 2.0 feed built from src/data/changelog.json - edit there, not here.
// Item links use a date-based fragment matching the ids on /changelog/.
export async function GET() {
  const slugify = createSlugifier();
  const entries = changelog as ChangelogEntry[];

  const items = entries
    .map((entry) => {
      const slug = `${entry.date}-${slugify(entry.title)}`;
      const link = `${CHANGELOG_URL}#${slug}`;
      return [
        '    <item>',
        `      <title>${esc(entry.title)}</title>`,
        `      <link>${esc(link)}</link>`,
        `      <pubDate>${esc(pubDate(entry.date))}</pubDate>`,
        `      <guid isPermaLink="false">${esc(link)}</guid>`,
        `      <description>${esc(entry.summary)}</description>`,
        '    </item>',
      ].join('\n');
    })
    .join('\n');

  const lastBuildDate = entries.length > 0 ? pubDate(entries[0].date) : new Date(0).toUTCString();

  const xml = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<rss version="2.0">',
    '  <channel>',
    '    <title>PQC - Readiness, Where We Are</title>',
    `    <link>${esc(`${SITE}/`)}</link>`,
    '    <description>Vendor-neutral, fully referenced research on post-quantum cryptography (PQC): standards, deadlines, deployment guidance plus evidence with primary-source links. This feed carries dated site changes from the changelog.</description>',
    `    <lastBuildDate>${esc(lastBuildDate)}</lastBuildDate>`,
    items,
    '  </channel>',
    '</rss>',
    '',
  ].join('\n');

  return new Response(xml, {
    headers: { 'content-type': 'application/rss+xml; charset=utf-8' },
  });
}
