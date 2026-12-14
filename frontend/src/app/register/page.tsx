"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import {
  ArrowRight,
  CheckCircle2,
  Eye,
  EyeOff,
  Lock,
  Mail,
  ShieldCheck,
} from "lucide-react";
import { TokoLogo } from "@/components/landing/TokoLogo";
import { apiErrorMessage } from "@/lib/errors";
import { useAuth } from "@/context/AuthContext";
import api from "@/lib/api";
import { useToast } from "@/context/ToastContext";

const SAFEGUARDS = [
  {
    number: "01",
    title: "Natural Khmer across all 4 apps",
    detail:
      "Add your products and prices once for Facebook, TikTok, Instagram & Telegram chats.",
  },
  {
    number: "02",
    title: "Clean Bakong KHQR — you confirm bank receipt",
    detail:
      "TokoAI prepares exact order totals while you check real money in your bank app.",
  },
  {
    number: "03",
    title: "1-tap pause & team control",
    detail:
      "Let staff handle chats and packing while you keep control of prices, payments, and COD.",
  },
] as const;

export default function RegisterPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const router = useRouter();
  const toast = useToast();
  const { login } = useAuth();

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    try {
      // 1. Register seller
      await api.post("/auth/register", { email, password });

      // 2. Auto-login to obtain session token
      await api.post("/auth/browser-login", { email, password });
      await login("/onboarding");

      toast.success("Account created successfully! Welcome to TokoAI.");
      // 3. Forward to Onboarding Wizard for setup
      router.push("/onboarding");
    } catch (err: unknown) {
      toast.error(
        apiErrorMessage(err, "Registration failed. Please try again."),
      );
    } finally {
      setIsLoading(false);
    }
  };

  const hasLength = password.length >= 8;
  const hasLetter = /[A-Za-z]/.test(password);
  const hasNumber = /\d/.test(password);
  const hasSpecial = /[@$!%*#?&]/.test(password);
  const isValidPassword = hasLength && hasLetter && hasNumber && hasSpecial;

  const criteria = [
    { met: hasLength, label: "8+ Characters" },
    { met: hasLetter, label: "At least 1 letter" },
    { met: hasNumber, label: "At least 1 number" },
    { met: hasSpecial, label: "Special symbol (@$!%*#?&)" },
  ] as const;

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
            href="/login"
            className="toko-link-line inline-flex min-h-11 items-center px-2 text-xs sm:text-[13px] font-medium text-[#1D1D1F] hover:text-black transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] rounded-full"
          >
            Sign in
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
                Start with your real{" "}
                <span className="text-[#5EEAD4]">(products)</span>.
              </h2>

              <p className="mt-4 text-sm leading-[1.6] text-[#A1A1AA]">
                Create your shop workspace in minutes, add your items once, and
                test your Khmer sales helper before live channels open.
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
              One shop per owner. Live channel messaging for Facebook, TikTok,
              Instagram &amp; Telegram and automatic bank updates stay paused
              during Early Access.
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
                  New Shop Workspace
                </p>
                <h1 className="font-display text-[1.95rem] sm:text-[2.25rem] font-medium tracking-[-0.04em] leading-[1.04] text-[#1D1D1F]">
                  Create your shop account
                </h1>
                <p className="text-sm leading-[1.6] text-[#6E6E73]">
                  Add your products and test your Khmer sales helper. Live
                  channel messaging opens step-by-step during Early Access.
                </p>
              </div>

              <form onSubmit={handleRegister} className="mt-7 space-y-5">
                <div className="space-y-2">
                  <label
                    htmlFor="register-email"
                    className="flex items-center gap-1.5 text-xs font-medium text-[#1D1D1F]"
                  >
                    <Mail
                      size={14}
                      aria-hidden="true"
                      className="text-[#6E6E73]"
                    />
                    Store Email Address
                  </label>
                  <input
                    id="register-email"
                    name="email"
                    type="email"
                    placeholder="store@domain.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                    autoComplete="email"
                    className="flex h-12 w-full rounded-2xl border border-black/[0.10] bg-[#F5F5F7]/75 px-4 text-sm text-[#1D1D1F] placeholder:text-[#86868B] caret-[#1D1D1F] transition-colors duration-150 focus-visible:bg-white focus-visible:border-[#1D1D1F] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]/15 disabled:cursor-not-allowed disabled:opacity-50"
                  />
                </div>

                <div className="space-y-2">
                  <label
                    htmlFor="register-password"
                    className="flex items-center gap-1.5 text-xs font-medium text-[#1D1D1F]"
                  >
                    <Lock
                      size={14}
                      aria-hidden="true"
                      className="text-[#6E6E73]"
                    />
                    Password
                  </label>
                  <div className="relative">
                    <input
                      id="register-password"
                      name="password"
                      type={showPassword ? "text" : "password"}
                      placeholder="Create a strong password"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      required
                      autoComplete="new-password"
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

                  {/* Password criteria indicators */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 rounded-2xl border border-black/[0.06] bg-[#F5F5F7]/70 px-3.5 py-3 text-xs">
                    {criteria.map((item) => (
                      <span
                        key={item.label}
                        className={`flex items-center gap-1.5 transition-colors ${
                          item.met
                            ? "font-medium text-[#00897B]"
                            : "text-[#6E6E73]"
                        }`}
                      >
                        <CheckCircle2
                          size={13}
                          aria-hidden="true"
                          className={
                            item.met ? "text-[#00897B]" : "text-black/20"
                          }
                        />
                        {item.label}
                      </span>
                    ))}
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={isLoading || !isValidPassword}
                  className="mt-2 inline-flex min-h-12 w-full items-center justify-center gap-2 rounded-full bg-[#1D1D1F] px-6 text-sm font-medium text-white shadow-xs transition-all duration-200 toko-ease hover:bg-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-45"
                >
                  <span>
                    {isLoading ? "Creating your shop..." : "Create free account"}
                  </span>
                  <ArrowRight size={15} aria-hidden="true" />
                </button>
              </form>
            </div>

            <div className="mt-8 space-y-4">
              {/* Honest Early Access Footnote */}
              <div className="flex flex-wrap items-center justify-between gap-2 border-t border-black/[0.08] pt-4 text-xs text-[#6E6E73]">
                <span className="inline-flex items-center gap-1.5">
                  <ShieldCheck
                    size={13}
                    aria-hidden="true"
                    className="text-[#00897B]"
                  />
                  Message limits shown after sign-in
                </span>
                <span className="text-[#86868B]">No credit card required</span>
              </div>

              <p className="text-center text-xs sm:text-[13px] text-[#6E6E73]">
                Already have a shop on TokoAI?{" "}
                <Link
                  href="/login"
                  className="toko-link-line ml-1 font-medium text-[#1D1D1F] hover:text-black"
                >
                  Sign in
                </Link>
              </p>
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}
