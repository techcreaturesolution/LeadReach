"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { ArrowLeft, Mail } from "lucide-react";
import api from "@/lib/api";

interface CampaignDetail {
  campaign_id: string;
  name: string;
  status: string;
  recipient_count: number;
  created_at: string;
  steps: {
    step_id: string;
    step_order: number;
    delay_hours: number;
    subject_template: string;
    body_template: string;
    step_type: string;
  }[];
  settings?: Record<string, unknown>;
}

interface CampaignAnalytics {
  total_sent: number;
  total_delivered: number;
  total_opened: number;
  total_clicked: number;
  total_replied: number;
  total_bounced: number;
  open_rate: number;
  click_rate: number;
  reply_rate: number;
  bounce_rate: number;
}

export default function CampaignDetailPage() {
  const params = useParams();
  const router = useRouter();
  const campaignId = params.campaignId as string;
  const [campaign, setCampaign] = useState<CampaignDetail | null>(null);
  const [analytics, setAnalytics] = useState<CampaignAnalytics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get(`/campaigns/${campaignId}`),
      api.get(`/campaigns/${campaignId}/analytics`),
    ])
      .then(([campRes, analyticsRes]) => {
        setCampaign(campRes.data);
        setAnalytics(analyticsRes.data);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [campaignId]);

  if (loading) {
    return (
      <div className="flex h-full items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    );
  }

  if (!campaign) {
    return <div className="py-12 text-center text-sm text-gray-400">Campaign not found</div>;
  }

  const metricCards = analytics
    ? [
        { label: "Sent", value: analytics.total_sent, color: "text-blue-600" },
        { label: "Delivered", value: analytics.total_delivered, color: "text-green-600" },
        { label: "Opened", value: analytics.total_opened, sub: `${(analytics.open_rate * 100).toFixed(1)}%`, color: "text-purple-600" },
        { label: "Clicked", value: analytics.total_clicked, sub: `${(analytics.click_rate * 100).toFixed(1)}%`, color: "text-orange-600" },
        { label: "Replied", value: analytics.total_replied, sub: `${(analytics.reply_rate * 100).toFixed(1)}%`, color: "text-teal-600" },
        { label: "Bounced", value: analytics.total_bounced, sub: `${(analytics.bounce_rate * 100).toFixed(1)}%`, color: "text-red-600" },
      ]
    : [];

  return (
    <div>
      <button
        onClick={() => router.back()}
        className="mb-4 flex items-center gap-1 text-sm text-gray-500 hover:text-gray-900"
      >
        <ArrowLeft className="h-4 w-4" /> Back
      </button>

      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{campaign.name}</h1>
          <p className="mt-1 text-sm text-gray-500">
            {campaign.recipient_count} recipients &middot;{" "}
            <span className="capitalize">{campaign.status}</span>
          </p>
        </div>
      </div>

      {analytics && (
        <div className="mb-6 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
          {metricCards.map((m) => (
            <div key={m.label} className="rounded-xl bg-white p-4 shadow-sm">
              <p className="text-xs text-gray-500">{m.label}</p>
              <p className={`text-2xl font-bold ${m.color}`}>{m.value}</p>
              {m.sub && <p className="text-xs text-gray-400">{m.sub}</p>}
            </div>
          ))}
        </div>
      )}

      <div className="rounded-xl bg-white p-6 shadow-sm">
        <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-gray-900">
          <Mail className="h-5 w-5" /> Sequence Steps
        </h2>
        <div className="space-y-4">
          {campaign.steps.map((step) => (
            <div
              key={step.step_id}
              className="rounded-lg border border-gray-100 p-4"
            >
              <div className="mb-2 flex items-center justify-between">
                <span className="text-sm font-medium text-gray-900">
                  Step {step.step_order}: {step.step_type}
                </span>
                {step.delay_hours > 0 && (
                  <span className="text-xs text-gray-400">
                    Delay: {step.delay_hours}h
                  </span>
                )}
              </div>
              <p className="text-sm font-medium text-gray-700">
                Subject: {step.subject_template}
              </p>
              <pre className="mt-2 whitespace-pre-wrap text-xs text-gray-500">
                {step.body_template}
              </pre>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
