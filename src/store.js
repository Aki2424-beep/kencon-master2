// 端末内の保存（プロフィール・設定・途中のゲーム）。保存できない環境でも遊べるように全て try/catch
const K = 'kencon2.'; const mem = {};
const get = (k, d) => { try { const v = localStorage.getItem(K + k); return v ? JSON.parse(v) : mem[k] ?? d; } catch { return mem[k] ?? d; } }, set = (k, v) => { mem[k] = v; try { v == null ? localStorage.removeItem(K + k) : localStorage.setItem(K + k, JSON.stringify(v)); } catch { } };
export const profile = { xp: 0, games: 0, wins: 0, quizOk: 0, infra: {}, events: {}, badges: {}, best: 0, ...get('profile', {}) };
export const settings = { sound: true, bgm: true, fast: false, quality: 'auto', quiz: true, skills: true, seats: null, ...get('settings', {}) };
export const saveProfile = () => set('profile', profile), saveSettings = () => set('settings', settings);
export const saveGame = g => set('game', g), loadGame = () => get('game', null);
