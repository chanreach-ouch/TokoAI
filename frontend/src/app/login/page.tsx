"use client";

import { useState, useSyncExternalStore } from "react";
import Link from "next/link";
import { ArrowRight, Eye, EyeOff, Lock, Mail, Shield } from "lucide-react";
import { TokoLogo } from "@/components/landing/TokoLogo";
import { apiErrorMessage } from "@/lib/errors";
import api from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { useToast } from "@/context/ToastContext";

function subscribeLocation(listener: () => void) {
  window.addEventListener("popstate", listener);
  return () => window.removeEventListener("popstate", listener);
}
const readLocalLogout = () =>
  new URLSearchParams(window.location.search).get("logout") === "local";
const serverLocalLogout = () => false;

const SAFEGUARDS = [
  {
    number: "01",
    title: "Natural Khmer across all 4 apps",
    detail:
      "Answers “tlai ponman?” on Facebook, TikTok, Instagram & Telegram using your real prices and stock.",
  },
  {
    number: "02",
    title: "Clean Bakong KHQR — you confirm bank receipt",
    detail:
      "Prepares exact order totals while you check real money in your bank app before packing.",
  },
  {
    number: "03",
    title: "1-tap pause to reply yourself",
    detail:
      "Jump into any buyer chat anytime for VIP customers, delivery details, or COD.",
  },
] as const;

export default function LoginPage() {
  const localLogout = useSyncExternalStore(
    subscribeLocation,
    readLocalLogout,
    serverLocalLogout,
  );
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const { login } = useAuth();
  const toast = useToast();

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    try {
      await api.post("/auth/browser-login", { email, password });
      await login();
      toast.success("Welcome back to TokoAI!");
    } catch (err: unknown) {
      toast.error(apiErrorMessage(err, "Invalid email or password"));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#F5F5F7] text-[#1D1D1F] flex flex-col selection:bg-[#00897B]/15 selection:text-[#1D1D1F] font-sans">
      {/* Floating Translucent Pill Top Bar */}
      <header className="sticky top-4 z-20 mx-auto w-full max-w-5xl px-4">
        <div className="flex h-14 items-center justify-between rounded-full border border-black/[0.08] bg-white/80 px-4 sm:px-5 backdrop-blur-md shadow-[0_8px_28px_-14px_rgba(0,0,0,0.12)]">
          <Link
            href="/"
            className="inline-flex min-h-11 items-center rounded-full px-1 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]"
          >
            <TokoLogo size="sm" theme="light" />
          </Link>

          <Link
            href="/register"
            className="toko-link-line inline-flex min-h-11 items-center px-2 text-xs sm:text-[13px] font-medium text-[#1D1D1F] hover:text-black transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] rounded-full"
          >
            Create an account
          </Link>
        </div>
      </header>

      {/* Main Split Editorial Layout */}
      <main className="mx-auto flex w-full max-w-5xl flex-1 items-center px-4 py-8 sm:py-12 lg:py-14">
        <div className="grid w-full grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-7 items-stretch">
          {/* Desktop Editorial Obsidian Panel */}
          <aside className="hidden lg:flex lg:col-span-5 flex-col justify-between rounded-[28px] border border-black/20 bg-[#0A0A0C] p-8 xl:p-9 text-[#F5F5F7] shadow-[0_24px_60px_-24px_rgba(0,0,0,0.38)]">
            <div>
              <p className="inline-flex items-center gap-2 rounded-full border border-white/[0.12] bg-white/[0.05] px-3 py-1 text-[11px] font-medium text-[#A1A1AA]">
                <span
                  aria-hidden="true"
                  className="h-1.5 w-1.5 rounded-full bg-[#5EEAD4]"
                />
                Early Access
              </p>

              <h2 className="mt-6 font-display text-[2.25rem] xl:text-[2.55rem] font-medium tracking-[-0.04em] leading-[1.02] text-[#F5F5F7]">
                All your shop chats, under your{" "}
                <span className="text-[#5EEAD4]">(control)</span>.
              </h2>

              <p className="mt-4 text-sm leading-[1.6] text-[#A1A1AA]">
                Manage products, Khmer replies, staff handoffs, and orders for
                Facebook, TikTok, Instagram &amp; Telegram from one calm inbox.
              </p>

              <ol className="mt-8 border-t border-white/[0.10]">
                {SAFEGUARDS.map((item) => (
                  <li
                    key={item.number}
                    className="border-b border-white/[0.10] py-4"
                  >
                    <div className="flex items-baseline gap-3">
                      <span className="font-display text-xs font-medium tabular-nums text-[#5EEAD4]">
                        {item.number}
                      </span>
                      <div className="min-w-0">
                        <p className="text-[13px] font-medium text-[#F5F5F7]">
                          {item.title}
                        </p>
                        <p className="mt-1 text-xs leading-[1.55] text-[#A1A1AA]">
                          {item.detail}
                        </p>
                      </div>
                    </div>
                  </li>
                ))}
              </ol>
            </div>

            <p className="mt-6 text-[11px] leading-[1.5] text-[#86868B]">
              Early Access — live channel messaging across Facebook, TikTok,
              Instagram &amp; Telegram, automatic bank updates, and courier
              bookings open step-by-step for approved shops.
            </p>
          </aside>

          {/* Floating Pure-White Auth Card */}
          <section className="lg:col-span-7 flex flex-col justify-between rounded-[28px] border border-black/[0.08] bg-white p-6 sm:p-9 lg:p-10 shadow-[0_24px_60px_-24px_rgba(0,0,0,0.12)]">
            <div>
              <div className="space-y-2">
                <p className="inline-flex items-center gap-1.5 text-xs font-medium text-[#00897B]">
                  <span
                    aria-hidden="true"
                    className="h-1.5 w-1.5 rounded-full bg-[#00897B]"
                  />
                  Shop Workspace
                </p>
                <h1 className="font-display text-[1.95rem] sm:text-[2.25rem] font-medium tracking-[-0.04em] leading-[1.04] text-[#1D1D1F]">
                  Sign in to your shop
                </h1>
                <p className="text-sm leading-[1.6] text-[#6E6E73]">
                  Open your shop inbox, products, and orders. Live social
                  messaging and bank updates stay paused during Early Access.
                </p>
              </div>

              {localLogout && (
                <p
                  role="alert"
                  className="mt-5 rounded-2xl border border-amber-200/90 bg-amber-50/80 px-4 py-3 text-sm leading-[1.55] text-amber-950"
                >
                  Signed out on this device. Server session revocation failed.
                  Sign in and sign out again when the service is available to
                  revoke your other sessions.
                </p>
              )}

              <form onSubmit={handleLogin} className="mt-7 space-y-5">
                <div className="space-y-2">
                  <label
                    htmlFor="login-email"
                    className="flex items-center gap-1.5 text-xs font-medium text-[#1D1D1F]"
                  >
                    <Mail
                      size={14}
                      aria-hidden="true"
                      className="text-[#6E6E73]"
                    />
                    Seller Email Address
                  </label>
                  <input
                    id="login-email"
                    name="email"
                    type="email"
                    placeholder="seller@shop.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                    autoComplete="username"
                    className="flex h-12 w-full rounded-2xl border border-black/[0.10] bg-[#F5F5F7]/75 px-4 text-sm text-[#1D1D1F] placeholder:text-[#86868B] caret-[#1D1D1F] transition-colors duration-150 focus-visible:bg-white focus-visible:border-[#1D1D1F] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]/15 disabled:cursor-not-allowed disabled:opacity-50"
                  />
                </div>

                <div className="space-y-2">
                  <div className="flex items-center justify-between gap-2">
                    <label
                      htmlFor="login-password"
                      className="flex items-center gap-1.5 text-xs font-medium text-[#1D1D1F]"
                    >
                      <Lock
                        size={14}
                        aria-hidden="true"
                        className="text-[#6E6E73]"
                      />
                      Password
                    </label>
                    <Link
                      href="/forgot-password"
                      className="toko-link-line text-xs font-medium text-[#6E6E73] hover:text-[#1D1D1F] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] rounded"
                    >
                      Forgot password?
                    </Link>
                  </div>
                  <div className="relative">
                    <input
                      id="login-password"
                      name="password"
                      type={showPassword ? "text" : "password"}
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      required
                      autoComplete="current-password"
                      className="flex h-12 w-full rounded-2xl border border-black/[0.10] bg-[#F5F5F7]/75 pl-4 pr-12 text-sm text-[#1D1D1F] placeholder:text-[#86868B] caret-[#1D1D1F] transition-colors duration-150 focus-visible:bg-white focus-visible:border-[#1D1D1F] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]/15 disabled:cursor-not-allowed disabled:opacity-50"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      aria-label={
                        showPassword ? "Hide password" : "Show password"
                      }
                      className="absolute right-1 top-1/2 -translate-y-1/2 inline-flex min-h-11 min-w-11 items-center justify-center rounded-xl text-[#6E6E73] hover:text-[#1D1D1F] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]"
                    >
                      {showPassword ? (
                        <EyeOff size={16} aria-hidden="true" />
                      ) : (
                        <Eye size={16} aria-hidden="true" />
                      )}
                    </button>
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={isLoading}
                  className="mt-2 inline-flex min-h-12 w-full items-center justify-center gap-2 rounded-full bg-[#1D1D1F] px-6 text-sm font-medium text-white shadow-xs transition-all duration-200 toko-ease hover:bg-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-45"
                >
                  <span>
                    {isLoading ? "Signing in..." : "Sign in to your shop"}
                  </span>
                  <ArrowRight size={15} aria-hidden="true" />
                </button>
              </form>
            </div>

            <div className="mt-8 space-y-4">
              {/* Honest Early Access Footnote */}
              <div className="flex flex-wrap items-center justify-between gap-2 border-t border-black/[0.08] pt-4 text-xs text-[#6E6E73]">
                <span className="inline-flex items-center gap-1.5">
                  <Shield
                    size={13}
                    aria-hidden="true"
                    className="text-[#00897B]"
                  />
                  You always confirm bank payments yourself
                </span>
                <span className="text-[#86868B]">Early Access</span>
              </div>

              <p className="text-center text-xs sm:text-[13px] text-[#6E6E73]">
                New shop in Cambodia?{" "}
                <Link
                  href="/register"
                  className="toko-link-line ml-1 font-medium text-[#1D1D1F] hover:text-black"
                >
                  Create an account
                </Link>
              </p>
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}
