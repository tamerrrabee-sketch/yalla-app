// Phase 3 step 10 (C16): web-font stylesheets load without blocking the first paint (media="print"), then are
// switched to all media once loaded. This used to be an inline onload="" handler, which the CSP no longer allows.
// Phase 8: there are two such stylesheets (the display font loads with display=optional, so it never shifts layout).
document.querySelectorAll<HTMLLinkElement>('link[data-async-font]').forEach(link => {
  const use = () => { link.media = 'all'; };
  if (link.sheet) use();
  else link.addEventListener('load', use, { once: true });
});
