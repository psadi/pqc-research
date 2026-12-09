/**
 * Shared heading helpers for build-time pages.
 *
 * One implementation of heading-text cleaning plus GitHub-style slug
 * generation with per-document dedup counters. Each caller creates its
 * own factory instance per document so duplicate-heading suffixes
 * (-1, -2, ...) stay scoped to that document, matching the ids the
 * Markdown pipeline renders for the same headings.
 */

/** Strip Markdown/HTML decoration from raw heading text, return plain text. */
export function cleanHeadingText(text: string): string {
  return text
    .replace(/!\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/<[^>]+>/g, ' ')
    .replace(/[*_`~#>]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

/**
 * Create a slugifier for one document. The returned function maps heading
 * text to a GitHub-style slug and appends -1, -2, ... for repeats within
 * the same document.
 */
export function createSlugifier(): (text: string) => string {
  const seen = new Map<string, number>();
  return (text: string) => {
    const base = cleanHeadingText(text)
      .toLowerCase()
      .replace(/[^\w\s-]/g, '')
      .replace(/\s+/g, '-');
    const n = seen.get(base) ?? 0;
    seen.set(base, n + 1);
    return n === 0 ? base : `${base}-${n}`;
  };
}
