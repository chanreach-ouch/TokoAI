import Link from 'next/link';
import { Button } from '@/components/ui/design-system';

export function MerchantState({ loading, error, status, refresh }: {
  loading: boolean; error: string; status: number; refresh: () => void;
}) {
  return <div className="rounded-2xl border border-slate-200 bg-white p-6 text-sm leading-relaxed">
    {loading ? <p role="status">Loading recorded shop data…</p> : <>
      <p role="alert">{error || 'No response is available.'}</p>
      <div className="mt-4 flex flex-wrap gap-3">
        <Button variant="secondary" onClick={refresh}>Retry</Button>
        {status === 409 && <Link className="text-blue-700 underline" href="/onboarding">Review shop setup</Link>}
      </div>
    </>}
  </div>;
}
