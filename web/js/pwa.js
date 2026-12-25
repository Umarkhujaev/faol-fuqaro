// Ilovani telefonga o'rnatish (PWA)
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
}
(function () {
  let ev = null;
  window.addEventListener('beforeinstallprompt', e => {
    e.preventDefault(); ev = e;
    if (document.getElementById('pwa-install')) return;
    const b = document.createElement('button');
    b.id = 'pwa-install';
    b.textContent = '📲 Ilovani telefonga o‘rnatish';
    b.className = 'pwa-install';
    b.addEventListener('click', async () => { if (!ev) return; ev.prompt(); await ev.userChoice; ev = null; b.remove(); });
    document.body.appendChild(b);
  });
})();
