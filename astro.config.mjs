import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';

// GitHub Pages project site: https://psadi.github.io/pqc-research/
export default defineConfig({
  site: 'https://psadi.github.io',
  base: '/pqc-research',
  integrations: [mdx(), sitemap()],
});
