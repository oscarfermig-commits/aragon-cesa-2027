
const CACHE = "aragon-cesa-v341";

const ARCHIVOS = [
  "./",
  "./index.html",
  "./manifest.json",
  "./icon-192.png",
  "./icon-navidad.svg",
  "./icon-512.png",
  "./partidos.json",
  "./calendario-completo.json",
  "./resultados.json"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE)
      .then(cache => cache.addAll(ARCHIVOS))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(
        keys.filter(key =>
          key.startsWith("aragon-cesa-") &&
          key !== CACHE
        ).map(key => caches.delete(key))
      )
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  if (event.request.method !== "GET") return;
  if (new URL(event.request.url).origin !== self.location.origin) return;

  event.respondWith(
    fetch(event.request).then(response => {
      if (response.ok) {
        const copia = response.clone();
        event.waitUntil(
          caches.open(CACHE).then(cache =>
            cache.put(event.request, copia)
          )
        );
      }
      return response;
    }).catch(async () => {
      const guardado = await caches.match(event.request);
      if (guardado) return guardado;
      if (event.request.mode === "navigate") {
        return await caches.match("./index.html") ||
          Response.error();
      }
      return Response.error();
    })
  );
});
