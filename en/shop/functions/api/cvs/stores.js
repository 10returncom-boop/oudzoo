// Cloudflare Pages Function: GET /shop/api/cvs/stores?brand=7-ELEVEN&q=Taichung&limit=50
// Read stores.json (/shop/stores.json) in the same directory for store query; no data is written.
//Purpose: When picking up goods from supermarkets, you no longer have to fill in the store code manually. It can be imported from the official store and then automatically pulled down.
const BRANDS = ['7-ELEVEN', 'FamilyMart', 'Lairfu', 'OK mart', 'OKmart'];

const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=300' },
});

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const brand = url.searchParams.get('brand') || '';
  const q = (url.searchParams.get('q') || '').trim();
  const limit = Math.min(200, Math.max(1, Number(url.searchParams.get('limit') || 50)));

  const assetUrl = new URL('/shop/stores.json', url.origin);
  let data = null;
  try {
    const res = env.ASSETS ? await env.ASSETS.fetch(assetUrl) : await fetch(assetUrl);
    if (res.ok) data = await res.json();
  } catch { data = null; }

  if (!data || !Array.isArray(data.items)) {
    return json({ ok: false, error: 'The store list has not been imported yet (missing /shop/stores.json)' }, 404);
  }

  const all = data.items;
  const brands = [...new Set(all.map((it) => it.brand))];
  let rows = all;
  if (brand) rows = rows.filter((it) => it.brand === brand);
  if (q) {
    const k = q.toLowerCase();
    rows = rows.filter((it) => (
      String(it.name || '').toLowerCase().includes(k) ||
      String(it.address || '').toLowerCase().includes(k) ||
      String(it.id || '').includes(k) ||
      String(it.district || '').includes(q) ||
      String(it.county || '').includes(q)
    ));
  }

  return json({
    ok: true,
    updated: data.updated || '',
    brands,
    total: rows.length,
    items: rows.slice(0, limit).map((it) => ({
      brand: it.brand, id: String(it.id), name: it.name,
      county: it.county || '', district: it.district || '', address: it.address || '',
    })),
    missingBrands: BRANDS.filter((b) => !brands.some((x) => x.toLowerCase() === b.toLowerCase())),
  });
}
