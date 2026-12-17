// Global high scores for Sugar Brick Road (Cloudflare Pages Function + D1)
const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' }
});
const cleanName = n => String(n || 'Player').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 14) || 'Player';

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const limit = Math.min(50, Math.max(1, parseInt(url.searchParams.get('limit') || '10', 10) || 10));
  const { results } = await env.DB.prepare(
    'SELECT id, name, score, level, device FROM scores ORDER BY score DESC, id ASC LIMIT ?'
  ).bind(limit).all();
  return json({ scores: results });
}

export async function onRequestPost({ request, env }) {
  let b;
  try { b = await request.json(); } catch (e) { return json({ error: 'bad json' }, 400); }

  // rename an entry you just posted
  if (b.id && b.token) {
    const r = await env.DB.prepare('UPDATE scores SET name = ? WHERE id = ? AND token = ?')
      .bind(cleanName(b.name), b.id | 0, String(b.token)).run();
    return json({ ok: r.meta.changes > 0 });
  }

  const score = b.score | 0, level = b.level | 0, eaten = b.eaten | 0;
  // sanity limits: a brick is worth at most 55 points at x5
  if (score <= 0 || score > 10000000 || level < 1 || level > 999 || eaten < 0 || score > (eaten + 40) * 600 + 500) {
    return json({ error: 'invalid score' }, 400);
  }
  const device = b.device === 'mobile' ? 'mobile' : 'desktop';
  const token = crypto.randomUUID();
  const r = await env.DB.prepare(
    'INSERT INTO scores (name, score, level, eaten, device, token) VALUES (?, ?, ?, ?, ?, ?)'
  ).bind(cleanName(b.name), score, level, eaten, device, token).run();
  const id = r.meta.last_row_id;
  const rank = await env.DB.prepare('SELECT COUNT(*) AS n FROM scores WHERE score > ?').bind(score).first();
  return json({ id, token, rank: (rank ? rank.n : 0) + 1 });
}
