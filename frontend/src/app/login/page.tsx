"use client";
import { apiErrorMessage } from "@/lib/errors";

import { useState, useSyncExternalStore } from "react";

import Link from "next/link";
import { ArrowRight, Sparkles, Lock, Mail, Eye, EyeOff, Shield } from "lucide-react";
import { Button, Input } from "@/components/ui/design-system";
import api from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { useToast } from "@/context/ToastContext";

function subscribeLocation(listener: () => void) {
  window.addEventListener('popstate', listener);
  return () => window.removeEventListener('popstate', listener);
}
const readLocalLogout = () => new URLSearchParams(window.location.search).get('logout') === 'local';
const serverLocalLogout = () => false;

export default function LoginPage() {
  const localLogout = useSyncExternalStore(subscribeLocation, readLocalLogout, serverLocalLogout);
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
    <div className="min-h-screen bg-[#1B38A6] text-[#0F172A] flex flex-col items-center justify-center p-4 selection:bg-[#1B38A6]/20 selection:text-[#1B38A6] font-sans relative overflow-hidden">
      
      {/* Background Decorative Rings matching Rubick Design */}
      <div className="pointer-events-none absolute -top-40 -left-40 w-96 h-96 rounded-full bg-white/5 blur-3xl" />
      <div className="pointer-events-none absolute -bottom-40 -right-40 w-96 h-96 rounded-full bg-blue-400/10 blur-3xl" />

      <div className="w-full max-w-md relative z-10 space-y-6">
        
        {/* Brand Header */}
        <div className="text-center space-y-2">
          <Link href="/" className="inline-flex items-center gap-2.5 mb-2 group">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-white text-[#1B38A6] shadow-lg group-hover:scale-105 transition-transform">
              <Sparkles size={20} className="fill-[#1B38A6]/20" />
            </div>
            <div className="flex items-center gap-1.5">
              <span className="font-extrabold text-2xl tracking-tight text-white">TokoAI</span>
              <span className="text-[10px] bg-white/20 text-white px-2 py-0.5 rounded-full font-bold backdrop-blur-xs">
                KH
              </span>
            </div>
          </Link>
          <h1 className="text-2xl font-black tracking-tight text-white">Merchant Cockpit</h1>
          <p className="text-xs text-blue-100/80 max-w-xs mx-auto">
            Sign in to manage your shop, catalog and conversations. Live integrations remain disabled.
          </p>
        </div>

        {/* Login Form Card */}
        <div className="p-7 md:p-8 bg-white border border-slate-200/80 rounded-3xl shadow-[0_16px_40px_-8px_rgba(0,0,0,0.25)] space-y-5">
          {localLogout && <p role="alert" className="text-sm text-slate-700">Signed out on this device. Server session revocation failed. Sign in and sign out again when the service is available to revoke your other sessions.</p>}
          <form onSubmit={handleLogin} className="space-y-4">
            
            <div className="space-y-1.5">
              <label className="text-xs font-bold text-slate-700 flex items-center gap-1.5">
                <Mail size={13} className="text-[#1B38A6]" /> Seller Email Address
              </label>
              <Input 
                type="email" 
                placeholder="seller@shop.com" 
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required autoComplete="username"
                className="text-xs md:text-sm bg-slate-50 border-slate-200 focus:bg-white rounded-xl h-11"
              />
            </div>
            
            <div className="space-y-1.5">
              <div className="flex justify-between items-center">
                <label className="text-xs font-bold text-slate-700 flex items-center gap-1.5">
                  <Lock size={13} className="text-[#1B38A6]" /> Password
                </label>
              </div>
              <div className="relative">
                <Input 
                  type={showPassword ? "text" : "password"} 
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required 
                  className="text-xs md:text-sm bg-slate-50 border-slate-200 focus:bg-white rounded-xl pr-10 h-11"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  className="absolute right-3 top-3 text-slate-400 hover:text-slate-600 transition-colors"
                >
                  {showPassword ? <EyeOff size={15} /> : <Eye size={15} />}
                </button>
              </div>
            </div>

            <Button 
              type="submit" 
              variant="brand" 
              className="w-full h-11 text-xs font-bold tracking-wide mt-2 shadow-sm rounded-xl"
              disabled={isLoading}
            >
              {isLoading ? "Authenticating..." : "Sign In to Cockpit"} <ArrowRight size={14} className="ml-1" />
            </Button>
          </form>

          {/* Trust Footnote */}
          <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-400">
            <span className="flex items-center gap-1">
              <Shield size={13} className="text-slate-500" /> Bank verification disabled
            </span>
            <span>Development preview</span>
          </div>
        </div>

        {/* Footer Link */}
        <p className="text-center text-xs text-blue-100 font-medium">
          New TikTok retailer in Cambodia?{" "}
          <Link href="/register" className="text-white hover:underline font-bold ml-1">
            Create an account
          </Link>
        </p>

      </div>
    </div>
  );
}
