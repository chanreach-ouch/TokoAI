"use client";
import { apiErrorMessage } from "@/lib/errors";

import { useState } from "react";
import { useMerchantQuery } from "@/lib/merchant-query";
import { MerchantState } from "@/components/MerchantState";
import { CheckCircle2, ToggleLeft, ToggleRight, Sparkles, CreditCard, Shield, Users } from "lucide-react";
import { Button, Card, Input, Badge } from "@/components/ui/design-system";
import api from "@/lib/api";
import { useToast } from "@/context/ToastContext";
import { useAuth } from "@/context/AuthContext";

interface Settings {
  bot_tone: string; ai_trust_mode: string; ai_enabled: boolean;
  ai_token_usage: number; ai_message_limit: number; subscription_tier: string;
}
export default function SettingsPage() {
  const query = useMerchantQuery<Settings>('/seller/settings', true);
  const { token } = useAuth();
  return query.data ? <SettingsForm key={`${token}:${JSON.stringify(query.data)}`} settings={query.data} refresh={query.refresh}/> : <MerchantState {...query}/>;
}
function SettingsForm({ settings, refresh }: { settings: Settings; refresh: () => void }) {
  const { user } = useAuth();
  const [tone, setTone] = useState(settings.bot_tone);
  const [aiTrustMode, setAiTrustMode] = useState(settings.ai_trust_mode);
  const [isActive, setIsActive] = useState(settings.ai_enabled);
  const [isSaving, setIsSaving] = useState(false);
  const usage = settings.ai_token_usage, limit = settings.ai_message_limit, tier = settings.subscription_tier;

  // Staff state
  const [staffEmail, setStaffEmail] = useState("");
  const [staffPassword, setStaffPassword] = useState("");
  const [isInviting, setIsInviting] = useState(false);

  const toast = useToast();
  const handleSave = async () => {
    setIsSaving(true);
    try {
      await api.post('/seller/settings', {
        bot_tone: tone,
        ai_trust_mode: aiTrustMode,
        ai_enabled: isActive
      });
      toast.success("AI safeguards and tone saved.");
      refresh();
    } catch(e) {
      console.error(e);
      toast.error("Failed to update settings");
    } finally {
      setIsSaving(false);
    }
  };

  const handleInviteStaff = async () => {
    if (!staffEmail) {
      toast.warning("Please provide a valid staff email address.");
      return;
    }
    const passwordRegex = /^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$/;
    if (!passwordRegex.test(staffPassword)) {
      toast.warning("Password must be 8+ chars and include 1 letter, 1 number, and 1 special character (@$!%*#?&).");
      return;
    }

    setIsInviting(true);
    try {
      await api.post('/auth/invite', { 
        email: staffEmail, 
        password: staffPassword, 
        shop_id: user?.shop_id || undefined
      });
      toast.success(`Staff agent ${staffEmail} account created. Share access securely.`);
      setStaffEmail("");
      setStaffPassword("");
    } catch (e: unknown) {
      toast.error(apiErrorMessage(e, "Failed to invite staff agent."));
    } finally {
      setIsInviting(false);
    }
  };

  return (
    <div className="max-w-3xl space-y-8 animate-in fade-in duration-500 pb-12">
      
      {/* Header */}
      <div className="pb-4 border-b border-slate-200/80">
        <div className="flex items-center gap-2">
          <h1 className="text-2xl font-extrabold tracking-tight text-[#0F172A]">
            Shop Settings & AI Safeguards
          </h1>
          <Badge variant="brand" className="text-[10px]">Autopilot Controls</Badge>
        </div>
        <p className="text-xs md:text-sm text-slate-500 mt-1">
          Manage saved Khmer tone, AI processing policy and staff accounts. Live delivery and bank verification remain disabled.
        </p>
      </div>

      {/* Subscription & Billing */}
      <div className="space-y-3">
        <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500 flex items-center gap-2">
          <CreditCard size={14} className="text-[#1B38A6]" /> Subscription & Quota
        </h2>
        <Card className="p-6 border border-slate-200/80 bg-white shadow-sm rounded-3xl flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="space-y-1.5">
            <div className="flex items-center gap-2">
              <h3 className="text-sm font-bold text-[#0F172A]">{tier} Merchant Tier</h3>
              <Badge variant="brand" className="text-[9px]">Recorded plan</Badge>
            </div>
            <p className="text-xs text-slate-500">
              AI message quota used: <span className={usage >= limit ? "text-rose-600 font-bold" : "text-[#0F172A] font-extrabold tabular-nums"}>{usage}</span> / {limit}
            </p>
            {/* Progress bar */}
            <div className="w-48 h-1.5 bg-slate-100 rounded-full overflow-hidden mt-1.5">
              <div 
                className="h-full bg-[#1B38A6] rounded-full transition-all duration-500" 
                style={{ width: `${Math.min(100, limit > 0 ? (usage / limit) * 100 : 0)}%` }}
              />
            </div>
            {usage >= limit && (
              <p className="text-[10px] text-rose-600 font-bold uppercase tracking-wider mt-1">
                Quota reached. New AI generation is blocked.
              </p>
            )}
          </div>
          <Button variant="primary" disabled title="Self-service billing is not available" className="text-xs h-9 px-4 shrink-0">
            Self-service billing unavailable
          </Button>
        </Card>
      </div>

      {/* AI Bot Tone */}
      <div className="space-y-3 pt-6 border-t border-slate-200/80">
        <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500 flex items-center gap-2">
          <Sparkles size={14} className="text-[#1B38A6]" /> Spoken Khmer Tone (ភាសានិយាយ)
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          {[
            { id: 'Friendly', label: 'Friendly (រួសរាយ)', desc: 'Warm, sisterly/brotherly, uses បាទ/ចាស៎ & gentle emojis' },
            { id: 'Professional', label: 'Professional (គួរសម)', desc: 'Direct, crisp, high-trust corporate retail standard' },
            { id: 'Aggressive Sales', label: 'Fast Closer (ជំរុញ)', desc: 'Sales-focused tone; stock and fulfillment checks still apply' }
          ].map(t => {
            const isSelected = tone.toLowerCase() === t.id.toLowerCase();
            return (
              <Card 
                key={t.id} 
                className={`p-4 cursor-pointer transition-all rounded-2xl ${
                  isSelected 
                    ? 'border-2 border-[#1B38A6] bg-blue-50/50 shadow-sm' 
                    : 'border border-slate-200/80 bg-white hover:border-slate-300'
                }`}
                onClick={() => setTone(t.id)}
              >
                <div className="flex items-center justify-between mb-1.5">
                  <span className={`text-xs font-bold ${isSelected ? 'text-[#1B38A6]' : 'text-slate-800'}`}>{t.label}</span>
                  {isSelected && <CheckCircle2 size={16} className="text-[#1B38A6]" />}
                </div>
                <p className="text-[11px] text-slate-500 leading-normal">{t.desc}</p>
              </Card>
            );
          })}
        </div>
      </div>

      <div className="flex items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-4">
        <div><h2 className="text-sm font-bold">AI processing</h2><p className="text-xs text-slate-600">Changes apply after Save. Pausing does not suspend your account.</p></div>
        <button type="button" aria-label="Enable AI processing" aria-pressed={isActive} onClick={() => setIsActive(value => !value)} className="rounded-lg p-2 focus-visible:ring-2 focus-visible:ring-blue-600">
          {isActive ? <ToggleRight size={32}/> : <ToggleLeft size={32}/>}
        </button>
      </div>
      {/* AI Trust Engine */}
      <div className="space-y-3 pt-6 border-t border-slate-200/80">
        <div className="flex items-center justify-between">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500 flex items-center gap-2">
            <Shield size={14} className="text-emerald-700" /> AI Trust Engine Safeguards
          </h2>
          <Badge variant="success" className="text-[9px]">TokoAI Proprietary</Badge>
        </div>
        <p className="text-xs text-slate-500">Select the policy for new AI processing. Human takeover, stock checks and payment safeguards always apply.</p>
        
        <div className="grid gap-3">
          {[
            { id: 'CAUTIOUS', title: 'Cautious (Draft Only)', desc: 'Text drafts only. No automatic buyer sends or sales tools.' },
            { id: 'BALANCED', title: 'Balanced Autonomy (Recommended)', desc: 'Only an exact current stored FAQ answer is eligible for automatic sending. Other responses are drafts; sales tools are blocked.' },
            { id: 'AUTOPILOT', title: 'Autopilot (Validated Sales Tools)', desc: 'Validated sales tools may reserve stock and create orders. No payment verification or carrier booking. Live sending remains disabled.' }
          ].map(mode => {
            const isSelected = aiTrustMode === mode.id;
            return (
              <Card 
                key={mode.id} 
                className={`p-4 cursor-pointer transition-all flex items-center justify-between rounded-2xl ${
                  isSelected 
                    ? 'border-2 border-emerald-600 bg-emerald-50/40 shadow-sm' 
                    : 'border border-slate-200/80 bg-white hover:border-slate-300'
                }`}
                onClick={() => setAiTrustMode(mode.id)}
              >
                <div className="pr-4">
                  <span className={`text-xs font-bold ${isSelected ? 'text-emerald-800' : 'text-slate-800'}`}>{mode.title}</span>
                  <p className="text-[11px] text-slate-500 mt-0.5">{mode.desc}</p>
                </div>
                {isSelected && <CheckCircle2 size={18} className="text-emerald-600 shrink-0" />}
              </Card>
            );
          })}
        </div>
      </div>

      <p className="text-xs leading-relaxed text-slate-600">Orders and receipts use USD. Any KHR display uses an illustrative 4,100 KHR per USD estimate, not a verified live exchange rate. Currency preferences are not configurable.</p>

      {/* Staff Management */}
      <div className="space-y-3 pt-6 border-t border-slate-200/80">
        <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500 flex items-center gap-2">
          <Users size={14} className="text-[#1B38A6]" /> Staff Agent Access
        </h2>
        <p className="text-xs text-slate-500">
          Create a staff account for your shop. Staff may handle inbox, CRM and orders; owner settings remain restricted. No invitation email is sent.
        </p>
        
        <Card className="p-4 bg-white border border-slate-200/80 rounded-2xl shadow-sm space-y-3">
          <div className="flex flex-col sm:flex-row gap-2.5">
            <Input 
              placeholder="Staff Email (e.g. staff@shop.com)" 
              value={staffEmail}
              onChange={(e) => setStaffEmail(e.target.value)}
              className="flex-1 text-xs"
            />
            <Input 
              type="password"
              placeholder="Staff account password"
              value={staffPassword}
              onChange={(e) => setStaffPassword(e.target.value)}
              className="flex-1 text-xs"
            />
            <Button 
              variant="primary" 
              className="text-xs h-10 px-4 shrink-0 shadow-sm" 
              onClick={handleInviteStaff}
              disabled={isInviting}
            >
              {isInviting ? "Creating..." : "Create staff account"}
            </Button>
          </div>
        </Card>
      </div>

      {/* Save Button */}
      <div className="pt-4">
        <Button
          onClick={handleSave}
          variant="primary"
          className="w-full h-11 text-sm font-bold"
          disabled={isSaving}
        >
          {isSaving ? "Saving..." : "Save settings"}
        </Button>
      </div>

    </div>
  );
}
