// CPU 同士の自動対戦でルールの整合を検証する:  npm test [局数]
import fs from 'node:fs'; import { createGame, apply, current, cardField, cardStage, completes, cityStats, levelCosts } from '../src/engine.js'; import { think } from '../src/ai.js'; import { rng } from '../src/engine.js';
const J = f => JSON.parse(fs.readFileSync(new URL('../data/' + f, import.meta.url))), rules = J('rules.json'), ev = J('events.json').cards, town = J('town.json');
const N = +process.argv[2] || 1000, assert = (c, m) => { if (!c) throw Error('NG: ' + m); }, seen = {}, skillSeen = {};
for (const skills of [false, true]) for (const n of [2, 3, 4]) {
  let turns = 0, rounds = 0, sum = 0, saves = 0, hits = 0, ranks = [0, 0, 0, 0, 0], first = 0, wishes = 0, lv = 0, maxHand = 0, cards = 0;
  for (let g = 0; g < N; g++) {
    const R = rng(g * 7 + n), s = createGame(rules, ev, town, { seed: g * 31 + n, skills, players: [...Array(n)].map((_, i) => ({ name: 'P' + i, ai: 2 - (g + i) % 2, field: Math.floor(R() * 4) })) });
    let guard = 0;
    while (s.phase !== 'over') {
      assert(guard++ < 4000, '終わらない'); const before = s.players.map(p => p.lanes.map((l, i) => p.done[i] ? l.length : -1));
      for (const o of apply(s, think(s, R))) { if (o.t === 'event') seen[ev[o.id].id] = (seen[ev[o.id].id] || 0) + 1; if (o.t === 'skill') skillSeen[o.id] = (skillSeen[o.id] || 0) + 1; if (o.t === 'play') { turns++; } }
      // 不変条件：カード総数 96、完了レーンは保護、手番開始時の手札は5枚以上
      const total = s.deck.length + s.discard.length + (s.pending?.t === 'keep' ? s.pending.cards.length : 0) + s.players.reduce((a, p) => a + p.hand.length + p.lanes.reduce((b, l) => b + l.length, 0), 0); assert(total === 96, 'カード枚数 ' + total);
      s.players.forEach((p, i) => { p.lanes.forEach((l, k) => { if (before[i][k] >= 0) assert(l.length === before[i][k], '完了レーンが変化'); assert(p.done[k] === completes(s, p, l) , '完了判定'); assert(l.every(c => cardStage(c) === k), 'レーン違い'); }); maxHand = Math.max(maxHand, p.hand.length); if (s.phase === 'draw' && !s.pending && !p.skillUsed) assert(p.hand.length >= 5, '手札不足 ' + p.hand.length); });
    }
    const w = s.players[s.winner]; assert(w.done.every(Boolean), '勝者が未完了'); assert(s.players.filter(p => p.done.every(Boolean)).length === 1, '勝者が複数'); if (s.order[0] === s.winner) first++;
    const c = cityStats(s); ranks[c.rank]++; sum += c.pop; lv += c.sum; rounds += s.round; saves += s.city.saves; hits += s.city.hits; wishes += s.city.wishesDone;
  }
  console.log(`${skills ? 'スキルあり' : 'スキルなし'} ${n}人 ${N}局 OK  平均${(rounds / N).toFixed(1)}巡 出札${(turns / N).toFixed(1)}枚 施設${(lv / N).toFixed(1)}/16 人口${Math.round(sum / N)} 防災${(saves / N).toFixed(1)}勝${(hits / N).toFixed(1)}敗 声${(wishes / N).toFixed(1)} 先手勝率${(first / N * 100).toFixed(0)}% 手札最大${maxHand} まち[${ranks}]`);
}
assert(ev.filter(e => e.copies).every(e => seen[e.id]), '未登場のイベント'); console.log('イベント', Object.keys(seen).length, '種 / スキル', JSON.stringify(skillSeen));
