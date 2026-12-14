"use client";

import { useState } from "react";
import {
  AlertTriangle,
  Building2,
  CalendarClock,
  Check,
  CheckCircle2,
  Copy,
  CreditCard,
  FileText,
  QrCode,
  RefreshCw,
  XCircle,
} from "lucide-react";
import { Badge, Button, Card, Input, Textarea } from "@/components/ui/design-system";
import { MerchantState } from "@/components/MerchantState";
import { useToast } from "@/context/ToastContext";
import api from "@/lib/api";
import { apiErrorMessage } from "@/lib/errors";
import { useMerchantQuery } from "@/lib/merchant-query";

type PlanTier = "FREE" | "STARTER" | "PRO" | "ENTERPRISE";
type PaidTier = "STARTER" | "PRO" | "ENTERPRISE";
type BillingDuration = 1 | 3 | 12;
type InvoiceStatus = "PENDING_PAYMENT" | "SUBMITTED" | "PAID" | "REJECTED" | "CANCELLED";

interface PlanItem {
  tier: PlanTier;
  name: string;
  monthly_usd: number;
  ai_message_limit: number;
  description: string;
  features: string[];
}

interface CurrentSubscription {
  subscription_tier: string;
  ai_token_usage: number;
  ai_message_limit: number;
  subscription_expires_at: string | null;
}

interface BillingPlansResponse {
  plans: PlanItem[];
  bakong_khqr_configured: boolean;
  stripe_configured: boolean;
  billing_account_name: string;
  billing_bakong_id?: string | null;
  current_subscription: CurrentSubscription;
}

interface SubscriptionInvoice {
  id: string;
  invoice_number: string;
  target_tier: PaidTier;
  target_message_limit: number;
  amount_usd: number;
  currency: string;
  billing_months: number;
  payment_method: "BAKONG_KHQR" | "STRIPE";
  status: InvoiceStatus;
  khqr_payload: string | null;
  bank_name: string | null;
  payment_reference: string | null;
  merchant_note: string | null;
  stripe_checkout_session_id: string | null;
  rejection_reason: string | null;
  paid_at: string | null;
  created_at: string | null;
}

interface CreateInvoiceResponse {
  invoice: SubscriptionInvoice;
  checkout_url: string | null;
}

const BILLING_DURATIONS: readonly BillingDuration[] = [1, 3, 12];
const PAYMENT_REF_REGEX = /^[A-Za-z0-9][A-Za-z0-9._:/-]*$/;

function formatUsd(amount: number): string {
  return `$${amount.toFixed(2)}`;
}

function formatDate(iso: string | null): string {
  if (!iso) return "Not scheduled";
  const parsed = new Date(iso);
  if (Number.isNaN(parsed.getTime())) return "Not scheduled";
  return parsed.toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

function statusBadgeMeta(status: InvoiceStatus): { variant: string; label: string } {
  switch (status) {
    case "PENDING_PAYMENT":
      return { variant: "warning", label: "PENDING_PAYMENT" };
    case "SUBMITTED":
      return { variant: "cyan", label: "SUBMITTED" };
    case "PAID":
      return { variant: "success", label: "PAID" };
    case "REJECTED":
      return { variant: "destructive", label: "REJECTED" };
    case "CANCELLED":
      return { variant: "neutral", label: "CANCELLED" };
  }
}

function isActionableInvoice(invoice: SubscriptionInvoice): boolean {
  return invoice.status === "PENDING_PAYMENT" || invoice.status === "REJECTED";
}

export default function BillingPage() {
  const plansQuery = useMerchantQuery<BillingPlansResponse>("/billing/plans", true, true);
  const invoicesQuery = useMerchantQuery<SubscriptionInvoice[]>("/billing/invoices", true, true);

  if (!plansQuery.data) {
    return <MerchantState {...plansQuery} />;
  }

  return (
    <BillingWorkspace
      plansData={plansQuery.data}
      invoices={invoicesQuery.data ?? []}
      invoicesLoading={invoicesQuery.loading}
      invoicesError={invoicesQuery.error}
      onRefreshAll={() => {
        plansQuery.refresh();
        invoicesQuery.refresh();
      }}
      onRefreshInvoices={invoicesQuery.refresh}
    />
  );
}

function BillingWorkspace({
  plansData,
  invoices,
  invoicesLoading,
  invoicesError,
  onRefreshAll,
  onRefreshInvoices,
}: {
  plansData: BillingPlansResponse;
  invoices: SubscriptionInvoice[];
  invoicesLoading: boolean;
  invoicesError: string;
  onRefreshAll: () => void;
  onRefreshInvoices: () => void;
}) {
  const toast = useToast();
  const [billingMonths, setBillingMonths] = useState<BillingDuration>(1);
  const [creatingKey, setCreatingKey] = useState<string | null>(null);
  const [selectedInvoiceId, setSelectedInvoiceId] = useState<string | null>(null);
  const [copiedInvoiceId, setCopiedInvoiceId] = useState<string | null>(null);

  const [bankName, setBankName] = useState("");
  const [paymentReference, setPaymentReference] = useState("");
  const [merchantNote, setMerchantNote] = useState("");
  const [isSubmittingPayment, setIsSubmittingPayment] = useState(false);
  const [cancellingId, setCancellingId] = useState<string | null>(null);

  const sub = plansData.current_subscription;
  const usage = sub.ai_token_usage ?? 0;
  const limit = Math.max(sub.ai_message_limit ?? 50, 1);
  const usagePercent = Math.min(100, Math.round((usage / limit) * 100));

  const actionableInvoices = invoices.filter(isActionableInvoice);
  const activeInvoice =
    (selectedInvoiceId
      ? actionableInvoices.find((inv) => inv.id === selectedInvoiceId) ?? null
      : null) ??
    actionableInvoices[0] ??
    null;

  const submittedCount = invoices.filter((inv) => inv.status === "SUBMITTED").length;

  const focusInvoiceForPayment = (inv: SubscriptionInvoice) => {
    setSelectedInvoiceId(inv.id);
    setBankName(inv.bank_name ?? "");
    setPaymentReference(inv.payment_reference ?? "");
    setMerchantNote(inv.merchant_note ?? "");
  };

  const handleCreateInvoice = async (
    targetTier: PaidTier,
    paymentMethod: "BAKONG_KHQR" | "STRIPE"
  ) => {
    const key = `${targetTier}:${paymentMethod}`;
    setCreatingKey(key);
    try {
      const { data } = await api.post<CreateInvoiceResponse>("/billing/invoices", {
        target_tier: targetTier,
        billing_months: billingMonths,
        payment_method: paymentMethod,
      });

      if (paymentMethod === "STRIPE" && data.checkout_url) {
        try {
          const parsed = new URL(data.checkout_url);
          if (parsed.protocol === "https:") {
            toast.success(`Invoice ${data.invoice.invoice_number} created. Redirecting to Stripe Checkout.`);
            window.location.assign(parsed.href);
            return;
          }
        } catch {
          // Fall through to refresh if URL is not valid HTTPS
        }
      }

      setSelectedInvoiceId(data.invoice.id);
      setBankName("");
      setPaymentReference("");
      setMerchantNote("");
      toast.success(
        `Invoice ${data.invoice.invoice_number} created for ${formatUsd(data.invoice.amount_usd)} USD.`
      );
      onRefreshAll();
    } catch (error: unknown) {
      toast.error(apiErrorMessage(error, "Could not create subscription invoice."));
    } finally {
      setCreatingKey(null);
    }
  };

  const handleCopyKhqr = async (invoice: SubscriptionInvoice) => {
    if (!invoice.khqr_payload) return;
    try {
      await navigator.clipboard.writeText(invoice.khqr_payload);
      setCopiedInvoiceId(invoice.id);
      toast.success("Bakong KHQR payload copied to clipboard.");
      setTimeout(() => {
        setCopiedInvoiceId((current) => (current === invoice.id ? null : current));
      }, 2500);
    } catch {
      toast.error("Clipboard copy is unavailable. Select and copy the payload manually.");
    }
  };

  const handleSubmitBankPayment = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!activeInvoice) return;

    const cleanBank = bankName.trim();
    const cleanRef = paymentReference.trim();
    const cleanNote = merchantNote.trim();

    if (!cleanBank) {
      toast.warning("Enter the bank or wallet name you transferred from.");
      return;
    }
    if (!cleanRef || !PAYMENT_REF_REGEX.test(cleanRef)) {
      toast.warning(
        "Payment reference must start with a letter or number and use only letters, numbers, or . _ : / -"
      );
      return;
    }

    setIsSubmittingPayment(true);
    try {
      await api.post(`/billing/invoices/${activeInvoice.id}/submit-payment`, {
        bank_name: cleanBank,
        payment_reference: cleanRef,
        merchant_note: cleanNote || null,
      });
      toast.success(
        `Transfer reference submitted for ${activeInvoice.invoice_number}. Waiting for TokoAI admin review.`
      );
      setBankName("");
      setPaymentReference("");
      setMerchantNote("");
      setSelectedInvoiceId(null);
      onRefreshAll();
    } catch (error: unknown) {
      toast.error(apiErrorMessage(error, "Could not submit bank payment reference."));
    } finally {
      setIsSubmittingPayment(false);
    }
  };

  const handleCancelInvoice = async (invoice: SubscriptionInvoice) => {
    setCancellingId(invoice.id);
    try {
      await api.post(`/billing/invoices/${invoice.id}/cancel`);
      toast.success(`Invoice ${invoice.invoice_number} cancelled.`);
      if (selectedInvoiceId === invoice.id) {
        setSelectedInvoiceId(null);
      }
      onRefreshAll();
    } catch (error: unknown) {
      toast.error(apiErrorMessage(error, "Could not cancel invoice."));
    } finally {
      setCancellingId(null);
    }
  };

  return (
    <div className="space-y-6 max-w-6xl pb-12">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between pb-4 border-b border-slate-200/80">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-[#0F172A] flex items-center gap-2">
            <CreditCard className="text-[#1B38A6]" size={24} />
            Subscription & Billing
          </h1>
          <p className="text-sm text-slate-600 mt-1 max-w-2xl">
            Manage your shop&apos;s AI work-unit quota, generate Bakong KHQR invoices, and track manual bank verification or Stripe checkout records.
          </p>
        </div>
        <Button
          type="button"
          variant="secondary"
          onClick={onRefreshAll}
          className="self-start sm:self-auto"
        >
          <RefreshCw size={14} />
          Refresh
        </Button>
      </div>

      {/* Current Subscription Summary */}
      <Card className="p-6 border border-[#E2E8F0] bg-white">
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:items-center">
          <div className="lg:col-span-4 space-y-2">
            <div className="text-xs font-medium text-slate-500">Current subscription</div>
            <div className="flex items-center gap-2.5 flex-wrap">
              <span className="text-2xl font-extrabold tracking-tight text-[#0F172A]">
                {sub.subscription_tier}
              </span>
              <Badge variant={sub.subscription_tier === "FREE" ? "neutral" : "brand"}>
                {sub.subscription_tier === "FREE" ? "Default tier" : "Active tier"}
              </Badge>
            </div>
            <div className="flex items-center gap-2 text-xs text-slate-600">
              <CalendarClock size={14} className="text-slate-400 shrink-0" />
              <span>
                {sub.subscription_expires_at
                  ? `Active through ${formatDate(sub.subscription_expires_at)}`
                  : "No paid expiry date set"}
              </span>
            </div>
          </div>

          <div className="lg:col-span-5 space-y-2 lg:border-l lg:border-slate-200 lg:pl-6">
            <div className="flex items-baseline justify-between gap-2 text-xs">
              <span className="font-medium text-slate-600">AI work-unit usage</span>
              <span className="font-bold tabular-nums text-[#0F172A]">
                {usage.toLocaleString()} / {limit.toLocaleString()} ({usagePercent}%)
              </span>
            </div>
            <div
              className="h-2.5 w-full rounded-full bg-slate-100 overflow-hidden"
              role="progressbar"
              aria-valuenow={usagePercent}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label="AI work-unit quota usage"
            >
              <div
                className={`h-full rounded-full transition-all duration-300 ${
                  usagePercent >= 90
                    ? "bg-rose-600"
                    : usagePercent >= 75
                      ? "bg-amber-500"
                      : "bg-[#1B38A6]"
                }`}
                style={{ width: `${usagePercent}%` }}
              />
            </div>
            <p className="text-xs text-slate-500">
              Approved upgrades immediately raise your quota and reset usage for the new billing term.
            </p>
          </div>

          <div className="lg:col-span-3 lg:border-l lg:border-slate-200 lg:pl-6 space-y-1.5">
            <div className="text-xs font-medium text-slate-500">Billing rails</div>
            <div className="flex flex-wrap gap-1.5">
              <Badge variant="bakong">
                {plansData.bakong_khqr_configured
                  ? "Bakong KHQR Ready"
                  : "Manual Bank Transfer"}
              </Badge>
              <Badge variant={plansData.stripe_configured ? "brand" : "neutral"}>
                {plansData.stripe_configured ? "Stripe Card Enabled" : "Stripe Unavailable"}
              </Badge>
            </div>
            {submittedCount > 0 && (
              <p className="text-xs font-medium text-[#1B38A6] pt-1">
                {submittedCount} invoice{submittedCount > 1 ? "s" : ""} awaiting admin verification
              </p>
            )}
          </div>
        </div>
      </Card>

      {/* Active Invoice Payment & Bank Reference Submission Panel */}
      {activeInvoice && (
        <Card className="overflow-hidden border border-[#1B38A6]/30 bg-white">
          <div className="px-6 py-4 bg-slate-50 border-b border-slate-200 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-center gap-2.5 flex-wrap">
              <QrCode size={18} className="text-[#00938C]" />
              <h2 className="text-base font-bold text-[#0F172A]">
                Complete payment for {activeInvoice.invoice_number}
              </h2>
              <Badge variant={statusBadgeMeta(activeInvoice.status).variant}>
                {statusBadgeMeta(activeInvoice.status).label}
              </Badge>
            </div>
            <div className="text-lg font-extrabold tabular-nums text-[#0F172A]">
              {formatUsd(activeInvoice.amount_usd)} USD
            </div>
          </div>

          <div className="p-6 space-y-5">
            {activeInvoice.status === "REJECTED" && activeInvoice.rejection_reason && (
              <div
                role="alert"
                className="flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-800"
              >
                <AlertTriangle size={16} className="shrink-0 mt-0.5 text-rose-600" />
                <div>
                  <div className="font-semibold">Previous submission was rejected</div>
                  <p className="mt-0.5 leading-relaxed">{activeInvoice.rejection_reason}</p>
                </div>
              </div>
            )}

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
              {/* Left: Payment Instructions & KHQR Payload */}
              <div className="lg:col-span-5 space-y-4">
                <div className="rounded-xl border border-slate-200 bg-slate-50/80 p-4 space-y-2.5 text-xs">
                  <div className="flex justify-between gap-2">
                    <span className="text-slate-500">Upgrade target</span>
                    <span className="font-semibold text-[#0F172A]">
                      {activeInvoice.target_tier} ({activeInvoice.target_message_limit.toLocaleString()} AI units/mo)
                    </span>
                  </div>
                  <div className="flex justify-between gap-2">
                    <span className="text-slate-500">Billing period</span>
                    <span className="font-semibold text-[#0F172A]">
                      {activeInvoice.billing_months}{" "}
                      {activeInvoice.billing_months === 1 ? "month" : "months"}
                    </span>
                  </div>
                  <div className="flex justify-between gap-2">
                    <span className="text-slate-500">Exact transfer amount</span>
                    <span className="font-bold tabular-nums text-[#0F172A]">
                      {formatUsd(activeInvoice.amount_usd)} USD
                    </span>
                  </div>
                  <div className="flex justify-between gap-2">
                    <span className="text-slate-500">Recipient account</span>
                    <span className="font-semibold text-[#0F172A]">
                      {plansData.billing_account_name}
                    </span>
                  </div>
                  {plansData.billing_bakong_id && (
                    <div className="flex justify-between gap-2">
                      <span className="text-slate-500">Bakong ID</span>
                      <span className="font-semibold text-[#00938C]">
                        {plansData.billing_bakong_id}
                      </span>
                    </div>
                  )}
                </div>

                {activeInvoice.payment_method === "BAKONG_KHQR" ? (
                  activeInvoice.khqr_payload ? (
                    <div className="rounded-xl border border-teal-200 bg-teal-50/40 p-4 space-y-2.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-semibold text-[#00938C]">
                          Bakong KHQR EMVCo Payload
                        </span>
                        <Button
                          type="button"
                          variant="teal"
                          className="h-8 min-h-8 px-3 text-xs"
                          onClick={() => handleCopyKhqr(activeInvoice)}
                        >
                          {copiedInvoiceId === activeInvoice.id ? (
                            <>
                              <Check size={13} />
                              Copied
                            </>
                          ) : (
                            <>
                              <Copy size={13} />
                              Copy Payload
                            </>
                          )}
                        </Button>
                      </div>
                      <pre className="text-[11px] leading-relaxed break-all whitespace-pre-wrap rounded-lg border border-teal-200/80 bg-white p-3 text-slate-700 select-all">
                        {activeInvoice.khqr_payload}
                      </pre>
                    </div>
                  ) : (
                    <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs text-slate-600 leading-relaxed">
                      <div className="font-semibold text-[#0F172A] flex items-center gap-1.5 mb-1">
                        <Building2 size={14} className="text-slate-500" />
                        Direct Bank Transfer
                      </div>
                      Automated Bakong KHQR payload generation is not configured yet. Transfer{" "}
                      <span className="font-semibold text-[#0F172A]">
                        {formatUsd(activeInvoice.amount_usd)} USD
                      </span>{" "}
                      to <span className="font-semibold">{plansData.billing_account_name}</span> and record your bank reference here.
                    </div>
                  )
                ) : (
                  <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs text-slate-600 leading-relaxed">
                    This invoice was created for Stripe card checkout. If you did not complete checkout on Stripe, cancel this invoice and start a new payment.
                  </div>
                )}
              </div>

              {/* Right: Submit Bank Reference Form */}
              <div className="lg:col-span-7">
                {activeInvoice.payment_method === "BAKONG_KHQR" ? (
                  <form onSubmit={handleSubmitBankPayment} className="space-y-4">
                    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                      <label className="block space-y-1 text-xs font-semibold text-slate-700">
                        Bank or wallet name
                        <Input
                          required
                          maxLength={80}
                          placeholder="e.g. ABA Bank, ACLEDA, Wing, Bakong"
                          value={bankName}
                          onChange={(e) => setBankName(e.target.value)}
                        />
                      </label>
                      <label className="block space-y-1 text-xs font-semibold text-slate-700">
                        Bank payment reference
                        <Input
                          required
                          maxLength={128}
                          placeholder="e.g. ABA-20261214-88412"
                          value={paymentReference}
                          onChange={(e) => setPaymentReference(e.target.value)}
                        />
                      </label>
                    </div>

                    <label className="block space-y-1 text-xs font-semibold text-slate-700">
                      Merchant note (optional)
                      <Textarea
                        className="min-h-[76px]"
                        maxLength={500}
                        placeholder="Optional sender account name or transfer time"
                        value={merchantNote}
                        onChange={(e) => setMerchantNote(e.target.value)}
                      />
                    </label>

                    <div className="rounded-xl border border-blue-200/80 bg-blue-50/70 px-4 py-3 text-xs text-slate-700 leading-relaxed">
                      Submitting a transfer reference notifies TokoAI admin for manual bank verification; plans activate once confirmed.
                    </div>

                    <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
                      {activeInvoice.status === "PENDING_PAYMENT" ? (
                        <Button
                          type="button"
                          variant="secondary"
                          disabled={cancellingId === activeInvoice.id || isSubmittingPayment}
                          onClick={() => handleCancelInvoice(activeInvoice)}
                        >
                          <XCircle size={14} />
                          {cancellingId === activeInvoice.id ? "Cancelling..." : "Cancel Invoice"}
                        </Button>
                      ) : (
                        <span />
                      )}
                      <Button
                        type="submit"
                        variant="primary"
                        disabled={isSubmittingPayment}
                      >
                        <CheckCircle2 size={14} />
                        {isSubmittingPayment
                          ? "Submitting Reference..."
                          : "Submit Bank Payment Reference"}
                      </Button>
                    </div>
                  </form>
                ) : (
                  <div className="flex items-center justify-end">
                    {activeInvoice.status === "PENDING_PAYMENT" && (
                      <Button
                        type="button"
                        variant="secondary"
                        disabled={cancellingId === activeInvoice.id}
                        onClick={() => handleCancelInvoice(activeInvoice)}
                      >
                        <XCircle size={14} />
                        {cancellingId === activeInvoice.id ? "Cancelling..." : "Cancel Invoice"}
                      </Button>
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>
        </Card>
      )}

      {/* Plan Selection */}
      <section className="space-y-4">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-lg font-bold text-[#0F172A]">Choose a plan</h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Select a billing period to calculate the exact USD invoice total.
            </p>
          </div>
          <div
            className="inline-flex rounded-xl border border-[#E2E8F0] bg-slate-50 p-1 self-start sm:self-auto"
            role="group"
            aria-label="Billing duration"
          >
            {BILLING_DURATIONS.map((months) => {
              const selected = billingMonths === months;
              return (
                <button
                  key={months}
                  type="button"
                  aria-pressed={selected}
                  onClick={() => setBillingMonths(months)}
                  className={`min-h-9 rounded-lg px-3.5 text-xs font-semibold transition-colors ${
                    selected
                      ? "bg-[#1B38A6] text-white shadow-xs"
                      : "text-slate-600 hover:text-[#0F172A]"
                  }`}
                >
                  {months === 1 ? "1 month" : `${months} months`}
                </button>
              );
            })}
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          {plansData.plans.map((plan) => {
            const isCurrent = sub.subscription_tier === plan.tier;
            const isPaid = plan.tier !== "FREE";
            const totalUsd = plan.monthly_usd * billingMonths;
            const bakongBusy = creatingKey === `${plan.tier}:BAKONG_KHQR`;
            const stripeBusy = creatingKey === `${plan.tier}:STRIPE`;

            return (
              <Card
                key={plan.tier}
                className={`p-5 flex flex-col justify-between gap-5 ${
                  isCurrent
                    ? "border-[#1B38A6] ring-1 ring-[#1B38A6]/20"
                    : "border-[#E2E8F0]"
                }`}
              >
                <div className="space-y-4">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h3 className="text-base font-bold text-[#0F172A]">{plan.name}</h3>
                      <p className="text-xs text-slate-500 mt-0.5 leading-relaxed">
                        {plan.description}
                      </p>
                    </div>
                    {isCurrent && <Badge variant="brand">Current</Badge>}
                  </div>

                  <div>
                    <div className="flex items-baseline gap-1">
                      <span className="text-2xl font-extrabold tabular-nums text-[#0F172A]">
                        {formatUsd(plan.monthly_usd)}
                      </span>
                      <span className="text-xs text-slate-500">/mo</span>
                    </div>
                    {isPaid && billingMonths > 1 && (
                      <div className="text-xs font-medium tabular-nums text-[#1B38A6] mt-0.5">
                        {formatUsd(totalUsd)} USD billed for {billingMonths} months
                      </div>
                    )}
                    <div className="mt-2 inline-flex items-center rounded-lg bg-slate-50 border border-slate-200/80 px-2.5 py-1 text-xs font-semibold tabular-nums text-[#0F172A]">
                      {plan.ai_message_limit.toLocaleString()} AI work units / mo
                    </div>
                  </div>

                  <ul className="space-y-2 text-xs text-slate-600">
                    {plan.features.map((feature) => (
                      <li key={feature} className="flex items-start gap-2">
                        <Check size={14} className="text-[#00938C] shrink-0 mt-0.5" />
                        <span>{feature}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="space-y-2 pt-2 border-t border-slate-100">
                  {isPaid ? (
                    <>
                      <Button
                        type="button"
                        variant="primary"
                        className="w-full text-xs"
                        disabled={creatingKey !== null}
                        onClick={() =>
                          handleCreateInvoice(plan.tier as PaidTier, "BAKONG_KHQR")
                        }
                      >
                        <QrCode size={14} />
                        {bakongBusy
                          ? "Creating Invoice..."
                          : "Pay via Bakong KHQR / Bank Transfer"}
                      </Button>

                      <Button
                        type="button"
                        variant="secondary"
                        className="w-full text-xs"
                        disabled={!plansData.stripe_configured || creatingKey !== null}
                        title={
                          plansData.stripe_configured
                            ? "Pay securely via Stripe Checkout"
                            : "Stripe card checkout is not configured yet. Use Bakong KHQR / bank transfer."
                        }
                        onClick={() =>
                          handleCreateInvoice(plan.tier as PaidTier, "STRIPE")
                        }
                      >
                        <CreditCard size={14} />
                        {stripeBusy
                          ? "Opening Stripe..."
                          : plansData.stripe_configured
                            ? "Pay by Card (Stripe)"
                            : "Pay by Card (Stripe unavailable)"}
                      </Button>
                    </>
                  ) : (
                    <div className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-center text-xs font-medium text-slate-600">
                      {isCurrent ? "Active default tier" : "Included baseline tier"}
                    </div>
                  )}
                </div>
              </Card>
            );
          })}
        </div>
      </section>

      {/* Invoice History Table */}
      <section className="space-y-3">
        <div className="flex items-center justify-between gap-2">
          <h2 className="text-lg font-bold text-[#0F172A] flex items-center gap-2">
            <FileText size={18} className="text-[#1B38A6]" />
            Invoice History
          </h2>
          {invoicesError && (
            <Button type="button" variant="secondary" className="h-8 min-h-8 text-xs" onClick={onRefreshInvoices}>
              Retry History
            </Button>
          )}
        </div>

        {invoicesError ? (
          <Card className="p-6 text-sm text-rose-700 bg-rose-50/40 border-rose-200">
            <p role="alert">{invoicesError}</p>
          </Card>
        ) : invoicesLoading && invoices.length === 0 ? (
          <Card className="p-10 text-center text-xs text-slate-500">
            <RefreshCw className="w-5 h-5 animate-spin mx-auto mb-2 text-[#1B38A6]" />
            Loading billing invoices...
          </Card>
        ) : invoices.length === 0 ? (
          <Card className="p-8 text-center text-sm text-slate-600">
            No subscription invoices yet. Select a paid plan above to generate a Bakong KHQR invoice.
          </Card>
        ) : (
          <Card className="overflow-hidden border border-[#E2E8F0] bg-white">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs whitespace-nowrap">
                <thead className="bg-slate-50 border-b border-slate-200/80 text-[11px] uppercase tracking-wider text-slate-500 font-bold">
                  <tr>
                    <th className="px-5 py-3.5">Invoice</th>
                    <th className="px-5 py-3.5">Plan & Term</th>
                    <th className="px-5 py-3.5">Method</th>
                    <th className="px-5 py-3.5">Amount</th>
                    <th className="px-5 py-3.5">Transfer Reference</th>
                    <th className="px-5 py-3.5">Status</th>
                    <th className="px-5 py-3.5 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-700">
                  {invoices.map((inv) => {
                    const badge = statusBadgeMeta(inv.status);
                    const actionable = isActionableInvoice(inv);
                    return (
                      <tr key={inv.id} className="hover:bg-slate-50/70 transition-colors">
                        <td className="px-5 py-3.5">
                          <div className="font-semibold text-[#0F172A]">{inv.invoice_number}</div>
                          <div className="text-[11px] text-slate-500">
                            {formatDate(inv.created_at)}
                          </div>
                        </td>
                        <td className="px-5 py-3.5">
                          <div className="font-semibold text-[#0F172A]">{inv.target_tier}</div>
                          <div className="text-[11px] text-slate-500">
                            {inv.billing_months} {inv.billing_months === 1 ? "month" : "months"} ({inv.target_message_limit.toLocaleString()} units/mo)
                          </div>
                        </td>
                        <td className="px-5 py-3.5">
                          <Badge variant={inv.payment_method === "BAKONG_KHQR" ? "bakong" : "brand"}>
                            {inv.payment_method === "BAKONG_KHQR" ? "Bakong KHQR" : "Stripe"}
                          </Badge>
                        </td>
                        <td className="px-5 py-3.5 font-bold tabular-nums text-[#0F172A]">
                          {formatUsd(inv.amount_usd)} {inv.currency}
                        </td>
                        <td className="px-5 py-3.5">
                          {inv.payment_reference ? (
                            <div>
                              <div className="font-medium text-[#0F172A]">
                                {inv.payment_reference}
                              </div>
                              <div className="text-[11px] text-slate-500">
                                {inv.bank_name || "Bank transfer"}
                              </div>
                            </div>
                          ) : inv.rejection_reason ? (
                            <span className="text-rose-700">{inv.rejection_reason}</span>
                          ) : (
                            <span className="text-slate-400">Not submitted</span>
                          )}
                        </td>
                        <td className="px-5 py-3.5">
                          <Badge variant={badge.variant}>{badge.label}</Badge>
                        </td>
                        <td className="px-5 py-3.5 text-right">
                          <div className="inline-flex items-center gap-2">
                            {actionable && inv.payment_method === "BAKONG_KHQR" && (
                              <Button
                                type="button"
                                variant="secondary"
                                className="h-7 min-h-7 px-2.5 text-[11px]"
                                onClick={() => focusInvoiceForPayment(inv)}
                              >
                                {inv.status === "REJECTED" ? "Resubmit Ref" : "Pay / Submit Ref"}
                              </Button>
                            )}
                            {inv.status === "PENDING_PAYMENT" && (
                              <Button
                                type="button"
                                variant="ghost"
                                className="h-7 min-h-7 px-2.5 text-[11px] text-rose-700 hover:bg-rose-50 hover:text-rose-800"
                                disabled={cancellingId === inv.id}
                                onClick={() => handleCancelInvoice(inv)}
                              >
                                {cancellingId === inv.id ? "Cancelling..." : "Cancel"}
                              </Button>
                            )}
                            {!actionable && inv.status !== "PENDING_PAYMENT" && (
                              <span className="text-[11px] text-slate-400">
                                {inv.paid_at ? `Paid ${formatDate(inv.paid_at)}` : "—"}
                              </span>
                            )}
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </Card>
        )}
      </section>
    </div>
  );
}
