"use client";

import { useState, useEffect, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import toast from "react-hot-toast";
import { ArrowLeft, Plus, Trash2, Sparkles } from "lucide-react";
import api from "@/lib/api";

interface EmailAccount {
  email_account_id: string;
  provider: string;
  email_address: string;
}

function NewCampaignForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const leadIds = searchParams.get("leads")?.split(",").filter(Boolean) || [];

  const [name, setName] = useState("");
  const [emailAccountId, setEmailAccountId] = useState("");
  const [emailAccounts, setEmailAccounts] = useState<EmailAccount[]>([]);
  const [steps, setSteps] = useState([
    { step_order: 1, delay_hours: 0, subject_template: "", body_template: "", step_type: "initial" },
  ]);
  const [saving, setSaving] = useState(false);
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    api
      .get("/email-accounts")
      .then(({ data }) => setEmailAccounts(data))
      .catch(() => {});
  }, []);

  function addStep() {
    setSteps((prev) => [
      ...prev,
      {
        step_order: prev.length + 1,
        delay_hours: 48,
        subject_template: "",
        body_template: "",
        step_type: "follow_up",
      },
    ]);
  }

  function removeStep(index: number) {
    setSteps((prev) => prev.filter((_, i) => i !== index));
  }

  function updateStep(index: number, field: string, value: string | number) {
    setSteps((prev) =>
      prev.map((s, i) => (i === index ? { ...s, [field]: value } : s))
    );
  }

  async function generateWithAI(index: number) {
    if (leadIds.length === 0) {
      toast.error("No leads selected for AI generation");
      return;
    }
    setGenerating(true);
    try {
      const { data } = await api.post("/campaigns/email/generate", {
        company_ids: leadIds.slice(0, 1),
        template_type: steps[index].step_type === "initial" ? "cold" : "follow_up",
        tone: "professional",
      });
      if (data.emails?.length > 0) {
        const email = data.emails[0];
        updateStep(index, "subject_template", email.subject);
        updateStep(index, "body_template", email.body);
        toast.success("AI generated email content");
      }
    } catch {
      toast.error("AI generation failed");
    }
    setGenerating(false);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!name || steps.length === 0) {
      toast.error("Name and at least one step required");
      return;
    }
    setSaving(true);
    try {
      await api.post("/campaigns", {
        name,
        email_account_id: emailAccountId || undefined,
        lead_ids: leadIds,
        steps,
      });
      toast.success("Campaign created");
      router.push("/dashboard/campaigns");
    } catch {
      toast.error("Failed to create campaign");
    }
    setSaving(false);
  }

  return (
    <div>
      <button
        onClick={() => router.back()}
        className="mb-4 flex items-center gap-1 text-sm text-gray-500 hover:text-gray-900"
      >
        <ArrowLeft className="h-4 w-4" /> Back
      </button>

      <h1 className="mb-6 text-2xl font-bold text-gray-900">
        Create Campaign
      </h1>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="rounded-xl bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-lg font-semibold text-gray-900">
            Campaign Details
          </h2>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <div>
              <label className="mb-1.5 block text-sm font-medium text-gray-700">
                Campaign Name
              </label>
              <input
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g., Q3 Outreach"
                className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
                required
              />
            </div>
            <div>
              <label className="mb-1.5 block text-sm font-medium text-gray-700">
                Send From
              </label>
              <select
                value={emailAccountId}
                onChange={(e) => setEmailAccountId(e.target.value)}
                className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
              >
                <option value="">Select email account</option>
                {emailAccounts.map((acc) => (
                  <option key={acc.email_account_id} value={acc.email_account_id}>
                    {acc.email_address} ({acc.provider})
                  </option>
                ))}
              </select>
            </div>
          </div>
          {leadIds.length > 0 && (
            <p className="mt-3 text-sm text-gray-500">
              {leadIds.length} leads selected
            </p>
          )}
        </div>

        {steps.map((step, index) => (
          <div key={index} className="rounded-xl bg-white p-6 shadow-sm">
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-sm font-semibold text-gray-900">
                Step {index + 1}
                {step.step_type === "initial" ? " (Initial)" : " (Follow-up)"}
              </h3>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => generateWithAI(index)}
                  disabled={generating}
                  className="flex items-center gap-1 rounded-lg bg-purple-50 px-3 py-1.5 text-xs font-medium text-purple-700 hover:bg-purple-100"
                >
                  <Sparkles className="h-3 w-3" />
                  {generating ? "Generating..." : "AI Generate"}
                </button>
                {steps.length > 1 && (
                  <button
                    type="button"
                    onClick={() => removeStep(index)}
                    className="rounded p-1 text-gray-400 hover:bg-red-50 hover:text-red-500"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                )}
              </div>
            </div>

            {index > 0 && (
              <div className="mb-4">
                <label className="mb-1.5 block text-sm font-medium text-gray-700">
                  Delay (hours)
                </label>
                <input
                  type="number"
                  value={step.delay_hours}
                  onChange={(e) =>
                    updateStep(index, "delay_hours", parseInt(e.target.value))
                  }
                  min={1}
                  className="w-32 rounded-lg border border-gray-300 px-4 py-2 text-sm focus:border-blue-500 focus:outline-none"
                />
              </div>
            )}

            <div className="mb-4">
              <label className="mb-1.5 block text-sm font-medium text-gray-700">
                Subject
              </label>
              <input
                type="text"
                value={step.subject_template}
                onChange={(e) =>
                  updateStep(index, "subject_template", e.target.value)
                }
                placeholder="Email subject line"
                className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
                required
              />
            </div>

            <div>
              <label className="mb-1.5 block text-sm font-medium text-gray-700">
                Body
              </label>
              <textarea
                value={step.body_template}
                onChange={(e) =>
                  updateStep(index, "body_template", e.target.value)
                }
                placeholder="Use {{company_name}}, {{city}}, {{website}} for personalization"
                rows={6}
                className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
                required
              />
            </div>
          </div>
        ))}

        <button
          type="button"
          onClick={addStep}
          className="flex w-full items-center justify-center gap-2 rounded-xl border-2 border-dashed border-gray-300 py-4 text-sm text-gray-500 hover:border-blue-400 hover:text-blue-600"
        >
          <Plus className="h-4 w-4" /> Add Follow-Up Step
        </button>

        <button
          type="submit"
          disabled={saving}
          className="w-full rounded-lg bg-blue-600 py-3 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
        >
          {saving ? "Creating..." : "Create Campaign"}
        </button>
      </form>
    </div>
  );
}

export default function NewCampaignPage() {
  return (
    <Suspense
      fallback={
        <div className="flex items-center justify-center py-12">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
        </div>
      }
    >
      <NewCampaignForm />
    </Suspense>
  );
}
