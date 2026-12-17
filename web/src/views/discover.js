/* Phase 12: "Discover Egypt" on Home — a dark band of large photo cards (owner photos, D-042).
   Guide cards open the "story" screen (loaded on first use); destination cards open the city screen.
   Cards that use an illustration say so on the card. Images are lazy-loaded WebP (900 px). */
import { S, ic, t } from '../legacy/app.js';
import CARDS from '../data/DISCOVER.json';

const pick = o => (o && (o[S.lang] || o.en)) || '';

export function discoverBand() {
  return `<section class="dsc12" aria-labelledby="dsc12-h">
  <div class="dsc12hd"><h2 id="dsc12-h" class="dsc12t">${t('dsc12T')}</h2><p class="dsc12d">${t('dsc12D')}</p></div>
  <div class="dsc12r" role="list">${CARDS.map((c, i) => {
    const story = c.k === 'story';
    const title = story ? pick(c.title) : t('city_' + c.id);
    const kick = story ? pick(c.kicker) : t('dsc12City');
    const act = story ? `data-act="go" data-v="story" data-id="${c.id}"` : `data-act="xCity" data-id="${c.id}"`;
    return `<div role="listitem"><button class="dsc12c" ${act}>
     <img src="photos/${c.photo}.webp" alt="" loading="${i < 2 ? 'eager' : 'lazy'}" decoding="async" width="900" height="1125">
     <span class="dsc12g" aria-hidden="true"></span>
     <span class="dsc12k">${story ? ic('doc', 'currentColor', 14) : ic('map', 'currentColor', 14)}${story ? t('dsc12Guide') : kick}</span>
     ${c.ill ? `<span class="dsc12i">${t('ill12Short')}</span>` : ''}
     <span class="dsc12b"><span class="dsc12s">${story ? kick : ''}</span><span class="dsc12n">${title}</span></span>
     <span class="dsc12a" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7M9 7h8v8"/></svg></span></button></div>`;
  }).join('')}</div></section>`;
}
