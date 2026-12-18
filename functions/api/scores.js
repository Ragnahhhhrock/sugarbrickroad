// Global high scores for Sugar Brick Road (Cloudflare Pages Function + D1)
const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' }
});
// daily challenge days look like 2026-12-17 and must be within a day of today (time zones)
const okDay = d => {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(String(d || ''))) return null;
  const t = Date.parse(d + 'T00:00:00Z'), now = Date.now();
  return Math.abs(t - now) < 2.2 * 864e5 ? d : null;
};
const cleanName = n => String(n || 'Player').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 14) || 'Player';

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const limit = Math.min(50, Math.max(1, parseInt(url.searchParams.get('limit') || '10', 10) || 10));
  const day = okDay(url.searchParams.get('day'));
  if (url.searchParams.get('total')) {
    // running total kept in the stats table (persists for every game, practice included)
    const t = await env.DB.prepare("SELECT v FROM stats WHERE k = 'bricks'").first();
    return json({ bricks: t ? t.v : 0 });
  }
  if (url.searchParams.get('day') && !day) return json({ scores: [] });
  const { results } = day
    ? await env.DB.prepare('SELECT id, name, score, level, device FROM scores WHERE day = ? ORDER BY score DESC, id ASC LIMIT ?').bind(day, limit).all()
    : await env.DB.prepare('SELECT id, name, score, level, device FROM scores ORDER BY score DESC, id ASC LIMIT ?').bind(limit).all();
  return json({ scores: results, day: day || undefined });
}

export async function onRequestPost({ request, env }) {
  let b;
  try { b = await request.json(); } catch (e) { return json({ error: 'bad json' }, 400); }

  // games that post no score (practice) still add their bricks to the worldwide counter
  if (b.bricks != null && b.score == null) {
    const n = b.bricks | 0;
    if (n < 1 || n > 3000) return json({ error: 'bad bricks' }, 400);
    await addBricks(env, n);
    return json({ ok: true });
  }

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
  const token = crypto.randomUUID(), day = b.day ? okDay(b.day) : null;
  if (b.day && !day) return json({ error: 'bad day' }, 400);
  const r = await env.DB.prepare(
    'INSERT INTO scores (name, score, level, eaten, device, token, day) VALUES (?, ?, ?, ?, ?, ?, ?)'
  ).bind(cleanName(b.name), score, level, eaten, device, token, day).run();
  const id = r.meta.last_row_id;
  if (eaten > 0) await addBricks(env, Math.min(eaten, 3000));
  const rank = await env.DB.prepare('SELECT COUNT(*) AS n FROM scores WHERE score > ?').bind(score).first();
  const out = { id, token, rank: (rank ? rank.n : 0) + 1 };
  if (day) {
    const dr = await env.DB.prepare('SELECT COUNT(*) AS n FROM scores WHERE day = ? AND score > ?').bind(day, score).first();
    out.dayRank = (dr ? dr.n : 0) + 1;
  }
  return json(out);
}

async function addBricks(env, n) {
  await env.DB.prepare("INSERT INTO stats (k, v) VALUES ('bricks', ?) ON CONFLICT(k) DO UPDATE SET v = v + excluded.v").bind(n).run();
}
