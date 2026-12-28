// CPU の思考。エンジンの合法手だけを使う（requirements §10）
import { cardField, cardStage, playable, remaining, current, completes, skillReady, wishMatch } from './engine.js';
/** カード c を場に出す価値 */
function value(s, p, c) {
  const st = cardStage(c), f = cardField(c); if (p.done[st]) return -9;
  const l = p.lanes[st], after = [...l, c]; if (completes(s, p, after)) return 100 + (p.done.filter(Boolean).length === 3 ? 900 : 0);
  const pure = l.every(x => cardField(x) === p.field), sp = f === p.field, same = p.hand.filter(x => cardStage(x) === st).length;
  let v = 10 + l.length * 14 + same * 4;
  if (pure && sp) v += 16 + p.hand.filter(x => x === c).length * 6; else if (pure && l.length && !sp) v -= 10;   // 得意2枚の芽をつぶさない
  if (s.wishes.some(w => wishMatch(s, w, c))) v += 5;
  return v;
}
/** 手札に残す価値 */
function keep(s, p, c, i) { const st = cardStage(c); if (p.done[st]) return -5; const n = p.hand.filter(x => cardStage(x) === st).length; return remaining(s, p, st) <= 1 ? 50 : p.lanes[st].length * 10 + n * 5 + (cardField(c) === p.field ? 9 : 0); }
export function think(s, rnd = Math.random) {
  const q = s.pending, me = s.players[q ? q.p : current(s)], easy = me.ai === 1, best = (a, f) => a.reduce((b, x) => { const v = f(x) + (easy ? rnd() * 40 : rnd()); return v > b[1] ? [x, v] : b; }, [a[0], -1e9])[0];
  if (q) {
    if (q.t === 'evplay') { const i = best(q.is, i => value(s, me, me.hand[i])); return easy && rnd() < .25 ? { i: null } : { i }; }
    if (q.t === 'evdiscard') return { k: best(q.cs.map((_, k) => k), k => { const [st, i] = q.cs[k], c = me.lanes[st][i]; return -me.lanes[st].length * 10 - (cardField(c) === me.field ? 8 : 0); }) };
    if (q.t === 'evsteal') { const o = s.players[q.from]; return { k: best(q.cs.map((_, k) => k), k => { const [st, i] = q.cs[k], c = o.lanes[st][i]; return o.lanes[st].length * 14 + (me.done[st] ? 0 : 12 + (cardField(c) === me.field ? 10 : 0)); }) }; }
    if (q.t === 'keep') return { k: best(q.cards.map((_, k) => k), k => value(s, me, q.cards[k])) };
  }
  if (s.phase === 'draw') {
    if (skillReady(s, me)) {
      const id = s.town.skills[me.field].id, good = me.hand.filter(c => !me.done[cardStage(c)]).length;
      if (id === 'bypass' ? good >= 2 : id === 'cycle' ? good <= 2 : true) if (!easy || rnd() < .5) return { t: 'skill' };
    }
    const top = s.discard[s.discard.length - 1]; const want = top != null && (value(s, me, top) >= 100 || (!easy && value(s, me, top) > 34));
    const live = me.hand.filter(c => !me.done[cardStage(c)]).length, bestV = Math.max(-9, ...me.hand.map(c => value(s, me, c)));
    const B = !want && (live <= 1 || (live <= 2 && bestV < 100 && !easy && me.done.filter(Boolean).length >= 1) || (easy && rnd() < .08));
    return { t: 'draw', from: want ? 'discard' : 'deck', mode: B ? 'B' : 'A' };
  }
  if (s.phase === 'play') return { t: 'play', i: best(playable(me), i => value(s, me, me.hand[i])) };
  if (s.phase === 'reorganize') {
    const top = Math.max(-9, ...playable(me).map(i => value(s, me, me.hand[i]))); if (top >= 100) return { t: 'toA' };
    const is = me.hand.map((c, i) => [i, keep(s, me, c, i) + (easy ? rnd() * 12 : 0)]).sort((a, b) => a[1] - b[1]); const n = Math.max(2, is.filter(x => x[1] < 9).length);
    return { t: 'discard', is: is.slice(0, Math.min(n, me.hand.length)).map(x => x[0]) };
  }
}
