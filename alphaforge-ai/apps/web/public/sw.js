const CACHE_NAME = "alphaforge-static-v1";
const DYNAMIC_CACHE_NAME = "alphaforge-dynamic-v1";

const STATIC_ASSETS = [
    "/",
    "/manifest.json",
    "/offline-center"
];

// Install Event: cache static shell assets
self.addEventListener("install", (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => {
            console.log("[Service Worker] Pre-caching offline assets");
            return cache.addAll(STATIC_ASSETS).catch((err) => {
                console.warn("[Service Worker] Pre-caching asset error:", err);
            });
        })
    );
    self.skipWaiting();
});

// Activate Event: clear old caches
self.addEventListener("activate", (event) => {
    event.waitUntil(
        caches.keys().then((keys) => {
            return Promise.all(
                keys.map((key) => {
                    if (key !== CACHE_NAME && key !== DYNAMIC_CACHE_NAME) {
                        console.log("[Service Worker] Removing old cache:", key);
                        return caches.delete(key);
                    }
                })
            );
        })
    );
    self.clients.claim();
});

// Fetch Event: intercept network calls and serve from cache or network
self.addEventListener("fetch", (event) => {
    const req = event.request;
    const url = new URL(req.url);

    // Bypass API requests to ensure dynamic REST endpoints aren't cache-polluted
    if (url.pathname.includes("/personalization/") || url.pathname.includes("/api/") || req.method !== "GET") {
        return;
    }

    event.respondWith(
        caches.match(req).then((cachedResponse) => {
            if (cachedResponse) {
                // Fetch in background to update cache (Stale-While-Revalidate)
                fetch(req).then((networkResponse) => {
                    if (networkResponse && networkResponse.status === 200) {
                        caches.open(DYNAMIC_CACHE_NAME).then((cache) => {
                            cache.put(req, networkResponse);
                        });
                    }
                }).catch(() => {/* Ignore network fail inside sw background fetch */ });
                return cachedResponse;
            }

            return fetch(req).then((networkResponse) => {
                if (!networkResponse || networkResponse.status !== 200) {
                    return networkResponse;
                }
                const responseToCache = networkResponse.clone();
                caches.open(DYNAMIC_CACHE_NAME).then((cache) => {
                    cache.put(req, responseToCache);
                });
                return networkResponse;
            }).catch(() => {
                // If completely offline and fetching HTML page, fallback to root
                if (req.headers.get("accept").includes("text/html")) {
                    return caches.match("/");
                }
            });
        })
    );
});

// Sync Event: Trigger background updates when online
self.addEventListener("sync", (event) => {
    if (event.tag === "offline-sync-queue") {
        console.log("[Service Worker] Background sync event triggered");
        event.waitUntil(
            // Broadcast communication to active client windows to execute their SyncEngine
            self.clients.matchAll().then((clients) => {
                clients.forEach((client) => {
                    client.postMessage({ type: "SYNC_TRIGGER", tag: event.tag });
                });
            })
        );
    }
});

// Push Alerts listener
self.addEventListener("push", (event) => {
    let data = { title: "AlphaForge AI Alert", body: "Notification received." };
    if (event.data) {
        try {
            data = event.data.json();
        } catch (e) {
            data = { title: "AlphaForge AI Alert", body: event.data.text() };
        }
    }

    const options = {
        body: data.body || data.message || "Institutional market intelligence alert.",
        icon: "/icons/icon-192.png",
        badge: "/icons/icon-192.png",
        vibrate: [100, 50, 100],
        data: {
            url: data.url || "/offline-center"
        }
    };

    event.waitUntil(
        self.registration.showNotification(data.title || "AlphaForge Broadcast Alert", options)
    );
});

// Notification click event configuration
self.addEventListener("notificationclick", (event) => {
    event.notification.close();
    const targetUrl = event.notification.data.url;
    event.waitUntil(
        self.clients.matchAll({ type: "window" }).then((clientList) => {
            for (const client of clientList) {
                if (client.url === targetUrl && "focus" in client) {
                    return client.focus();
                }
            }
            if (self.clients.openWindow) {
                return self.clients.openWindow(targetUrl);
            }
        })
    );
});
