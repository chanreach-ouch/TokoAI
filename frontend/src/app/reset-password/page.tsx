"use client";

import { Suspense, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Eye,
  EyeOff,
  Lock,
  ShieldCheck,
} from "lucide-react";
import { TokoLogo } from "@/components/landing/TokoLogo";
import api from "@/lib/api";
import { apiErrorMessage } from "@/lib/errors";

function ResetPasswordContent() {
  const searchParams = useSearchParams();
  const token = (searchParams.get("token") || "").trim();

  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showNewPassword, setShowNewPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [isComplete, setIsComplete] = useState(false);

  const hasLength = newPassword.length >= 8;
  const hasLetter = /[A-Za-z]/.test(newPassword);
  const hasNumber = /\d/.test(newPassword);
  const hasSpecial = /[@$!%*#?&]/.test(newPassword);
  const isAllowedChars = /^[A-Za-z\d@$!%*#?&]*$/.test(newPassword);
  const isValidPassword =
    hasLength && hasLetter && hasNumber && hasSpecial && isAllowedChars;
  const passwordsMatch =
    confirmPassword.length > 0 && newPassword === confirmPassword;

  const criteria = [
    { met: hasLength, label: "8+ Characters" },
    { met: hasLetter, label: "At least 1 letter" },
    { met: hasNumber, label: "At least 1 number" },
    { met: hasSpecial, label: "Special symbol (@$!%*#?&)" },
  ] as const;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token) {
      setErrorMessage("This password reset link is missing a valid token.");
      return;
    }
    if (!isValidPassword) {
      setErrorMessage(
        "Password must be at least 8 characters and include a letter, a number, and one of @$!%*#?&.",
      );
      return;
    }
    if (!passwordsMatch) {
      setErrorMessage("Passwords do not match.");
      return;
    }

    setErrorMessage("");
    setIsSubmitting(true);
    try {
      await api.post("/auth/reset-password", {
        token,
        new_password: newPassword,
      });
      setNewPassword("");
      setConfirmPassword("");
      setIsComplete(true);
    } catch (err: unknown) {
      setErrorMessage(
        apiErrorMessage(
          err,
          "This password reset link is invalid, already used, or expired.",
        ),
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  if (isComplete) {
    return (
      <div className="space-y-6">
        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-emerald-50 text-emerald-700 border border-emerald-200/80">
          <CheckCircle2 size={22} aria-hidden="true" />
        </div>
        <div className="space-y-2">
          <h1 className="font-display text-[1.9rem] sm:text-[2.15rem] font-medium tracking-[-0.04em] leading-[1.06] text-[#1D1D1F]">
            Password updated
          </h1>
          <p className="text-sm leading-[1.6] text-[#6E6E73]">
            Your password has been reset and all previous sessions have been
            signed out. Sign in with your new password to continue.
          </p>
        </div>
        <Link
          href="/login"
          className="inline-flex min-h-12 w-full items-center justify-center gap-2 rounded-full bg-[#1D1D1F] px-6 text-sm font-medium text-white shadow-xs transition-all duration-200 toko-ease hover:bg-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] focus-visible:ring-offset-2"
        >
          <span>Continue to sign in</span>
          <ArrowRight size={15} aria-hidden="true" />
        </Link>
      </div>
    );
  }

  if (!token) {
    return (
      <div className="space-y-6">
        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-amber-50 text-amber-700 border border-amber-200/80">
          <AlertTriangle size={22} aria-hidden="true" />
        </div>
        <div className="space-y-2">
          <h1 className="font-display text-[1.9rem] sm:text-[2.15rem] font-medium tracking-[-0.04em] leading-[1.06] text-[#1D1D1F]">
            Reset link incomplete
          </h1>
          <p className="text-sm leading-[1.6] text-[#6E6E73]">
            This page requires a valid password reset token from your reset
            link. Request a fresh link if yours was truncated or expired.
          </p>
        </div>
        <div className="flex flex-col sm:flex-row gap-3">
          <Link
            href="/forgot-password"
            className="inline-flex min-h-12 flex-1 items-center justify-center gap-2 rounded-full bg-[#1D1D1F] px-6 text-sm font-medium text-white shadow-xs transition-all duration-200 toko-ease hover:bg-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] focus-visible:ring-offset-2"
          >
            <span>Request a new link</span>
            <ArrowRight size={15} aria-hidden="true" />
          </Link>
          <Link
            href="/login"
            className="inline-flex min-h-12 items-center justify-center gap-1.5 rounded-full border border-black/[0.12] bg-white px-5 text-sm font-medium text-[#1D1D1F] hover:bg-[#F5F5F7] transition-colors"
          >
            <ArrowLeft size={14} aria-hidden="true" />
            Sign in
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="space-y-2">
        <p className="inline-flex items-center gap-1.5 text-xs font-medium text-[#1B38A6]">
          <span
            aria-hidden="true"
            className="h-1.5 w-1.5 rounded-full bg-[#1B38A6]"
          />
          Account Recovery
        </p>
        <h1 className="font-display text-[1.95rem] sm:text-[2.2rem] font-medium tracking-[-0.04em] leading-[1.04] text-[#1D1D1F]">
          Choose a new password
        </h1>
        <p className="text-sm leading-[1.6] text-[#6E6E73]">
          Set a strong new password for your TokoAI account. This link can only
          be used once.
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
          <div className="space-y-1">
            <p>{errorMessage}</p>
            <Link
              href="/forgot-password"
              className="inline-block text-xs font-medium underline underline-offset-2 hover:text-rose-950"
            >
              Request a new reset link
            </Link>
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit} className="mt-7 space-y-5">
        <div className="space-y-2">
          <label
            htmlFor="reset-new-password"
            className="flex items-center gap-1.5 text-xs font-medium text-[#1D1D1F]"
          >
            <Lock size={14} aria-hidden="true" className="text-[#6E6E73]" />
            New Password
          </label>
          <div className="relative">
            <input
              id="reset-new-password"
              name="new_password"
              type={showNewPassword ? "text" : "password"}
              placeholder="Create a strong password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              required
              autoComplete="new-password"
              className="flex h-12 w-full rounded-2xl border border-black/[0.10] bg-[#F5F5F7]/75 pl-4 pr-12 text-sm text-[#1D1D1F] placeholder:text-[#86868B] caret-[#1D1D1F] transition-colors duration-150 focus-visible:bg-white focus-visible:border-[#1D1D1F] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]/15 disabled:cursor-not-allowed disabled:opacity-50"
            />
            <button
              type="button"
              onClick={() => setShowNewPassword((v) => !v)}
              aria-label={showNewPassword ? "Hide password" : "Show password"}
              className="absolute right-1 top-1/2 -translate-y-1/2 inline-flex min-h-11 min-w-11 items-center justify-center rounded-xl text-[#6E6E73] hover:text-[#1D1D1F] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]"
            >
              {showNewPassword ? (
                <EyeOff size={16} aria-hidden="true" />
              ) : (
                <Eye size={16} aria-hidden="true" />
              )}
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 rounded-2xl border border-black/[0.06] bg-[#F5F5F7]/70 px-3.5 py-3 text-xs">
            {criteria.map((item) => (
              <span
                key={item.label}
                className={`flex items-center gap-1.5 transition-colors ${
                  item.met ? "font-medium text-[#00897B]" : "text-[#6E6E73]"
                }`}
              >
                <CheckCircle2
                  size={13}
                  aria-hidden="true"
                  className={item.met ? "text-[#00897B]" : "text-black/20"}
                />
                {item.label}
              </span>
            ))}
          </div>
          {!isAllowedChars && (
            <p className="text-xs text-rose-600">
              Use only letters, numbers, and symbols from @$!%*#?&.
            </p>
          )}
        </div>

        <div className="space-y-2">
          <label
            htmlFor="reset-confirm-password"
            className="flex items-center gap-1.5 text-xs font-medium text-[#1D1D1F]"
          >
            <Lock size={14} aria-hidden="true" className="text-[#6E6E73]" />
            Confirm New Password
          </label>
          <div className="relative">
            <input
              id="reset-confirm-password"
              name="confirm_password"
              type={showConfirmPassword ? "text" : "password"}
              placeholder="Re-enter your new password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              required
              autoComplete="new-password"
              className="flex h-12 w-full rounded-2xl border border-black/[0.10] bg-[#F5F5F7]/75 pl-4 pr-12 text-sm text-[#1D1D1F] placeholder:text-[#86868B] caret-[#1D1D1F] transition-colors duration-150 focus-visible:bg-white focus-visible:border-[#1D1D1F] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]/15 disabled:cursor-not-allowed disabled:opacity-50"
            />
            <button
              type="button"
              onClick={() => setShowConfirmPassword((v) => !v)}
              aria-label={
                showConfirmPassword
                  ? "Hide confirm password"
                  : "Show confirm password"
              }
              className="absolute right-1 top-1/2 -translate-y-1/2 inline-flex min-h-11 min-w-11 items-center justify-center rounded-xl text-[#6E6E73] hover:text-[#1D1D1F] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]"
            >
              {showConfirmPassword ? (
                <EyeOff size={16} aria-hidden="true" />
              ) : (
                <Eye size={16} aria-hidden="true" />
              )}
            </button>
          </div>
          {confirmPassword.length > 0 && !passwordsMatch && (
            <p className="text-xs text-rose-600">Passwords do not match.</p>
          )}
        </div>

        <button
          type="submit"
          disabled={isSubmitting || !isValidPassword || !passwordsMatch}
          className="mt-2 inline-flex min-h-12 w-full items-center justify-center gap-2 rounded-full bg-[#1D1D1F] px-6 text-sm font-medium text-white shadow-xs transition-all duration-200 toko-ease hover:bg-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-45"
        >
          <span>{isSubmitting ? "Updating password..." : "Reset password"}</span>
          <ArrowRight size={15} aria-hidden="true" />
        </button>
      </form>

      <div className="mt-8 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2 border-t border-black/[0.08] pt-4 text-xs text-[#6E6E73]">
          <span className="inline-flex items-center gap-1.5">
            <ShieldCheck
              size={13}
              aria-hidden="true"
              className="text-[#00897B]"
            />
            All active sessions will be signed out after reset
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
    </div>
  );
}

export default function ResetPasswordPage() {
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
          <Suspense
            fallback={
              <div className="py-10 text-center text-sm text-[#6E6E73]">
                Loading password reset...
              </div>
            }
          >
            <ResetPasswordContent />
          </Suspense>
        </section>
      </main>
    </div>
  );
}
