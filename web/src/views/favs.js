/* Screen "favs": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { PLACES, S, V, ic, pCard, t, topbar } from '../legacy/app.js';
import { install_memories_1, memCard } from './memories.js'; // Phase 11: stamps & saved places backup
export function install_favs_1(){install_memories_1();
V.favs=()=>{const F=S.favs.filter(k=>PLACES[k]),R=S.recent.filter(k=>PLACES[k]&&!S.favs.includes(k)).slice(0,8);return topbar(t('favT'))+`<main class="stack">${F.length?`<div class="pgrid">${F.map(k=>pCard(k)).join('')}</div>`:`<div class="exempty"><div class="exei" style="background:linear-gradient(135deg,#F43F5E,#BE123C)">${ic('heart','#fff',34)}</div><div class="b">${t('favNone')}</div><button class="btn sm" data-act="nav" data-v="explore">${t('exploreT')}</button></div>`}${R.length?`<div class="sec-title">${t('recentT')}</div><div class="rail">${R.map(k=>pCard(k,{w:1,s:1})).join('')}</div>`:''}${memCard()}</main>`};
}
