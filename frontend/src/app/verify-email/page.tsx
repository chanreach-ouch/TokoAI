"use client";

import { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Loader2,
  MailCheck,
} from "lucide-react";
import { TokoLogo } from "@/components/landing/TokoLogo";
import api from "@/lib/api";
import { apiErrorMessage } from "@/lib/errors";

// Deduplicate single-use token confirmation across React 19 StrictMode double mounts.
const confirmationRequests = new Map<string, Promise<void>>();

function confirmEmailToken(token: string): Promise<void> {
  const existing = confirmationRequests.get(token);
  if (existing) return existing;
  const req = api
    .post("/auth/verify-email/confirm", { token })
    .then(() => undefined);
  confirmationRequests.set(token, req);
  return req;
}

function VerifyEmailContent() {
  const searchParams = useSearchParams();
  const token = (searchParams.get("token") || "").trim();

  const [status, setStatus] = useState<"verifying" | "verified" | "error">(
    token ? "verifying" : "error",
  );
  const [errorMessage, setErrorMessage] = useState(
    token
      ? ""
      : "This verification link is missing a token. Request a new link from Account Security in Settings.",
  );

  useEffect(() => {
    if (!token) return;
    let active = true;
    void confirmEmailToken(token)
      .then(() => {
        if (active) setStatus("verified");
      })
      .catch((err: unknown) => {
        if (!active) return;
        setStatus("error");
        setErrorMessage(
          apiErrorMessage(
            err,
            "This verification link is invalid, already used, or expired.",
          ),
        );
      });
    return () => {
      active = false;
    };
  }, [token]);

  if (status === "verifying") {
    return (
      <div role="status" className="space-y-4 py-4">
        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-blue-50 text-[#1B38A6] border border-blue-200/80">
          <Loader2 size={22} aria-hidden="true" className="animate-spin" />
        </div>
        <div className="space-y-1.5">
          <h1 className="font-display text-[1.9rem] sm:text-[2.15rem] font-medium tracking-[-0.04em] leading-[1.06] text-[#1D1D1F]">
            Verifying your email
          </h1>
          <p className="text-sm leading-[1.6] text-[#6E6E73]">
            Confirming your verification link with TokoAI...
          </p>
        </div>
      </div>
    );
  }

  if (status === "verified") {
    return (
      <div className="space-y-6">
        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-emerald-50 text-emerald-700 border border-emerald-200/80">
          <CheckCircle2 size={22} aria-hidden="true" />
        </div>
        <div className="space-y-2">
          <p className="inline-flex items-center gap-1.5 text-xs font-medium text-[#00897B]">
            <MailCheck size={14} aria-hidden="true" />
            Email Confirmed
          </p>
          <h1 className="font-display text-[1.9rem] sm:text-[2.15rem] font-medium tracking-[-0.04em] leading-[1.06] text-[#1D1D1F]">
            Email address verified
          </h1>
          <p className="text-sm leading-[1.6] text-[#6E6E73]">
            Your TokoAI account email is now verified. You can return to your
            shop dashboard.
          </p>
        </div>
        <div className="flex flex-col sm:flex-row gap-3">
          <Link
            href="/dashboard"
            className="inline-flex min-h-12 flex-1 items-center justify-center gap-2 rounded-full bg-[#1D1D1F] px-6 text-sm font-medium text-white shadow-xs transition-all duration-200 toko-ease hover:bg-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] focus-visible:ring-offset-2"
          >
            <span>Open dashboard</span>
            <ArrowRight size={15} aria-hidden="true" />
          </Link>
          <Link
            href="/login"
            className="inline-flex min-h-12 items-center justify-center rounded-full border border-black/[0.12] bg-white px-5 text-sm font-medium text-[#1D1D1F] hover:bg-[#F5F5F7] transition-colors"
          >
            Sign in
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-rose-50 text-rose-700 border border-rose-200/80">
        <AlertTriangle size={22} aria-hidden="true" />
      </div>
      <div className="space-y-2">
        <h1 className="font-display text-[1.9rem] sm:text-[2.15rem] font-medium tracking-[-0.04em] leading-[1.06] text-[#1D1D1F]">
          Verification could not be completed
        </h1>
        <p role="alert" className="text-sm leading-[1.6] text-rose-800">
          {errorMessage}
        </p>
      </div>
      <div className="flex flex-col sm:flex-row gap-3">
        <Link
          href="/dashboard/settings"
          className="inline-flex min-h-12 flex-1 items-center justify-center gap-2 rounded-full bg-[#1D1D1F] px-6 text-sm font-medium text-white shadow-xs transition-all duration-200 toko-ease hover:bg-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] focus-visible:ring-offset-2"
        >
          <span>Go to settings</span>
          <ArrowRight size={15} aria-hidden="true" />
        </Link>
        <Link
          href="/dashboard"
          className="inline-flex min-h-12 items-center justify-center rounded-full border border-black/[0.12] bg-white px-5 text-sm font-medium text-[#1D1D1F] hover:bg-[#F5F5F7] transition-colors"
        >
          Dashboard
        </Link>
      </div>
    </div>
  );
}

export default function VerifyEmailPage() {
  return (
    <div className="min-h-screen bg-[#F5F5F7] text-[#1D1D1F] flex flex-col selection:bg-[#00897B]/15 selection:text-[#1D1D1F] font-sans">
      <header className="sticky top-4 z-20 mx-auto w-full max-w-5xl px-4">
        <div className="flex h-14 items-center justify-between rounded-full border border-black/[0.08] bg-white/80 px-4 sm:px-5 backdrop-blur-md shadow-[0_8px_28px_-14px_rgba(0,0,0,0.12)]">
          <Link
            href="/"
            className="inline-flex min-h-11 items-center rounded-full px-1 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]"
          >
            <TokoLogo size="sm" theme="light" />
          </Link>

          <Link
            href="/dashboard"
            className="toko-link-line inline-flex min-h-11 items-center px-2 text-xs sm:text-[13px] font-medium text-[#1D1D1F] hover:text-black transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] rounded-full"
          >
            Dashboard
          </Link>
        </div>
      </header>

      <main className="mx-auto flex w-full max-w-xl flex-1 items-center px-4 py-10 sm:py-14">
        <section className="w-full rounded-[28px] border border-black/[0.08] bg-white p-6 sm:p-9 lg:p-10 shadow-[0_24px_60px_-24px_rgba(0,0,0,0.12)]">
          <Suspense
            fallback={
              <div className="py-10 text-center text-sm text-[#6E6E73]">
                Checking verification link...
              </div>
            }
          >
            <VerifyEmailContent />
          </Suspense>
        </section>
      </main>
    </div>
  );
}
