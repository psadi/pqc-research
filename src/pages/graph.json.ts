import graph from '../data/graph.json';

export const prerender = true;

// Machine-readable knowledge graph for AI agents (see /graph/ page).
// Source of truth: src/data/graph.json - edit there, not here.
export async function GET() {
  return new Response(JSON.stringify(graph, null, 2), {
    headers: { 'content-type': 'application/json' },
  });
}
