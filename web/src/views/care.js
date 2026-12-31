/* Care information remains readable when request submission is unavailable. */
import { HOSP, L, S, V, esc, ic, t, topbar } from '../legacy/app.js';

const COPY = {
  en: {
    description: 'Compare hospital information and, when available, send a non-urgent request. This is not an emergency service; response times are not guaranteed.',
    offline: 'You are offline. Requests cannot be sent. Reconnect to use the request form.',
    unavailable: 'Care requests are unavailable in this version. You can still compare hospital information. Contact the hospital directly outside this app.',
  },
  ar: {
    description: 'قارن معلومات المستشفيات، وأرسل طلبًا غير عاجل عندما تكون الخدمة متاحة. هذه ليست خدمة طوارئ، ولا نضمن وقت الرد.',
    offline: 'أنت غير متصل بالإنترنت. لا يمكن إرسال الطلبات. أعد الاتصال لاستخدام نموذج الطلب.',
    unavailable: 'طلبات الرعاية غير متاحة في هذه النسخة. يمكنك مقارنة معلومات المستشفيات. تواصل مع المستشفى مباشرة خارج هذا التطبيق.',
  },
  fr: {
    description: 'Comparez les informations sur les hôpitaux et, lorsque le service est disponible, envoyez une demande non urgente. Ce n’est pas un service d’urgence ; le délai de réponse n’est pas garanti.',
    offline: 'Vous êtes hors ligne. Les demandes ne peuvent pas être envoyées. Reconnectez-vous pour utiliser le formulaire.',
    unavailable: 'Les demandes de soins ne sont pas disponibles dans cette version. Vous pouvez comparer les informations sur les hôpitaux. Contactez directement l’hôpital en dehors de cette application.',
  },
  de: {
    description: 'Vergleichen Sie Krankenhausinformationen und senden Sie, sofern verfügbar, eine nicht dringende Anfrage. Dies ist kein Notfalldienst; die Antwortzeit ist nicht garantiert.',
    offline: 'Sie sind offline. Anfragen können nicht gesendet werden. Stellen Sie die Verbindung wieder her, um das Anfrageformular zu nutzen.',
    unavailable: 'Anfragen zur medizinischen Betreuung sind in dieser Version nicht verfügbar. Sie können Krankenhausinformationen vergleichen. Kontaktieren Sie das Krankenhaus direkt außerhalb dieser App.',
  },
  ru: {
    description: 'Сравнивайте информацию о больницах и, когда сервис доступен, отправляйте несрочные запросы. Это не экстренная служба; время ответа не гарантируется.',
    offline: 'Вы не подключены к интернету. Запросы нельзя отправить. Подключитесь, чтобы воспользоваться формой запроса.',
    unavailable: 'Запросы на медицинское сопровождение недоступны в этой версии. Вы можете сравнивать информацию о больницах. Свяжитесь с больницей напрямую вне этого приложения.',
  },
  zh: {
    description: '比较医院信息，并在服务可用时发送非紧急请求。这不是急救服务，也不保证回复时间。',
    offline: '您处于离线状态，无法发送请求。请重新联网以使用请求表单。',
    unavailable: '此版本不提供医疗协助请求服务。您仍可比较医院信息。请在此应用之外直接联系医院。',
  },
};

export function careAvailability() {
  if (!window.YC?.enabled || typeof window.YC.saveCare !== 'function') return 'unavailable';
  return navigator.onLine ? 'available' : 'offline';
}
export function careContext(state = careAvailability()) {
  const copy = COPY[S.lang] || COPY.en;
  return `<div class="small muted" style="line-height:1.5">${esc(copy.description)}</div>` +
    (state === 'available' ? '' : `<div class="card small muted" role="status" data-care-availability="${state}">${esc(copy[state])}</div>`);
}

export function install_care_1(){
V.care=()=>{const st=S.care.step, availability=careAvailability();return topbar(t('careT'))+`<main class="stack">${careContext(availability)}<button class="ask8bar" data-act="go" data-v="medplan">${ic('cal','currentColor',20)}<span><b>${t('md8T')}</b><span>${t('md8Bar')}</span></span></button><div class="sec-title" style="margin:4px 0 0">${t('compare')}</div>
 ${HOSP.map((h,i)=>`<div class="card"><div class="row between"><div><div class="b">${L(h)}</div><div class="xs muted">${L(h.area)} · ${h.acc?`${esc(h.acc)} · <a href="${h.src}" target="_blank" rel="noopener">${t('accSrc')}</a>`:t('hospVet')}</div></div></div>${availability==='available'?`<button class="btn sm ${S.care.hospital===i?'':'sec'}" style="margin-top:10px" data-act="quote" data-i="${i}">${S.care.hospital===i?t('quoteReq'):t('requestQuote')}</button>`:''}</div>`).join('')}
 <div class="sec-title" style="margin:6px 0 0">${t('tracker')}</div>${['c1','c2','c3','c4','c5','c6'].map((k,i)=>`<button class="list-item" data-act="careStep" data-i="${i}"><div class="avatar" style="width:30px;height:30px;font-size:13px;${i<st?'background:var(--teal);color:#fff':''}">${i+1}</div><div class="small b" style="flex:1">${t(k)}</div>${i<st?ic('shield','#0E6E6B',18):''}</button>`).join('')}<div class="xs muted">${t('noAdvice')}</div></main>`};
}
