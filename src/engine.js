// 目指せ！建コンマスター！２ ルールエンジン（純粋ロジック・描画なし）
// 根拠: data/rules.json の decisions R-1〜R-7、data/events.json の effectTypes。
// apply(state, action) が state を進め、起きたことを「出来事」の配列で返す。画面・CPU・テストが同じ関数を使う。
export const FIELDS = ['road', 'river', 'port', 'water'], STAGES = ['survey', 'plan', 'design', 'maintenance'];
export const cardField = c => c >> 2, cardStage = c => c & 3;          // カード = 分野*4 + 段階

export function rng(seed) { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const shuffle = (a, r) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

export function createGame(rules, eventCards, town, opt) {
  const T = rules.tuning, r = rng(opt.seed ?? Math.random() * 2 ** 32), n = opt.players.length;
  const deck = []; for (let c = 0; c < 16; c++) for (let k = 0; k < T.copiesPerCombination; k++) deck.push(c);
  shuffle(deck, r);
  const events = []; eventCards.forEach((e, i) => { const k = opt.eventWeights?.[e.id] ?? e.copies; for (let j = 0; j < k; j++) events.push(i); });
  shuffle(events, r);
  const order = shuffle([...Array(n).keys()], r);                      // R-7 手番順はランダム
  const s = {
    T, r, ev: eventCards, town, n, round: 1, phase: 'draw', turn: 0, order, winner: -1, extra: 0,
    deck, discard: [], events, eventDiscard: [], queue: [], pending: null,
    players: opt.players.map((p, i) => ({ id: i, name: p.name, ai: p.ai || 0, field: p.field, hand: [], lanes: [[], [], [], []], done: [false, false, false, false], played: [0, 0, 0, 0], contrib: 0, skill: 0, skillUsed: 0, shield: false, wishes: 0, discarded: 0 })),
    skills: opt.skills !== false,
    // まち（全員で1つ）。levels=分野ごとに完成した施設数、work=工事の進み
    city: { work: [0, 0, 0, 0], levels: [0, 0, 0, 0], points: 0, built: [], hits: 0, saves: 0, wishesDone: 0, history: [] },
    wishes: [], wishDeck: shuffle([...town.wishes.keys()], r)
  };
  for (const i of order) for (let k = 0; k < T.startingHandSize; k++) s.players[i].hand.push(s.deck.pop());
  for (let i = 0; i < 3; i++) drawWish(s);
  return s;
}
export const current = s => s.order[s.turn];
// R-1: 全て得意分野なら2枚、混在なら3枚
export function completes(s, p, lane) { const sp = lane.length && lane.every(c => cardField(c) === p.field); return lane.length >= (sp ? s.T.stageComplete_specialty : s.T.stageComplete_default); }
export const remaining = (s, p, st) => { if (p.done[st]) return 0; const l = p.lanes[st]; const pure = l.every(c => cardField(c) === p.field); return Math.min(pure ? s.T.stageComplete_specialty - l.length : 9, s.T.stageComplete_default - l.length); };
export const playable = p => p.hand.map((c, i) => i).filter(i => !p.done[cardStage(p.hand[i])]);
const right = (s, i, d = 1) => { const k = s.order.indexOf(i); return s.order[(k + d + s.n) % s.n]; };   // 右隣 = 手番順で次の人

function drawCard(s, out) {
  if (!s.deck.length) { if (!s.discard.length) return null; const top = s.discard; s.deck = shuffle(top, s.r); s.discard = []; out?.push({ t: 'reshuffle' }); }
  return s.deck.pop();
}
function drawWish(s) { if (!s.wishDeck.length) return; s.wishes.push({ id: s.wishDeck.pop(), left: null, from: s.round }); }
export const wishMatch = (s, w, c) => { const q = s.town.wishes[w.id]; return q.field === FIELDS[cardField(c)] && (!q.stage || q.stage === STAGES[cardStage(c)]); };
export const levelCosts = s => s.town.costs[s.n];

/** カードが場に出たときの共通処理：完了判定 → 市民の声 → まちの成長 → 勝利判定 */
function placeCard(s, p, card, out, via) {
  const st = cardStage(card), f = cardField(card); p.lanes[st].push(card); p.played[f]++;
  out.push({ t: 'play', p: p.id, card, via });
  growTown(s, p, f, st, out);
  // 市民の声：条件に合うカードを出すと応えられる
  const k = s.wishes.findIndex(w => wishMatch(s, w, card));
  if (k >= 0) {
    const w = s.wishes.splice(k, 1)[0]; p.wishes++; s.city.wishesDone++; addPoints(s, p, s.town.points.wish, out); charge(s, p, 1, out);
    out.push({ t: 'wish', p: p.id, id: w.id, pts: s.town.points.wish }); drawWish(s);
  }
  if (f === p.field) charge(s, p, 1, out);
  if (completes(s, p, p.lanes[st])) {
    p.done[st] = true; addPoints(s, p, s.town.points.stage, out);
    out.push({ t: 'complete', p: p.id, stage: st, cards: [...p.lanes[st]], special: p.lanes[st].length < s.T.stageComplete_default });
    if (p.done.every(Boolean)) { s.winner = p.id; s.phase = 'over'; s.pending = null; s.queue = []; out.push({ t: 'win', p: p.id }); }   // R-6
  }
}
function addPoints(s, p, n, out) { s.city.points += n; if (p) p.contrib += n; }
function growTown(s, p, f, st, out) {
  const c = s.city, cost = levelCosts(s); c.work[f]++; addPoints(s, p, s.town.points.card, out);
  let lv = c.levels[f], built = false;
  while (lv < 4 && c.work[f] >= cost[lv]) { lv++; built = true; const id = s.town.projects[f][lv - 1].id; c.built.push({ id, p: p.id, round: s.round }); addPoints(s, p, s.town.points.project, out); out.push({ t: 'build', field: f, level: lv, id, p: p.id }); }
  c.levels[f] = lv; if (!built) out.push({ t: 'work', field: f, level: lv, stage: st, now: c.work[f], next: cost[lv] ?? null });
  c.history.push({ f, st, p: p.id, lv: [...c.levels], round: s.round });
}
export function charge(s, p, n, out) { if (!s.skills || p.skillUsed) return; const b = p.skill; p.skill = Math.min(s.town.skillCost, p.skill + n); if (p.skill > b) out.push({ t: 'charge', p: p.id, v: p.skill, ready: p.skill >= s.town.skillCost && b < s.town.skillCost }); }
/** 現場チャレンジ（3択）の結果。勝敗のルールには触れず、まちポイントとスキルだけに効く */
export function quizResult(s, pid, ok) { const out = [], p = s.players[pid]; if (ok) { addPoints(s, p, s.town.points.quiz, out); charge(s, p, 2, out); } return out; }
export const skillReady = (s, p) => s.skills && !p.skillUsed && p.skill >= s.town.skillCost && s.phase === 'draw' && current(s) === p.id;

export function apply(s, a) {
  const out = []; if (s.phase === 'over') return out;
  if (s.pending) { resolvePending(s, a, out); return out; }
  const p = s.players[current(s)];
  switch (a.t) {
    case 'draw': {                                                     // A/B 共通：山札か捨て札の一番上から1枚
      if (s.phase !== 'draw') throw Error('draw phase');
      const c = a.from === 'discard' ? s.discard.pop() : drawCard(s, out); if (c == null) throw Error('no card');
      p.hand.push(c); s.mode = a.mode; s.phase = a.mode === 'B' ? 'reorganize' : 'play';
      out.push({ t: 'draw', p: p.id, card: c, from: a.from || 'deck' });
      if (s.phase === 'play' && !playable(p).length) { s.phase = 'reorganize'; out.push({ t: 'noplay', p: p.id }); }   // 出せるカードが無ければ業務調整へ
      break;
    }
    case 'play': {                                                     // 選択肢A
      if (s.phase !== 'play') throw Error('play phase'); const c = p.hand[a.i]; if (c == null || p.done[cardStage(c)]) throw Error('illegal');
      p.hand.splice(a.i, 1); placeCard(s, p, c, out, 'turn');
      if (s.phase !== 'over' && s.bonusPlay) { s.bonusPlay = false; if (playable(p).length) { out.push({ t: 'again', p: p.id }); break; } }
      if (s.phase !== 'over') endTurn(s, out); break;
    }
    case 'toB': if (s.phase !== 'play') throw Error('phase'); s.phase = 'reorganize'; break;
    case 'toA': if (s.phase !== 'reorganize' || !playable(p).length) throw Error('phase'); s.phase = 'play'; break;
    case 'discard': {                                                  // 選択肢B: 2枚以上捨てて5枚まで補充（R-2）
      if (s.phase !== 'reorganize' || new Set(a.is).size !== a.is.length || a.is.length < s.T.reorganizeMinDiscard || a.is.some(i => p.hand[i] == null)) throw Error('illegal');
      const cs = [...a.is].sort((x, y) => y - x).map(i => p.hand.splice(i, 1)[0]); s.discard.push(...cs); p.discarded += cs.length;
      const got = refill(s, p, out); s.bonusPlay = false; out.push({ t: 'reorganize', p: p.id, n: cs.length, cards: cs, got }); endTurn(s, out); break;
    }
    case 'skill': useSkill(s, p, a, out); break;
    default: throw Error('unknown ' + a.t);
  }
  return out;
}
function refill(s, p, out) { const got = []; while (p.hand.length < s.T.reorganizeRefillToBase) { const c = drawCard(s, out); if (c == null) break; p.hand.push(c); got.push(c); } return got; }
function useSkill(s, p, a, out) {
  if (!skillReady(s, p)) throw Error('skill'); p.skillUsed++; p.skill = 0; const sk = s.town.skills[p.field]; out.push({ t: 'skill', p: p.id, id: sk.id });
  if (sk.id === 'bypass') s.bonusPlay = true;                          // 道路：この手番はもう1枚出せる
  if (sk.id === 'levee') p.shield = true;                              // 河川：次に「捨てる」イベントを受けたとき無効
  if (sk.id === 'hub') { const cs = []; for (let i = 0; i < 3; i++) { const c = drawCard(s, out); if (c != null) cs.push(c); } if (cs.length) s.pending = { t: 'keep', p: p.id, cards: cs, rest: 'DISCARD', skill: true }; }   // 港湾：山札3枚から1枚
  if (sk.id === 'cycle') { const n = p.hand.length; s.discard.push(...p.hand); p.hand = []; for (let i = 0; i < n + 1; i++) { const c = drawCard(s, out); if (c != null) p.hand.push(c); } out.push({ t: 'cycle', p: p.id, n: n + 1 }); }   // 上下水道：手札を全て入れ替え＋1枚
}
function endTurn(s, out) {
  s.turn++; s.bonusPlay = false;
  if (s.turn >= s.n) { s.turn = 0; startEvents(s, out); }              // R-5: 全員1巡の最後にイベント
  else { s.phase = 'draw'; out.push({ t: 'turn', p: current(s) }); }
}
// ---------------------------------------------------------------- イベント
function startEvents(s, out) {
  s.phase = 'event'; s.eventsLeft = 1 + (s.extra ? s.extra - 1 : 0); s.extra = 0;    // 省庁予算UP: 次回は合計2枚公開
  out.push({ t: 'eventPhase', n: s.eventsLeft }); nextEvent(s, out);
}
function nextEvent(s, out) {
  if (s.eventsLeft-- <= 0) {
    s.round++; s.phase = 'draw'; out.push({ t: 'round', n: s.round }); out.push({ t: 'turn', p: current(s) }); return;
  }
  if (!s.events.length) { s.events = shuffle(s.eventDiscard, s.r); s.eventDiscard = []; }
  const id = s.events.pop(), e = s.ev[id], x = e.effect; s.eventNow = id; s.lastEvent = id;
  out.push({ t: 'event', id }); disaster(s, e, out);
  s.queue = [...s.order];
  if (x.type === 'EXTRA_EVENTS_NEXT_TURN') { s.extra = x.count; s.queue = []; }
  if (x.type === 'PASS_HAND') { const d = x.direction === 'LEFT' ? -1 : 1, h = s.players.map(p => p.hand); s.order.forEach(i => { s.players[right(s, i, d)].hand = h[i]; }); s.queue = []; out.push({ t: 'pass', d }); }
  // JV は「手番順に」処理されるので、奪う相手の手札は都度の状態を見る
  stepEvent(s, out);
}
/** 災害に対するまちの備え。整備レベルが足りていれば被害を防ぐ（カードの効果とは独立） */
function disaster(s, e, out) {
  const d = s.town.disasters[e.id]; if (!d) return;
  const score = d.fields.reduce((a, f) => a + s.city.levels[f], 0), ok = score >= d.need;
  if (ok) { s.city.saves++; s.city.points += s.town.points.save; } else { s.city.hits++; s.city.points = Math.max(0, s.city.points - s.town.points.hit); }
  out.push({ t: 'disaster', ev: e.id, ok, score, need: d.need, pts: ok ? s.town.points.save : -s.town.points.hit });
}
export function discardCandidates(s, p, x) { const o = []; for (const n of x.stages) { const st = STAGES.indexOf(n); if (p.done[st]) continue; p.lanes[st].forEach((c, i) => { if (!x.fields || x.fields.includes(FIELDS[cardField(c)])) o.push([st, i]); }); } return o; }
function stepEvent(s, out) {
  const e = s.ev[s.eventNow], x = e.effect;
  while (s.queue.length) {
    const p = s.players[s.queue.shift()];
    if (x.type === 'PLAY_ONE_OF' || x.type === 'PLAY_ANY') {
      const is = playable(p).filter(i => x.type === 'PLAY_ANY' || x.stages.includes(STAGES[cardStage(p.hand[i])]));
      if (!is.length) { out.push({ t: 'skip', p: p.id, why: 'nocard' }); continue; }
      s.pending = { t: 'evplay', p: p.id, is }; return;
    }
    if (x.type === 'DISCARD_ONE_OF' || x.type === 'DISCARD_ALL_OF') {
      const cs = discardCandidates(s, p, x); if (!cs.length) { out.push({ t: 'skip', p: p.id, why: 'safe' }); continue; }
      if (p.shield) { p.shield = false; out.push({ t: 'shield', p: p.id }); continue; }
      if (x.type === 'DISCARD_ALL_OF') { for (const n of x.stages) { const st = STAGES.indexOf(n); if (p.done[st]) continue; const l = p.lanes[st].splice(0); s.discard.push(...l); out.push({ t: 'lose', p: p.id, stage: st, cards: l }); } continue; }
      if (cs.length === 1 || cs.every(([a, i]) => p.lanes[a][i] === p.lanes[cs[0][0]][cs[0][1]])) { loseField(s, p, cs[0], out); continue; }
      s.pending = { t: 'evdiscard', p: p.id, cs }; return;
    }
    if (x.type === 'DRAW_LOOK_KEEP') { const cs = []; for (let i = 0; i < x.draw; i++) { const c = drawCard(s, out); if (c != null) cs.push(c); } if (cs.length) { s.pending = { t: 'keep', p: p.id, cards: cs, rest: x.restTo }; return; } continue; }
    if (x.type === 'STEAL_HAND_RANDOM') { const q = s.players[right(s, p.id, x.direction === 'LEFT' ? -1 : 1)]; for (let k = 0; k < x.count && q.hand.length; k++) { const c = q.hand.splice(Math.floor(s.r() * q.hand.length), 1)[0]; p.hand.push(c); out.push({ t: 'steal', p: p.id, from: q.id, card: c, area: 'hand' }); } continue; }
    if (x.type === 'STEAL_FIELD_CARD') { const q = s.players[right(s, p.id, x.direction === 'LEFT' ? -1 : 1)], cs = []; q.lanes.forEach((l, st) => { if (!q.done[st]) l.forEach((c, i) => cs.push([st, i])); }); if (!cs.length) { out.push({ t: 'skip', p: p.id, why: 'notarget' }); continue; } s.pending = { t: 'evsteal', p: p.id, from: q.id, cs }; return; }
  }
  // 手札が4枚以下なら5枚へ補充（FR-32）
  for (const i of s.order) { const p = s.players[i]; if (p.hand.length < s.T.reorganizeRefillToBase) { const got = refill(s, p, out); if (got.length) out.push({ t: 'refill', p: i, n: got.length }); } }
  s.eventDiscard.push(s.eventNow); s.eventNow = null; out.push({ t: 'eventEnd' }); nextEvent(s, out);
}
function loseField(s, p, [st, i], out) { const c = p.lanes[st].splice(i, 1)[0]; s.discard.push(c); out.push({ t: 'lose', p: p.id, stage: st, cards: [c] }); }
function resolvePending(s, a, out) {
  const q = s.pending, p = s.players[q.p];
  if (q.t === 'evplay') {
    if (a.i != null && !q.is.includes(a.i)) throw Error('illegal'); s.pending = null;
    if (a.i != null) { const c = p.hand.splice(a.i, 1)[0]; placeCard(s, p, c, out, 'event'); if (s.phase === 'over') return; } else out.push({ t: 'skip', p: p.id, why: 'pass' });
  } else if (q.t === 'evdiscard') { const c = q.cs[a.k]; if (!c) throw Error('illegal'); s.pending = null; loseField(s, p, c, out); }
  else if (q.t === 'evsteal') { const c = q.cs[a.k]; if (!c) throw Error('illegal'); s.pending = null; const o = s.players[q.from], x = o.lanes[c[0]].splice(c[1], 1)[0]; p.hand.push(x); out.push({ t: 'steal', p: p.id, from: o.id, card: x, stage: c[0], area: 'field' }); }
  else if (q.t === 'keep') {
    const c = q.cards[a.k]; if (c == null) throw Error('illegal'); s.pending = null; p.hand.push(c); const rest = q.cards.filter((_, i) => i !== a.k);
    if (q.rest === 'DISCARD') s.discard.push(...rest); else if (q.rest === 'DECK_TOP') s.deck.push(...rest); else s.deck.unshift(...rest);
    out.push({ t: 'keep', p: p.id, card: c }); if (q.skill) return;      // スキルの場合は手番に戻る
  }
  stepEvent(s, out);
}
// ---------------------------------------------------------------- まちの指標
export function cityStats(s) {
  const L = s.city.levels, sum = L[0] + L[1] + L[2] + L[3], done = s.players.reduce((a, p) => a + p.done.filter(Boolean).length, 0);
  const density = Math.min(1, sum / 16 * .78 + done / (s.n * 4) * .14 + Math.min(1, s.city.work.reduce((a, b) => a + b, 0) / (levelCosts(s)[3] * 4)) * .08);
  const pop = Math.round((3200 + 200000 * density ** 2 + s.city.points * 16 / s.n) / 10) * 10;
  let rank = 0; s.town.ranks.forEach((r, i) => { if (pop >= r.pop) rank = i; });
  const m = [L[0] * 22 + 12, L[1] * 22 + 12, L[2] * 22 + 12, L[3] * 22 + 12];
  return { density, pop, rank, meters: m, sum };
}
