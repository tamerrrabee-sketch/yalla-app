// Phase 3 step 10 (C16): the web-font stylesheet loads without blocking the first paint (media="print"), then is
// switched to all media once loaded. This used to be an inline onload="" handler, which the CSP no longer allows.
const link = document.querySelector<HTMLLinkElement>('link[data-async-font]');
if (link) {
  const use = () => { link.media = 'all'; };
  if (link.sheet) use();
  else link.addEventListener('load', use, { once: true });
}
