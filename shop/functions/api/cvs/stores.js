// Cloudflare Pages Function：GET /shop/api/cvs/stores?brand=7-ELEVEN&q=台中&limit=50
// 讀同目錄的 stores.json（/shop/stores.json）做門市查詢；不寫入任何資料。
// 目的：超商取貨不再只能手填門市代號，可由官方門市檔匯入後自動下拉。
const BRANDS = ['7-ELEVEN', '全家', '萊爾富', 'OK mart', 'OKmart'];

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
    return json({ ok: false, error: '門市清單尚未匯入（缺 /shop/stores.json）' }, 404);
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
