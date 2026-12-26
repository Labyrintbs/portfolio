import type { APIRoute } from 'astro';
import { loadCatalog } from '../lib/content';

const SITE = 'https://hongmingfang.fr';

export const GET: APIRoute = () => {
  const catalog = loadCatalog();
  const staticPaths = ['/', '/updates/', '/privacy/'];
  const projectPaths = catalog.projects.map((p) => `/projects/${p.slug}/`);
  const allEnPaths = [...staticPaths, ...projectPaths];

  const urls = allEnPaths.flatMap((enPath) => {
    const frPath = enPath === '/' ? '/fr/' : `/fr${enPath}`;
    const enUrl = `${SITE}${enPath}`;
    const frUrl = `${SITE}${frPath}`;
    const alternates = [
      `    <xhtml:link rel="alternate" hreflang="en" href="${enUrl}" />`,
      `    <xhtml:link rel="alternate" hreflang="fr" href="${frUrl}" />`,
      `    <xhtml:link rel="alternate" hreflang="x-default" href="${enUrl}" />`,
    ].join('\n');

    return [
      `  <url>\n    <loc>${enUrl}</loc>\n${alternates}\n  </url>`,
      `  <url>\n    <loc>${frUrl}</loc>\n${alternates}\n  </url>`,
    ];
  });

  const xml = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ...urls,
    '</urlset>',
    '',
  ].join('\n');

  return new Response(xml, {
    headers: { 'Content-Type': 'application/xml; charset=utf-8' },
  });
};
