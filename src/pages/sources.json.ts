import feedsData from '../data/source-feeds.json';

export const prerender = true;

interface Feed {
  id: string;
  name: string;
  type: string;
  url: string;
  category: string;
  authorityTier: number;
  enabled: boolean;
  addedBy?: string;
  addedDate?: string;
  notes?: string;
}

interface Registry {
  version: number;
  updated: string;
  description: string;
  limits?: Record<string, number>;
  discovery_queries?: Array<{ id: string; query: string; tbs?: string; limit?: number; enabled?: boolean }>;
  feeds: Feed[];
}

const registry = feedsData as Registry;

export function GET() {
  const active = registry.feeds.filter((feed) => feed.enabled);
  const categories: Record<string, number> = {};
  for (const feed of active) {
    categories[feed.category] = (categories[feed.category] ?? 0) + 1;
  }
  return new Response(
    JSON.stringify(
      {
        generated: new Date().toISOString(),
        description: registry.description,
        registry_version: registry.version,
        registry_updated: registry.updated,
        authority_tiers: {
          '1': 'standards plus government',
          '2': 'company primary statements plus vendor engineering blogs',
          '3': 'peer-reviewed or preprint research',
          '4': 'reputable reporting (attributed, never upgraded to verified)',
          '5': 'videos plus social posts (discovery aids only)',
        },
        limits: registry.limits ?? {},
        counts: { feeds: registry.feeds.length, enabled: active.length, categories },
        feeds: active.map((feed) => ({
          id: feed.id,
          name: feed.name,
          type: feed.type,
          url: feed.url,
          category: feed.category,
          authority_tier: feed.authorityTier,
          added_by: feed.addedBy,
          added_date: feed.addedDate,
          notes: feed.notes,
        })),
        discovery_queries: (registry.discovery_queries ?? []).filter((query) => query.enabled !== false),
        citations: '/pqc-research/references/',
        ecosystem_page: '/pqc-research/ecosystem/',
      },
      null,
      2,
    ) + '\n',
    { headers: { 'content-type': 'application/json' } },
  );
}
