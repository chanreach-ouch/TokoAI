"use client";
import { apiErrorMessage } from "@/lib/errors";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMerchantQuery } from "@/lib/merchant-query";
import { MerchantState } from "@/components/MerchantState";
import { CheckCircle2, ToggleLeft, ToggleRight, Sparkles, CreditCard, Shield, Users, RefreshCw, Lock, Mail } from "lucide-react";
import { Button, Card, Input, Badge } from "@/components/ui/design-system";
import api, { setBrowserSession } from "@/lib/api";
import { useToast } from "@/context/ToastContext";
import { useAuth } from "@/context/AuthContext";

const PASSWORD_REGEX = /^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$/;

interface AccountProfile {
  id: string;
  email: string;
  email_verified?: boolean;
  subscription_tier?: string;
  subscription_expires_at?: string | null;
}

interface ProfileQueryState {
  data: AccountProfile | null;
  loading: boolean;
  error: string;
  refresh: () => void;
}

interface VerifyEmailRequestResponse {
  status: string;
  delivery_status?: "sent" | "disabled" | "failed" | string;
  detail?: string;
}

interface Settings {
  bot_tone: string; ai_trust_mode: string; ai_enabled: boolean;
  ai_token_usage: number; ai_message_limit: number; subscription_tier: string;
  ai_preferences?: AIPreferences;
}
interface StaffMember {
  id: string;
  email: string;
  is_active: boolean;
  created_at?: string | null;
}
interface StaffQueryState {
  data: StaffMember[] | null;
  loading: boolean;
  error: string;
  refresh: () => void;
}
interface AIPreferences {
  preferred_language: 'auto' | 'km' | 'en';
  greeting: 'once' | 'off';
  recommendation_policy: 'relevant' | 'budget_only' | 'off';
  bulk_handoff_quantity: number;
  business_information: string;
  shipping_policy_reference: string;
  payment_policy_reference: string;
  assistant_name: string;
  opening_hours: string;
  return_policy_reference: string;
}
const defaultPreferences: AIPreferences = {
  preferred_language: 'auto', greeting: 'once', recommendation_policy: 'relevant',
  bulk_handoff_quantity: 10, business_information: '', shipping_policy_reference: '', payment_policy_reference: '',
  assistant_name: '', opening_hours: '', return_policy_reference: '',
};
export default function SettingsPage() {
  const query = useMerchantQuery<Settings>('/seller/settings', true);
  const staffQuery = useMerchantQuery<StaffMember[]>('/auth/staff', true, true);
  const profileQuery = useMerchantQuery<AccountProfile>('/auth/me', false, true);
  const { token } = useAuth();
  return query.data ? (
    <SettingsForm
      key={`${token}:${JSON.stringify(query.data)}`}
      settings={query.data}
      refresh={query.refresh}
      staffQuery={staffQuery}
      profileQuery={profileQuery}
    />
  ) : <MerchantState {...query}/>;
}
function SettingsForm({
  settings,
  refresh,
  staffQuery,
  profileQuery,
}: {
  settings: Settings;
  refresh: () => void;
  staffQuery: StaffQueryState;
  profileQuery: ProfileQueryState;
}) {
  const { user } = useAuth();
  const router = useRouter();
  const [tone, setTone] = useState(settings.bot_tone);
  const [aiTrustMode, setAiTrustMode] = useState(settings.ai_trust_mode);
  const [isActive, setIsActive] = useState(settings.ai_enabled);
  const [isSaving, setIsSaving] = useState(false);
  const [preferences, setPreferences] = useState<AIPreferences>({ ...defaultPreferences, ...settings.ai_preferences });
  const usage = settings.ai_token_usage, limit = settings.ai_message_limit, tier = settings.subscription_tier;

  // Staff state
  const [staffEmail, setStaffEmail] = useState("");
  const [staffPassword, setStaffPassword] = useState("");
  const [isInviting, setIsInviting] = useState(false);
  const [togglingStaffId, setTogglingStaffId] = useState<string | null>(null);

  // Account security state
  const [isRequestingVerify, setIsRequestingVerify] = useState(false);
  const [verifyFeedback, setVerifyFeedback] = useState<{ tone: "success" | "warning" | "error"; text: string } | null>(null);
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmNewPassword, setConfirmNewPassword] = useState("");
  const [isChangingPassword, setIsChangingPassword] = useState(false);

  const emailVerified = Boolean(profileQuery.data?.email_verified);
  const accountEmail = profileQuery.data?.email || user?.email || "";

  const toast = useToast();
  const handleSave = async () => {
    setIsSaving(true);
    try {
      await api.post('/seller/settings', {
        bot_tone: tone,
        ai_trust_mode: aiTrustMode,
        ai_enabled: isActive,
        ai_preferences: preferences,
      });
      toast.success("AI safeguards and tone saved.");
      refresh();
    } catch(e: unknown) {
      toast.error(apiErrorMessage(e, "Settings were not saved. Review your entries and try again."));
    } finally {
      setIsSaving(false);
    }
  };

  const handleInviteStaff = async () => {
    if (!staffEmail) {
      toast.warning("Please provide a valid staff email address.");
      return;
    }
    if (!PASSWORD_REGEX.test(staffPassword)) {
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
      staffQuery.refresh();
    } catch (e: unknown) {
      toast.error(apiErrorMessage(e, "Failed to invite staff agent."));
    } finally {
      setIsInviting(false);
    }
  };

  const handleToggleStaff = async (staff: StaffMember) => {
    setTogglingStaffId(staff.id);
    try {
      const res = await api.post(`/auth/staff/${staff.id}/toggle-active`);
      toast.success(
        res.data?.message ||
          (staff.is_active
            ? `Staff account ${staff.email} suspended.`
            : `Staff account ${staff.email} reactivated.`)
      );
      staffQuery.refresh();
    } catch (e: unknown) {
      toast.error(apiErrorMessage(e, "Failed to update staff account status."));
    } finally {
      setTogglingStaffId(null);
    }
  };

  const handleRequestEmailVerification = async () => {
    setIsRequestingVerify(true);
    setVerifyFeedback(null);
    try {
      const { data } = await api.post<VerifyEmailRequestResponse>('/auth/verify-email/request');
      if (data.status === 'already_verified') {
        setVerifyFeedback({ tone: 'success', text: 'Your email address is already verified.' });
        toast.success('Your email address is already verified.');
        profileQuery.refresh();
      } else if (data.delivery_status === 'sent') {
        const message = 'Verification email sent. Open the link within 24 hours to confirm your address.';
        setVerifyFeedback({ tone: 'success', text: message });
        toast.success(message);
      } else if (data.delivery_status === 'disabled') {
        const message =
          data.detail ||
          'Email delivery is disabled in this environment (configure EMAIL_PROVIDER=resend or smtp).';
        setVerifyFeedback({ tone: 'warning', text: message });
        toast.warning('Email delivery is disabled in this environment.');
      } else {
        const message = data.detail || 'Verification email could not be delivered right now. Please try again later.';
        setVerifyFeedback({ tone: 'error', text: message });
        toast.error(message);
      }
    } catch (e: unknown) {
      const message = apiErrorMessage(e, 'Could not request a verification email.');
      setVerifyFeedback({ tone: 'error', text: message });
      toast.error(message);
    } finally {
      setIsRequestingVerify(false);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!currentPassword) {
      toast.warning('Please enter your current password.');
      return;
    }
    if (!PASSWORD_REGEX.test(newPassword)) {
      toast.warning('New password must be 8+ chars and include 1 letter, 1 number, and 1 special character (@$!%*#?&).');
      return;
    }
    if (newPassword === currentPassword) {
      toast.warning('New password must be different from your current password.');
      return;
    }
    if (newPassword !== confirmNewPassword) {
      toast.warning('New password and confirmation do not match.');
      return;
    }

    setIsChangingPassword(true);
    try {
      await api.post('/auth/change-password', {
        current_password: currentPassword,
        new_password: newPassword,
      });
      setCurrentPassword('');
      setNewPassword('');
      setConfirmNewPassword('');
      toast.success('Password updated. All active sessions have been signed out — please sign in again.');
      // Server already revoked token_version and cleared the session cookie; clear client state cleanly.
      setBrowserSession('', '');
      window.dispatchEvent(new Event('tokoai-session-invalid'));
      try {
        localStorage.setItem('tokoai_session_epoch', crypto.randomUUID());
      } catch {}
      router.replace('/login');
    } catch (err: unknown) {
      toast.error(apiErrorMessage(err, 'Could not change password. Check your current password and try again.'));
    } finally {
      setIsChangingPassword(false);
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
          
        </div>
        <p className="text-xs md:text-sm text-slate-500 mt-1">
          Manage saved Khmer tone, AI processing policy and staff accounts. Live delivery and bank verification remain disabled.
        </p>
      </div>

      {/* Subscription & Billing */}
      <div className="space-y-3">
        <h2 className="text-sm font-semibold text-slate-600 flex items-center gap-2">
          <CreditCard size={14} className="text-[#1B38A6]" /> Plan and usage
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
            <p className="text-xs text-slate-500">Reserved AI work units, including product and persona requests. This is not a provider token count or bill.</p>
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
          <Link
            href="/dashboard/billing"
            className="inline-flex min-h-11 items-center justify-center gap-1.5 rounded-xl bg-[#1B38A6] hover:bg-[#142C85] text-white shadow-xs font-semibold text-xs h-9 px-4 py-2 shrink-0 transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1B38A6]/30"
          >
            Manage plan &amp; billing
          </Link>
        </Card>
      </div>

      {/* AI Bot Tone */}
      <div className="space-y-3 pt-6 border-t border-slate-200/80">
        <h2 className="text-sm font-semibold text-slate-600 flex items-center gap-2">
          <Sparkles size={14} className="text-[#1B38A6]" /> Conversation style
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          {[
            { id: 'Friendly', label: 'Friendly (រួសរាយ)', desc: 'Warm, sisterly/brotherly, uses បាទ/ចាស៎ & gentle emojis' },
            { id: 'Professional', label: 'Professional (គួរសម)', desc: 'Clear and concise, with a courteous tone.' },
            { id: 'Aggressive Sales', label: 'Sales focused (ជំរុញ)', desc: 'Sales-focused tone; stock and fulfillment checks still apply' }
          ].map(t => {
            const isSelected = tone.toLowerCase() === t.id.toLowerCase();
            return (
              <Card 
                key={t.id} 
                role="radio" aria-checked={isSelected} tabIndex={0}
                onKeyDown={event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); setTone(t.id); } }}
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
          <h2 className="text-sm font-semibold text-slate-600 flex items-center gap-2">
            <Shield size={14} className="text-emerald-700" /> How your assistant works
          </h2>
          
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
                role="radio" aria-checked={isSelected} tabIndex={0}
                onKeyDown={event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); setAiTrustMode(mode.id); } }}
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

      <section className="space-y-4 border-t border-slate-200/80 pt-6" aria-labelledby="ai-preferences-heading">
        <div>
          <h2 id="ai-preferences-heading" className="text-sm font-bold text-slate-900">Conversation preferences</h2>
          <p className="mt-1 text-xs leading-relaxed text-slate-500">Changes apply after Save. Security checks and verified product facts always take priority.</p>
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          <label className="space-y-1 text-xs font-semibold text-slate-700">Assistant name
            <Input aria-label="Assistant name" maxLength={64} value={preferences.assistant_name} onChange={e => setPreferences(p => ({ ...p, assistant_name: e.target.value }))} placeholder="Optional name used in greetings"/>
          </label>
          <label className="space-y-1 text-xs font-semibold text-slate-700">Opening hours
            <Input aria-label="Opening hours" maxLength={300} value={preferences.opening_hours} onChange={e => setPreferences(p => ({ ...p, opening_hours: e.target.value }))} placeholder="Your actual hours and closed days"/>
          </label>
          <label className="space-y-1 text-xs font-semibold text-slate-700">Response language
            <select aria-label="Response language" value={preferences.preferred_language} onChange={e => setPreferences(p => ({ ...p, preferred_language: e.target.value as AIPreferences['preferred_language'] }))} className="block w-full rounded-xl border border-slate-200 bg-white p-3 text-sm">
              <option value="auto">Match the customer</option><option value="km">Khmer</option><option value="en">English</option>
            </select>
          </label>
          <label className="space-y-1 text-xs font-semibold text-slate-700">Greeting
            <select aria-label="Greeting" value={preferences.greeting} onChange={e => setPreferences(p => ({ ...p, greeting: e.target.value as AIPreferences['greeting'] }))} className="block w-full rounded-xl border border-slate-200 bg-white p-3 text-sm">
              <option value="once">Once per conversation</option><option value="off">Skip greetings</option>
            </select>
          </label>
          <label className="space-y-1 text-xs font-semibold text-slate-700">Product suggestions
            <select aria-label="Product suggestions" value={preferences.recommendation_policy} onChange={e => setPreferences(p => ({ ...p, recommendation_policy: e.target.value as AIPreferences['recommendation_policy'] }))} className="block w-full rounded-xl border border-slate-200 bg-white p-3 text-sm">
              <option value="relevant">Relevant available options</option><option value="budget_only">Only after a USD budget</option><option value="off">No extra suggestions</option>
            </select>
          </label>
          <label className="space-y-1 text-xs font-semibold text-slate-700">Ask staff for quantities of
            <Input aria-label="Bulk handoff quantity" type="number" min={2} max={100} value={preferences.bulk_handoff_quantity} onChange={e => setPreferences(p => ({ ...p, bulk_handoff_quantity: Number(e.target.value) }))}/>
          </label>
        </div>
        {([
          ['business_information', 'Business information', 1000],
          ['shipping_policy_reference', 'Shipping policy reference', 500],
          ['payment_policy_reference', 'Payment policy reference', 500],
          ['return_policy_reference', 'Return and exchange policy', 500],
        ] as const).map(([field, label, maxLength]) => (
          <label key={field} className="block space-y-1 text-xs font-semibold text-slate-700">{label}
            <textarea aria-label={label} maxLength={maxLength} rows={3} value={preferences[field]} onChange={e => setPreferences(p => ({ ...p, [field]: e.target.value }))} className="block w-full rounded-xl border border-slate-200 bg-white p-3 text-sm font-khmer leading-relaxed"/>
          </label>
        ))}
        <p className="text-xs leading-relaxed text-slate-500">References provide context for staff and the planner. They do not verify payment or authorize delivery promises. Catalog prices use USD; KHR questions ask for a USD budget.</p>
      </section>

      {/* Staff Management */}
      <div className="space-y-3 pt-6 border-t border-slate-200/80">
        <div className="flex items-center justify-between gap-2">
          <h2 className="text-sm font-semibold text-slate-600 flex items-center gap-2">
            <Users size={14} className="text-[#1B38A6]" /> Staff Agent Access
          </h2>
          {staffQuery.data && (
            <span className="text-xs text-slate-500 tabular-nums">
              {staffQuery.data.length} {staffQuery.data.length === 1 ? "member" : "members"}
            </span>
          )}
        </div>
        <p className="text-xs text-slate-500">
          Create a staff account for your shop. Staff may handle inbox, CRM and orders; owner settings remain restricted. No invitation email is sent.
        </p>
        
        <Card className="p-4 bg-white border border-slate-200/80 rounded-2xl shadow-sm space-y-4">
          <div className="flex flex-col sm:flex-row gap-2.5">
            <Input 
              aria-label="Staff email"
              placeholder="Staff Email (e.g. staff@shop.com)" 
              value={staffEmail}
              onChange={(e) => setStaffEmail(e.target.value)}
              className="flex-1 text-xs"
            />
            <Input 
              aria-label="Staff account password"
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

          <div className="border-t border-slate-100 pt-3">
            {staffQuery.loading && !staffQuery.data ? (
              <div role="status" className="flex items-center gap-2 py-3 text-xs text-slate-500">
                <RefreshCw size={14} className="animate-spin text-[#1B38A6]" />
                Loading shop staff accounts...
              </div>
            ) : staffQuery.error ? (
              <div role="alert" className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-rose-200/80 bg-rose-50/60 px-3.5 py-2.5 text-xs text-rose-700">
                <span>{staffQuery.error}</span>
                <Button variant="secondary" type="button" className="h-8 min-h-8 text-xs px-3" onClick={staffQuery.refresh}>
                  Retry
                </Button>
              </div>
            ) : !staffQuery.data || staffQuery.data.length === 0 ? (
              <p className="py-2 text-xs text-slate-500">
                No staff accounts are assigned to this shop yet.
              </p>
            ) : (
              <ul className="divide-y divide-slate-100" aria-label="Shop staff accounts">
                {staffQuery.data.map((staff) => {
                  const isUpdating = togglingStaffId === staff.id;
                  return (
                    <li
                      key={staff.id}
                      className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 py-2.5 first:pt-0 last:pb-0"
                    >
                      <div className="min-w-0">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="truncate text-xs font-semibold text-[#0F172A]">
                            {staff.email}
                          </span>
                          <Badge
                            variant={staff.is_active ? "success" : "destructive"}
                            className="text-[10px]"
                          >
                            {staff.is_active ? "Active" : "Suspended"}
                          </Badge>
                        </div>
                        {staff.created_at && (
                          <p className="text-[11px] text-slate-500 mt-0.5">
                            Added {new Date(staff.created_at).toLocaleDateString()}
                          </p>
                        )}
                      </div>
                      <Button
                        type="button"
                        variant={staff.is_active ? "destructive" : "secondary"}
                        className="h-8 min-h-8 text-xs px-3 shrink-0"
                        disabled={isUpdating}
                        onClick={() => handleToggleStaff(staff)}
                      >
                        {isUpdating
                          ? "Updating..."
                          : staff.is_active
                            ? "Suspend"
                            : "Reactivate"}
                      </Button>
                    </li>
                  );
                })}
              </ul>
            )}
          </div>
        </Card>
      </div>

      {/* Account Security */}
      <div className="space-y-3 pt-6 border-t border-slate-200/80">
        <h2 className="text-sm font-semibold text-slate-600 flex items-center gap-2">
          <Lock size={14} className="text-[#1B38A6]" /> Account Security
        </h2>
        <Card className="bg-white border border-slate-200/80 rounded-2xl shadow-sm divide-y divide-slate-100">
          {/* Email Verification */}
          <div className="p-5 space-y-3">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="space-y-1 min-w-0">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="inline-flex items-center gap-1.5 text-sm font-bold text-[#0F172A]">
                    <Mail size={14} className="text-slate-500" aria-hidden="true" />
                    Email verification
                  </span>
                  {profileQuery.loading && !profileQuery.data ? (
                    <Badge variant="neutral" className="text-[10px]">Checking...</Badge>
                  ) : (
                    <Badge
                      variant={emailVerified ? "success" : "warning"}
                      className="text-[10px]"
                    >
                      {emailVerified ? "Verified" : "Unverified"}
                    </Badge>
                  )}
                </div>
                <p className="text-xs text-slate-500 truncate">
                  {accountEmail || "Signed-in account email"}
                  {emailVerified
                    ? " — confirmed for account recovery and notifications."
                    : " — verify your address to keep account recovery up to date."}
                </p>
              </div>
              {!emailVerified && (
                <Button
                  type="button"
                  variant="secondary"
                  className="text-xs h-9 px-4 shrink-0"
                  disabled={isRequestingVerify}
                  onClick={handleRequestEmailVerification}
                >
                  {isRequestingVerify ? "Sending..." : "Send verification email"}
                </Button>
              )}
            </div>

            {verifyFeedback && (
              <p
                role={verifyFeedback.tone === "error" ? "alert" : "status"}
                className={`rounded-xl border px-3.5 py-2.5 text-xs leading-relaxed ${
                  verifyFeedback.tone === "success"
                    ? "border-emerald-200/80 bg-emerald-50/70 text-emerald-800"
                    : verifyFeedback.tone === "warning"
                      ? "border-amber-200/90 bg-amber-50/80 text-amber-900"
                      : "border-rose-200/80 bg-rose-50/70 text-rose-800"
                }`}
              >
                {verifyFeedback.text}
              </p>
            )}
          </div>

          {/* Change Password */}
          <form onSubmit={handleChangePassword} className="p-5 space-y-4">
            <div>
              <h3 className="text-sm font-bold text-[#0F172A]">Change password</h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Updating your password immediately revokes all active sessions and returns you to sign in.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <label className="space-y-1 text-xs font-semibold text-slate-700">
                Current password
                <Input
                  type="password"
                  autoComplete="current-password"
                  placeholder="Current password"
                  value={currentPassword}
                  onChange={(e) => setCurrentPassword(e.target.value)}
                  required
                  className="text-xs"
                />
              </label>
              <label className="space-y-1 text-xs font-semibold text-slate-700">
                New password
                <Input
                  type="password"
                  autoComplete="new-password"
                  placeholder="8+ chars, 1 number, 1 symbol"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  required
                  className="text-xs"
                />
              </label>
              <label className="space-y-1 text-xs font-semibold text-slate-700">
                Confirm new password
                <Input
                  type="password"
                  autoComplete="new-password"
                  placeholder="Re-enter new password"
                  value={confirmNewPassword}
                  onChange={(e) => setConfirmNewPassword(e.target.value)}
                  required
                  className="text-xs"
                />
              </label>
            </div>

            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <p className="text-[11px] text-slate-500">
                Must be 8+ characters with at least 1 letter, 1 number, and 1 special character (@$!%*#?&).
              </p>
              <Button
                type="submit"
                variant="dark"
                className="text-xs h-9 px-4 shrink-0"
                disabled={isChangingPassword}
              >
                {isChangingPassword ? "Updating..." : "Update password"}
              </Button>
            </div>
          </form>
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
