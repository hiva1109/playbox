// 오프라인 저장: 한 번 열면 인터넷 없이도 다시 열린다.
// 새 판을 올릴 때는 VERSION 을 바꾼다 — 그래야 기기가 새 파일로 갈아 끼운다.
const VERSION = 'playbox-2026-12-18-8';
const FILES = ['./', './index.html', './manifest.webmanifest',
  './icons/icon-192.png', './icons/icon-512.png', './icons/maskable-512.png', './icons/apple-touch-icon.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// 놀이 화면(index.html)은 인터넷이 되면 늘 새것을 먼저 받는다 — 12-18 새 판을 올려도
// 저장해 둔 옛 판이 먼저 떠서 「가족 사진 칸이 없다」는 일이 있었다.
// 인터넷이 없거나 3초 안에 안 오면 저장해 둔 것을 보여 준다.
// 아이콘·글꼴은 바뀔 일이 거의 없어 저장해 둔 것을 먼저 쓴다.
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const mine = url.origin === self.location.origin;
  const font = /fonts\.(googleapis|gstatic)\.com$/.test(url.hostname);
  if (!mine && !font) return;
  const page = req.mode === 'navigate' || (mine && /\/(index\.html)?$/.test(url.pathname));
  e.respondWith(caches.open(VERSION).then(async c => {
    const hit = await c.match(req, {ignoreSearch: mine});
    const net = fetch(req, page ? {cache: 'no-cache'} : undefined).then(res => {
      if (res && (res.ok || res.type === 'opaque')) c.put(req, res.clone());
      return res;
    });
    if (!page) return hit || net.catch(() => hit);
    const wait = new Promise(r => setTimeout(() => r(null), 3000));
    const fresh = await Promise.race([net.catch(() => null), hit ? wait : new Promise(() => {})]);
    return fresh || hit || net;
  }));
});
