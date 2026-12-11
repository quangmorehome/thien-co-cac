const V = 'tcc-v3';
const CDN = ['cdn.tailwindcss.com', 'fonts.googleapis.com', 'fonts.gstatic.com'];
self.addEventListener('install', e => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const u = new URL(e.request.url);
  if (u.pathname.includes('/audio/')) return;  // âm thanh: để trình duyệt tự tải (cần hỗ trợ tua và tải từng đoạn)
  if (CDN.includes(u.hostname)) {  // thư viện giao diện và phông chữ: dùng bản đã lưu để mở được khi mất mạng
    e.respondWith(caches.open(V).then(c => c.match(e.request).then(hit => {
      const net = fetch(e.request).then(r => { c.put(e.request, r.clone()); return r; }).catch(() => hit);
      return hit || net;
    })));
    return;
  }
  if (u.origin !== location.origin) return;
  e.respondWith(fetch(e.request).then(r => {  // dữ liệu và trang: mạng trước, offline thì dùng bản đã lưu
    const cp = r.clone(); caches.open(V).then(c => c.put(e.request, cp)).catch(() => { }); return r;
  }).catch(() => caches.match(e.request)));
});
