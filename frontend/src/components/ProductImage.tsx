"use client";

import { useEffect, useState } from 'react';
import { useAuth } from '@/context/AuthContext';
import api from '@/lib/api';
import { loadPrivateProductImage, productImageSource } from '@/lib/product-image';

export default function ProductImage({ src, alt, className }: { src: string; alt: string; className?: string }) {
  const { token } = useAuth();
  const [loaded, setLoaded] = useState<{ source: string; token: string | null; url: string } | null>(null);
  const [failed, setFailed] = useState<{ source: string; token: string | null } | null>(null);
  let source: ReturnType<typeof productImageSource> = {};
  try { if (src) source = productImageSource(src, api.defaults.baseURL!); } catch { /* Invalid sources remain unavailable. */ }
  const privatePath = source.privatePath;
  useEffect(() => {
    if (!privatePath || !token) return;
    return loadPrivateProductImage(privatePath,
      url => setLoaded({ source: src, token, url }), () => setLoaded(null));
  }, [src, token, privatePath]);
  // Hide the previous tenant's blob immediately, before effect cleanup runs.
  const url = source.publicURL || (loaded?.source === src && loaded.token === token ? loaded.url : null);
  if (!url || (failed?.source === src && failed.token === token)) {
    return <span role="img" aria-label={`${alt}: image unavailable`} className={className} />;
  }
  // eslint-disable-next-line @next/next/no-img-element
  return <img src={url} alt={alt} className={className} loading="lazy" decoding="async" referrerPolicy="no-referrer" onError={() => setFailed({ source: src, token })} />;
}
