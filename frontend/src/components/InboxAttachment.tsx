"use client";
import { useEffect, useState } from 'react';
import Image from 'next/image';
import api from '@/lib/api';
import { attachmentPath } from '@/lib/channels';

export function InboxAttachment({ conversation, attachment }: { conversation: string; attachment: { id: string; kind: string; status: string } }) {
  const [resource, setResource] = useState<{ url: string; mime: string } | null>(null);
  const [error, setError] = useState('');
  useEffect(() => {
    const controller = new AbortController();
    let alive = true, url = '';
    void api.get<Blob>(attachmentPath(conversation, attachment.id), { responseType: 'blob', signal: controller.signal }).then(({ data }) => {
      if (!alive) return;
      if (!['image/jpeg','image/png','image/webp','audio/ogg','audio/mpeg','audio/wav','audio/mp4','audio/webm'].includes(data.type) || data.size > 10 * 1024 * 1024) throw new Error('Unsupported attachment');
      url = URL.createObjectURL(data); setResource({ url, mime: data.type });
    }).catch(() => { if (alive) setError('Attachment unavailable. Ask the owner to review the channel or media policy.'); });
    return () => { alive = false; controller.abort(); if (url) URL.revokeObjectURL(url); };
  }, [conversation, attachment.id]);
  if (error) return <p role="status" className="text-xs text-amber-800">{error}</p>;
  if (!resource) return <p role="status" className="text-xs text-slate-500">Loading private attachment…</p>;
  return resource.mime.startsWith('image/') ? <Image unoptimized src={resource.url} alt="Buyer attachment" width={600} height={400} className="max-h-56 w-auto rounded-xl object-contain"/> : <audio controls preload="none" src={resource.url} aria-label="Buyer voice message" className="max-w-full"/>;
}
