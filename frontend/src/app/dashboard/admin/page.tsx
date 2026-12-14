"use client";
import type { SellerSummary } from "@/lib/types";
import { apiErrorMessage } from "@/lib/errors";

import { useState, useEffect, useCallback } from "react";
import {
  Shield,
  RefreshCw,
  Store,
  SlidersHorizontal,
  Receipt,
  CheckCircle2,
  XCircle,
} from "lucide-react";
import { Button, Card, Badge, Input, Modal, Textarea } from "@/components/ui/design-system";
import api from "@/lib/api";
import { useToast } from "@/context/ToastContext";
import { useAuth } from "@/context/AuthContext";
import { MerchantState } from "@/components/MerchantState";

const SUBSCRIPTION_TIERS = ["FREE", "STARTER", "PRO", "ENTERPRISE"] as const;
type SubscriptionTier = (typeof SUBSCRIPTION_TIERS)[number];

interface AdminSellerRecord extends SellerSummary {
  role?: "OWNER" | "AGENT" | string;
  created_at?: string | null;
  ai_token_usage?: number;
  ai_message_limit?: number;
  subscription_tier?: string;
  is_superadmin?: boolean;
  shop_id?: string | null;
  shop_name?: string | null;
  shop_is_active?: boolean | null;
}

type AdminInvoiceStatus = "PENDING_PAYMENT" | "SUBMITTED" | "PAID" | "REJECTED" | "CANCELLED";

interface AdminBillingInvoice {
  id: string;
  invoice_number: string;
  seller_id: string;
  seller_email?: string | null;
  shop_name?: string | null;
  target_tier: string;
  target_message_limit: number;
  amount_usd: number;
  currency: string;
  billing_months: number;
  payment_method: "BAKONG_KHQR" | "STRIPE" | string;
  status: AdminInvoiceStatus;
  bank_name?: string | null;
  payment_reference?: string | null;
  merchant_note?: string | null;
  rejection_reason?: string | null;
  paid_at?: string | null;
  created_at?: string | null;
}

function invoiceStatusBadge(status: AdminInvoiceStatus): { variant: string; label: string } {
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

function formatInvoiceDate(iso: string | null | undefined): string {
  if (!iso) return "—";
  const parsed = new Date(iso);
  if (Number.isNaN(parsed.getTime())) return "—";
  return parsed.toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

function normalizeTier(tier: string | undefined): SubscriptionTier {
  if (tier && (SUBSCRIPTION_TIERS as readonly string[]).includes(tier)) {
    return tier as SubscriptionTier;
  }
  return "FREE";
}

export default function AdminPage() {
  const { user } = useAuth();
  const [tenants, setTenants] = useState<AdminSellerRecord[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState('');
  const [busyAccountId, setBusyAccountId] = useState<string | null>(null);
  const [busyShopId, setBusyShopId] = useState<string | null>(null);

  // Plan & Quota modal state
  const [editingOwner, setEditingOwner] = useState<AdminSellerRecord | null>(null);
  const [planTier, setPlanTier] = useState<SubscriptionTier>("FREE");
  const [planLimit, setPlanLimit] = useState<string>("50");
  const [resetUsage, setResetUsage] = useState(false);
  const [isSavingPlan, setIsSavingPlan] = useState(false);

  // Subscription Billing Invoices state
  const [invoices, setInvoices] = useState<AdminBillingInvoice[]>([]);
  const [invoicesLoading, setInvoicesLoading] = useState(true);
  const [invoicesError, setInvoicesError] = useState('');
  const [busyInvoiceId, setBusyInvoiceId] = useState<string | null>(null);
  const [rejectingInvoice, setRejectingInvoice] = useState<AdminBillingInvoice | null>(null);
  const [rejectionReason, setRejectionReason] = useState('');
  const [isRejectingInvoice, setIsRejectingInvoice] = useState(false);

  const toast = useToast();

  const fetchSellers = useCallback(() => {
    return api.get<AdminSellerRecord[]>('/admin/sellers')
      .then(({ data }) => {
        if (!Array.isArray(data)) throw new Error('Missing tenant records');
        setTenants(data);
        setLoadError('');
      })
      .catch(() => {
        setLoadError("Platform records could not be loaded. Retry with an authorized administrator account.");
      })
      .finally(() => setIsLoading(false));
  }, []);

  const fetchInvoices = useCallback(() => {
    return api.get<AdminBillingInvoice[]>('/billing/admin/invoices')
      .then(({ data }) => {
        if (!Array.isArray(data)) throw new Error('Missing invoice records');
        setInvoices(data);
        setInvoicesError('');
      })
      .catch((error: unknown) => {
        setInvoicesError(apiErrorMessage(error, "Subscription invoices could not be loaded."));
      })
      .finally(() => setInvoicesLoading(false));
  }, []);

  useEffect(() => {
    if (user?.is_superadmin) {
      void fetchSellers();
      void fetchInvoices();
    }
  }, [fetchSellers, fetchInvoices, user?.is_superadmin]);

  const handleToggleStatus = async (sellerId: string) => {
    setBusyAccountId(sellerId);
    try {
      const res = await api.post(`/admin/sellers/${sellerId}/toggle-suspend`);
      toast.success(res.data?.message || "Account status updated successfully.");
      await fetchSellers();
    } catch (error: unknown) {
      toast.error(apiErrorMessage(error, "Failed to toggle seller status."));
    } finally {
      setBusyAccountId(null);
    }
  };

  const handleToggleShopStatus = async (shopId: string, currentlyActive: boolean) => {
    setBusyShopId(shopId);
    try {
      const nextActive = !currentlyActive;
      await api.put(`/admin/shops/${shopId}/status`, { is_active: nextActive });
      toast.success(nextActive ? "Shop reactivated." : "Shop suspended.");
      await fetchSellers();
    } catch (error: unknown) {
      toast.error(apiErrorMessage(error, "Failed to update shop status."));
    } finally {
      setBusyShopId(null);
    }
  };

  const openPlanEditor = (owner: AdminSellerRecord) => {
    setEditingOwner(owner);
    setPlanTier(normalizeTier(owner.subscription_tier));
    setPlanLimit(String(owner.ai_message_limit ?? 50));
    setResetUsage(false);
  };

  const handleSavePlan = async () => {
    if (!editingOwner) return;
    const parsedLimit = Number(planLimit);
    if (!Number.isInteger(parsedLimit) || parsedLimit < 1 || parsedLimit > 100000) {
      toast.warning("AI message limit must be a whole number between 1 and 100,000.");
      return;
    }

    setIsSavingPlan(true);
    try {
      const res = await api.patch(`/admin/sellers/${editingOwner.id}/plan`, {
        subscription_tier: planTier,
        ai_message_limit: parsedLimit,
        reset_usage: resetUsage,
      });
      toast.success(res.data?.message || "Subscription plan and quota updated.");
      setEditingOwner(null);
      await fetchSellers();
    } catch (error: unknown) {
      toast.error(apiErrorMessage(error, "Failed to update subscription plan and quota."));
    } finally {
      setIsSavingPlan(false);
    }
  };

  const handleApproveInvoice = async (invoice: AdminBillingInvoice) => {
    setBusyInvoiceId(invoice.id);
    try {
      const res = await api.post(`/billing/admin/invoices/${invoice.id}/approve`, {
        reset_usage: true,
      });
      toast.success(
        res.data?.message || `Approved ${invoice.invoice_number} and upgraded merchant.`
      );
      await Promise.all([fetchInvoices(), fetchSellers()]);
    } catch (error: unknown) {
      toast.error(apiErrorMessage(error, "Failed to approve subscription invoice."));
    } finally {
      setBusyInvoiceId(null);
    }
  };

  const openRejectModal = (invoice: AdminBillingInvoice) => {
    setRejectingInvoice(invoice);
    setRejectionReason("");
  };

  const handleRejectInvoice = async () => {
    if (!rejectingInvoice) return;
    const cleanReason = rejectionReason.trim();
    if (!cleanReason) {
      toast.warning("Enter a clear reason for rejecting this payment submission.");
      return;
    }

    setIsRejectingInvoice(true);
    try {
      const res = await api.post(`/billing/admin/invoices/${rejectingInvoice.id}/reject`, {
        reason: cleanReason,
      });
      toast.success(res.data?.message || `Rejected ${rejectingInvoice.invoice_number}.`);
      setRejectingInvoice(null);
      setRejectionReason("");
      await Promise.all([fetchInvoices(), fetchSellers()]);
    } catch (error: unknown) {
      toast.error(apiErrorMessage(error, "Failed to reject subscription invoice."));
    } finally {
      setIsRejectingInvoice(false);
    }
  };

  const submittedInvoicesCount = invoices.filter((inv) => inv.status === "SUBMITTED").length;

  if (!user || !user.is_superadmin || loadError) {
    return (
      <MerchantState
        loading={!user}
        error={loadError || 'Access denied. This page requires a current platform administrator account.'}
        status={403}
        refresh={() => { if (user?.is_superadmin) void fetchSellers(); }}
      />
    );
  }

  return (
    <div className="space-y-6 animate-in fade-in duration-500 max-w-6xl pb-12">
      <div className="pb-4 border-b border-slate-200/80">
        <div className="flex items-center gap-2">
          <h1 className="text-2xl font-extrabold tracking-tight text-[#0F172A] flex items-center gap-2">
            <Shield className="text-[#1B38A6]" size={24} /> Platform Superadmin Cockpit
          </h1>
          <Badge variant="brand" className="text-[10px]">Multi-Tenant Oversight</Badge>
        </div>
        <p className="text-xs md:text-sm text-slate-500 mt-1">
          Monitor merchant owners and staff, review Bakong KHQR subscription invoices, toggle account or shop suspension, and manage owner quotas.
        </p>
      </div>

      {/* Subscription Billing Invoices */}
      <section className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <h2 className="text-base font-bold text-[#0F172A] flex items-center gap-2">
              <Receipt className="text-[#1B38A6]" size={18} />
              Subscription Billing Invoices
            </h2>
            {submittedInvoicesCount > 0 && (
              <Badge variant="cyan" className="text-[10px]">
                {submittedInvoicesCount} pending review
              </Badge>
            )}
          </div>
          <Button
            type="button"
            variant="secondary"
            className="h-8 min-h-8 text-xs px-3"
            onClick={() => void fetchInvoices()}
          >
            <RefreshCw size={13} />
            Refresh Invoices
          </Button>
        </div>

        {invoicesLoading ? (
          <Card className="p-8 text-center text-xs text-slate-400">
            <RefreshCw className="w-4 h-4 animate-spin mx-auto mb-2 text-[#1B38A6]" />
            Loading subscription invoices...
          </Card>
        ) : invoicesError ? (
          <Card className="p-5 border-rose-200 bg-rose-50/40 text-xs text-rose-700 flex items-center justify-between gap-3">
            <span role="alert">{invoicesError}</span>
            <Button
              type="button"
              variant="secondary"
              className="h-8 min-h-8 text-xs px-3"
              onClick={() => void fetchInvoices()}
            >
              Retry
            </Button>
          </Card>
        ) : invoices.length === 0 ? (
          <Card className="p-6 text-center text-xs text-slate-500">
            No merchant subscription invoices have been created yet.
          </Card>
        ) : (
          <Card className="overflow-hidden border border-slate-200/80 bg-white shadow-sm rounded-2xl">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs whitespace-nowrap">
                <thead className="bg-slate-50 border-b border-slate-200/80 text-[11px] uppercase tracking-wider text-slate-500 font-bold">
                  <tr>
                    <th className="px-5 py-3.5">Invoice</th>
                    <th className="px-5 py-3.5">Merchant</th>
                    <th className="px-5 py-3.5">Target Plan & Term</th>
                    <th className="px-5 py-3.5">Amount</th>
                    <th className="px-5 py-3.5">Bank & Reference</th>
                    <th className="px-5 py-3.5">Status</th>
                    <th className="px-5 py-3.5 text-right">Review Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-700">
                  {invoices.map((inv) => {
                    const statusBadge = invoiceStatusBadge(inv.status);
                    const canApprove = inv.status !== "PAID" && inv.status !== "CANCELLED";
                    const canReject = inv.status === "SUBMITTED";
                    return (
                      <tr key={inv.id} className="hover:bg-slate-50/80 transition-colors">
                        <td className="px-5 py-3.5">
                          <div className="font-semibold text-[#0F172A]">{inv.invoice_number}</div>
                          <div className="text-[11px] text-slate-500">
                            {formatInvoiceDate(inv.created_at)}
                          </div>
                        </td>
                        <td className="px-5 py-3.5">
                          <div className="font-semibold text-[#0F172A]">
                            {inv.seller_email || inv.seller_id}
                          </div>
                          {inv.shop_name && (
                            <div className="text-[11px] text-slate-500">{inv.shop_name}</div>
                          )}
                        </td>
                        <td className="px-5 py-3.5">
                          <div className="flex items-center gap-1.5">
                            <Badge variant="brand" className="text-[10px]">
                              {inv.target_tier}
                            </Badge>
                            <span className="font-semibold text-[#0F172A]">
                              {inv.billing_months} mo
                            </span>
                          </div>
                          <div className="text-[11px] text-slate-500 mt-0.5 tabular-nums">
                            {inv.target_message_limit.toLocaleString()} AI units/mo
                          </div>
                        </td>
                        <td className="px-5 py-3.5">
                          <div className="font-bold tabular-nums text-[#0F172A]">
                            ${inv.amount_usd.toFixed(2)} {inv.currency}
                          </div>
                          <div className="text-[11px] text-slate-500">
                            {inv.payment_method === "BAKONG_KHQR" ? "Bakong KHQR" : "Stripe"}
                          </div>
                        </td>
                        <td className="px-5 py-3.5 max-w-xs whitespace-normal">
                          {inv.payment_reference ? (
                            <div className="space-y-0.5">
                              <div className="font-semibold text-[#0F172A]">
                                {inv.bank_name || "Bank"} — {inv.payment_reference}
                              </div>
                              {inv.merchant_note && (
                                <div className="text-[11px] text-slate-500">
                                  Note: {inv.merchant_note}
                                </div>
                              )}
                            </div>
                          ) : (
                            <span className="text-slate-400">No bank reference</span>
                          )}
                          {inv.rejection_reason && (
                            <div className="text-[11px] text-rose-700 mt-0.5">
                              Rejected: {inv.rejection_reason}
                            </div>
                          )}
                        </td>
                        <td className="px-5 py-3.5">
                          <Badge variant={statusBadge.variant} className="text-[10px]">
                            {statusBadge.label}
                          </Badge>
                        </td>
                        <td className="px-5 py-3.5 text-right">
                          <div className="inline-flex items-center gap-2">
                            {canApprove && (
                              <Button
                                type="button"
                                variant={inv.status === "SUBMITTED" ? "primary" : "secondary"}
                                className="h-8 min-h-8 text-xs px-3"
                                disabled={busyInvoiceId === inv.id}
                                onClick={() => handleApproveInvoice(inv)}
                              >
                                <CheckCircle2 size={13} />
                                {busyInvoiceId === inv.id
                                  ? "Approving..."
                                  : "Approve & Upgrade"}
                              </Button>
                            )}
                            {canReject && (
                              <Button
                                type="button"
                                variant="destructive"
                                className="h-8 min-h-8 text-xs px-3"
                                disabled={busyInvoiceId === inv.id}
                                onClick={() => openRejectModal(inv)}
                              >
                                <XCircle size={13} />
                                Reject
                              </Button>
                            )}
                            {!canApprove && !canReject && (
                              <span className="text-[11px] text-slate-400">
                                {inv.paid_at ? `Paid ${formatInvoiceDate(inv.paid_at)}` : "Closed"}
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

      <div className="flex items-center justify-between pt-2">
        <h2 className="text-base font-bold text-[#0F172A]">Platform Accounts & Shops</h2>
      </div>
      
      {isLoading ? (
        <div className="p-12 text-center text-xs text-slate-400">
          <RefreshCw className="w-5 h-5 animate-spin mx-auto mb-2 text-[#1B38A6]" />
          Loading platform tenants...
        </div>
      ) : (
        <Card className="overflow-hidden border border-slate-200/80 bg-white shadow-sm rounded-2xl">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs whitespace-nowrap">
              <thead className="bg-slate-50 border-b border-slate-200/80 text-[11px] uppercase tracking-wider text-slate-500 font-bold">
                <tr>
                  <th className="px-5 py-4">Account & Role</th>
                  <th className="px-5 py-4">Shop</th>
                  <th className="px-5 py-4">Plan & AI Quota</th>
                  <th className="px-5 py-4">Account Status</th>
                  <th className="px-5 py-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {tenants.map(tenant => {
                  const role = tenant.role || 'OWNER';
                  const isOwner = role === 'OWNER';
                  const usage = tenant.ai_token_usage ?? 0;
                  const limit = tenant.ai_message_limit ?? 50;
                  const tier = tenant.subscription_tier || 'FREE';
                  const shopActive = Boolean(tenant.shop_is_active);
                  const isSelf = tenant.id === user.sub;

                  return (
                    <tr key={tenant.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="px-5 py-4">
                        <div className="font-semibold text-[#0F172A]">{tenant.email}</div>
                        <div className="mt-1 flex items-center gap-1.5">
                          <Badge variant={isOwner ? 'brand' : 'neutral'} className="text-[10px]">
                            {role}
                          </Badge>
                          {tenant.is_superadmin && (
                            <Badge variant="dark" className="text-[10px]">
                              Superadmin
                            </Badge>
                          )}
                          <span className="text-[11px] text-slate-500 capitalize">
                            {tenant.bot_tone || 'Friendly'}
                          </span>
                        </div>
                      </td>

                      <td className="px-5 py-4">
                        {tenant.shop_id ? (
                          <div className="space-y-1.5">
                            <div className="flex items-center gap-1.5">
                              <Store size={13} className="text-slate-400 shrink-0" />
                              <span className="font-medium text-[#0F172A]">
                                {tenant.shop_name || 'Unnamed shop'}
                              </span>
                              <Badge
                                variant={shopActive ? 'success' : 'destructive'}
                                className="text-[10px]"
                              >
                                {shopActive ? 'Active' : 'Suspended'}
                              </Badge>
                            </div>
                            <Button
                              type="button"
                              variant={shopActive ? 'warning' : 'secondary'}
                              className="h-7 min-h-7 text-[11px] px-2.5"
                              disabled={busyShopId === tenant.shop_id}
                              onClick={() => handleToggleShopStatus(tenant.shop_id!, shopActive)}
                            >
                              {busyShopId === tenant.shop_id
                                ? 'Updating...'
                                : shopActive
                                  ? 'Suspend Shop'
                                  : 'Reactivate Shop'}
                            </Button>
                          </div>
                        ) : (
                          <span className="text-slate-400">No shop</span>
                        )}
                      </td>

                      <td className="px-5 py-4">
                        {isOwner ? (
                          <div className="space-y-1">
                            <div className="flex items-center gap-2">
                              <Badge variant="brand" className="text-[10px]">
                                {tier}
                              </Badge>
                              <span className="tabular-nums font-semibold text-[#0F172A]">
                                {usage} / {limit}
                              </span>
                            </div>
                            <Button
                              type="button"
                              variant="secondary"
                              className="h-7 min-h-7 text-[11px] px-2.5"
                              onClick={() => openPlanEditor(tenant)}
                            >
                              <SlidersHorizontal size={12} />
                              Edit Plan
                            </Button>
                          </div>
                        ) : (
                          <span className="text-[11px] text-slate-400">Owner plan applies</span>
                        )}
                      </td>

                      <td className="px-5 py-4">
                        <Badge variant={tenant.is_active ? 'success' : 'destructive'} className="text-[10px]">
                          {tenant.is_active ? 'Active' : 'Suspended'}
                        </Badge>
                      </td>

                      <td className="px-5 py-4 text-right">
                        <Button
                          type="button"
                          variant={tenant.is_active ? 'destructive' : 'secondary'}
                          className="h-8 min-h-8 text-xs px-3"
                          disabled={isSelf || busyAccountId === tenant.id}
                          title={isSelf ? "You cannot suspend your own administrator account" : undefined}
                          onClick={() => handleToggleStatus(tenant.id)}
                        >
                          {busyAccountId === tenant.id
                            ? 'Updating...'
                            : tenant.is_active
                              ? 'Suspend Account'
                              : 'Reactivate Account'}
                        </Button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      <Modal
        isOpen={editingOwner !== null}
        onClose={() => { if (!isSavingPlan) setEditingOwner(null); }}
        title="Edit Plan & AI Quota"
      >
        {editingOwner && (
          <div className="space-y-4">
            <div className="rounded-xl border border-slate-200 bg-slate-50/70 px-3.5 py-2.5 text-xs">
              <div className="font-semibold text-[#0F172A]">{editingOwner.email}</div>
              <div className="text-slate-500 mt-0.5 tabular-nums">
                Current usage: {editingOwner.ai_token_usage ?? 0} / {editingOwner.ai_message_limit ?? 50}
              </div>
            </div>

            <label className="block space-y-1 text-xs font-semibold text-slate-700">
              Subscription tier
              <select
                aria-label="Subscription tier"
                value={planTier}
                onChange={(e) => setPlanTier(normalizeTier(e.target.value))}
                className="block w-full h-11 rounded-xl border border-[#E2E8F0] bg-white px-3.5 text-sm text-[#0F172A] focus-visible:outline-none focus-visible:border-[#1B38A6] focus-visible:ring-2 focus-visible:ring-[#1B38A6]/15"
              >
                {SUBSCRIPTION_TIERS.map((tierOption) => (
                  <option key={tierOption} value={tierOption}>
                    {tierOption}
                  </option>
                ))}
              </select>
            </label>

            <label className="block space-y-1 text-xs font-semibold text-slate-700">
              AI message limit (1 - 100,000)
              <Input
                aria-label="AI message limit"
                type="number"
                min={1}
                max={100000}
                step={1}
                value={planLimit}
                onChange={(e) => setPlanLimit(e.target.value)}
              />
            </label>

            <label className="flex items-center gap-2.5 rounded-xl border border-slate-200 px-3.5 py-2.5 text-xs text-slate-700 cursor-pointer">
              <input
                type="checkbox"
                checked={resetUsage}
                onChange={(e) => setResetUsage(e.target.checked)}
                className="h-4 w-4 rounded border-slate-300 accent-[#1B38A6]"
              />
              <span>Reset current AI usage counter to 0</span>
            </label>

            <div className="flex items-center justify-end gap-2 pt-2">
              <Button
                type="button"
                variant="secondary"
                disabled={isSavingPlan}
                onClick={() => setEditingOwner(null)}
              >
                Cancel
              </Button>
              <Button
                type="button"
                variant="primary"
                disabled={isSavingPlan}
                onClick={handleSavePlan}
              >
                {isSavingPlan ? "Saving..." : "Save Plan"}
              </Button>
            </div>
          </div>
        )}
      </Modal>
      <Modal
        isOpen={rejectingInvoice !== null}
        onClose={() => { if (!isRejectingInvoice) setRejectingInvoice(null); }}
        title="Reject Subscription Invoice"
      >
        {rejectingInvoice && (
          <div className="space-y-4">
            <div className="rounded-xl border border-slate-200 bg-slate-50/70 px-3.5 py-2.5 text-xs space-y-1">
              <div className="font-semibold text-[#0F172A]">
                {rejectingInvoice.invoice_number} ({rejectingInvoice.target_tier}, ${rejectingInvoice.amount_usd.toFixed(2)} USD)
              </div>
              <div className="text-slate-500">
                {rejectingInvoice.seller_email || rejectingInvoice.seller_id}
                {rejectingInvoice.payment_reference ? ` | Ref: ${rejectingInvoice.payment_reference}` : ""}
              </div>
            </div>

            <label className="block space-y-1 text-xs font-semibold text-slate-700">
              Rejection reason (visible to merchant)
              <Textarea
                aria-label="Rejection reason"
                maxLength={500}
                placeholder="e.g. Transfer amount did not match invoice total or reference not found in ABA statement."
                value={rejectionReason}
                onChange={(e) => setRejectionReason(e.target.value)}
              />
            </label>

            <div className="flex items-center justify-end gap-2 pt-2">
              <Button
                type="button"
                variant="secondary"
                disabled={isRejectingInvoice}
                onClick={() => setRejectingInvoice(null)}
              >
                Cancel
              </Button>
              <Button
                type="button"
                variant="destructive"
                disabled={isRejectingInvoice}
                onClick={handleRejectInvoice}
              >
                {isRejectingInvoice ? "Rejecting..." : "Reject Invoice"}
              </Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
