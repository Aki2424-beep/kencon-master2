// 公式カードSVG（assets/official）を軽量化して assets/web/cards.json にまとめる:  node tools/cards.mjs
// 業務カード 0〜15（分野*4+段階）、back、得意分野 t0〜t3・tback、イベント（あれば）ev_*
import fs from 'node:fs'; import { optimize } from 'svgo'; import zlib from 'node:zlib';
const D = 'assets/official/', F = ['douro', 'kasen', 'kouwan', 'jougesui'], S = ['chousa', 'keikaku', 'sekkei', 'iji'], src = {}, out = {};
F.forEach((f, i) => S.forEach((s, j) => { src[i * 4 + j] = `gyoumu_${f}_${s}`; })); src.back = 'gyoumu_back'; Object.assign(src, { t0: 'tokui04_douro', t1: 'tokui01_kasen', t2: 'tokui02_kouwan', t3: 'tokui03_jogesuidou', tback: 'tokui00_back' });
for (const f of fs.readdirSync(D)) if (f.startsWith('ev_')) src[f.replace(/\.svg$/, '')] = f.replace(/\.svg$/, '');
for (const k in src) { const p = D + src[k] + '.svg'; if (!fs.existsSync(p)) { console.log('なし', src[k]); continue; } const s = fs.readFileSync(p, 'utf8'); if (/<text|<script|<image|href="http/.test(s)) console.log('要確認', src[k]); out[k] = optimize(s, { multipass: true, floatPrecision: 2, plugins: [{ name: 'preset-default', params: { overrides: { cleanupIds: false } } }] }).data.replace('viewBox="0 0 172.91 274.96"', 'viewBox="8.5 0 155.91 274.96"'); }   // 余白つきで書き出された2枚は寸法をそろえる
const j = JSON.stringify(out); fs.writeFileSync('assets/web/cards.json', j); console.log(Object.keys(out).length, '枚', j.length, 'gz', zlib.gzipSync(j).length);
