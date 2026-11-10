import api from './api';

export function productImageSource(source: string, baseURL: string): { privatePath?: string; publicURL?: string } {
  const base = new URL(baseURL);
  const url = new URL(source, base.origin);
  const privateRoute = /^\/api\/v1\/products\/images\/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
  if (url.username || url.password || url.hash) return {};
  if (privateRoute.test(url.pathname)) {
    if (url.origin !== base.origin || url.search) return {};
    return { privatePath: url.pathname.replace(/^\/api\/v1/, '') };
  }
  // Private legacy paths and token-bearing URLs must never reach a public img.
  if (url.pathname.startsWith('/static/') || url.pathname.startsWith('/api/') || /token|authorization/i.test(url.search)) return {};
  return url.protocol === 'https:' ? { publicURL: url.href } : {};
}

export function loadPrivateProductImage(path: string, onReady: (url: string) => void, onError: () => void) {
  const controller = new AbortController();
  let objectURL: string | undefined;
  let disposed = false;
  void api.get<Blob>(path, { responseType: 'blob', signal: controller.signal }).then(({ data }) => {
    if (disposed) return;
    if (!['image/png', 'image/jpeg', 'image/webp'].includes(data.type)) throw new Error('Unsupported image');
    objectURL = URL.createObjectURL(data);
    onReady(objectURL);
  }).catch(() => { if (!disposed) onError(); });
  return () => {
    disposed = true;
    controller.abort();
    if (objectURL) URL.revokeObjectURL(objectURL);
  };
}
