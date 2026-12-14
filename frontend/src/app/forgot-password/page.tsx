"use client";

import { useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Mail,
  Shield,
} from "lucide-react";
import { TokoLogo } from "@/components/landing/TokoLogo";
import api from "@/lib/api";
import { apiErrorMessage } from "@/lib/errors";

interface ForgotPasswordResponse {
  status: string;
  delivery_status: "sent" | "disabled" | "failed" | string;
  message: string;
}

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [result, setResult] = useState<ForgotPasswordResponse | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage("");
    setResult(null);
    setIsSubmitting(true);
    try {
      const { data } = await api.post<ForgotPasswordResponse>(
        "/auth/forgot-password",
        { email: email.trim() },
      );
      setResult(data);
    } catch (err: unknown) {
      setErrorMessage(
        apiErrorMessage(
          err,
          "Could not process your password reset request right now. Please try again.",
        ),
      );
    } finally {
      setIsSubmitting(false);
    }
  };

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
            href="/login"
            className="toko-link-line inline-flex min-h-11 items-center px-2 text-xs sm:text-[13px] font-medium text-[#1D1D1F] hover:text-black transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] rounded-full"
          >
            Sign in
          </Link>
        </div>
      </header>

      <main className="mx-auto flex w-full max-w-xl flex-1 items-center px-4 py-10 sm:py-14">
        <section className="w-full rounded-[28px] border border-black/[0.08] bg-white p-6 sm:p-9 lg:p-10 shadow-[0_24px_60px_-24px_rgba(0,0,0,0.12)]">
          <div className="space-y-2">
            <p className="inline-flex items-center gap-1.5 text-xs font-medium text-[#1B38A6]">
              <span
                aria-hidden="true"
                className="h-1.5 w-1.5 rounded-full bg-[#1B38A6]"
              />
              Account Recovery
            </p>
            <h1 className="font-display text-[1.95rem] sm:text-[2.2rem] font-medium tracking-[-0.04em] leading-[1.04] text-[#1D1D1F]">
              Reset your password
            </h1>
            <p className="text-sm leading-[1.6] text-[#6E6E73]">
              Enter the email address for your TokoAI account. If an active
              account matches, we will issue a single-use reset link valid for 30
              minutes.
            </p>
          </div>

          {errorMessage && (
            <div
              role="alert"
              className="mt-5 flex items-start gap-2.5 rounded-2xl border border-rose-200 bg-rose-50/80 px-4 py-3 text-sm leading-[1.55] text-rose-900"
            >
              <AlertTriangle
                size={16}
                aria-hidden="true"
                className="mt-0.5 shrink-0 text-rose-600"
              />
              <span>{errorMessage}</span>
            </div>
          )}

          {result && (
            <div
              role={result.delivery_status === "failed" ? "alert" : "status"}
              className={`mt-5 flex items-start gap-2.5 rounded-2xl border px-4 py-3.5 text-sm leading-[1.55] ${
                result.delivery_status === "disabled"
                  ? "border-amber-200/90 bg-amber-50/80 text-amber-950"
                  : result.delivery_status === "failed"
                    ? "border-rose-200 bg-rose-50/80 text-rose-900"
                    : "border-emerald-200 bg-emerald-50/80 text-emerald-950"
              }`}
            >
              {result.delivery_status === "sent" ? (
                <CheckCircle2
                  size={16}
                  aria-hidden="true"
                  className="mt-0.5 shrink-0 text-emerald-700"
                />
              ) : (
                <AlertTriangle
                  size={16}
                  aria-hidden="true"
                  className={`mt-0.5 shrink-0 ${
                    result.delivery_status === "disabled"
                      ? "text-amber-700"
                      : "text-rose-600"
                  }`}
                />
              )}
              <div className="space-y-1">
                <p className="font-medium">
                  {result.delivery_status === "disabled"
                    ? "Email delivery is disabled in this environment"
                    : result.delivery_status === "failed"
                      ? "Email delivery failed"
                      : "Reset instructions requested"}
                </p>
                <p className="text-xs leading-relaxed opacity-90">
                  {result.message}
                </p>
              </div>
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-7 space-y-5">
            <div className="space-y-2">
              <label
                htmlFor="forgot-email"
                className="flex items-center gap-1.5 text-xs font-medium text-[#1D1D1F]"
              >
                <Mail size={14} aria-hidden="true" className="text-[#6E6E73]" />
                Seller Email Address
              </label>
              <input
                id="forgot-email"
                name="email"
                type="email"
                placeholder="seller@shop.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                autoComplete="email"
                className="flex h-12 w-full rounded-2xl border border-black/[0.10] bg-[#F5F5F7]/75 px-4 text-sm text-[#1D1D1F] placeholder:text-[#86868B] caret-[#1D1D1F] transition-colors duration-150 focus-visible:bg-white focus-visible:border-[#1D1D1F] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]/15 disabled:cursor-not-allowed disabled:opacity-50"
              />
            </div>

            <button
              type="submit"
              disabled={isSubmitting || !email.trim()}
              className="mt-2 inline-flex min-h-12 w-full items-center justify-center gap-2 rounded-full bg-[#1D1D1F] px-6 text-sm font-medium text-white shadow-xs transition-all duration-200 toko-ease hover:bg-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-45"
            >
              <span>
                {isSubmitting ? "Sending request..." : "Send reset link"}
              </span>
              <ArrowRight size={15} aria-hidden="true" />
            </button>
          </form>

          <div className="mt-8 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-t border-black/[0.08] pt-4 text-xs text-[#6E6E73]">
              <span className="inline-flex items-center gap-1.5">
                <Shield
                  size={13}
                  aria-hidden="true"
                  className="text-[#00897B]"
                />
                Resetting your password signs out all active sessions
              </span>
            </div>

            <p className="text-center text-xs sm:text-[13px] text-[#6E6E73]">
              <Link
                href="/login"
                className="inline-flex items-center gap-1.5 font-medium text-[#1D1D1F] hover:text-black transition-colors"
              >
                <ArrowLeft size={14} aria-hidden="true" />
                Back to sign in
              </Link>
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}
