"use client";

import { useEffect, useState } from "react";
import {
  BarChart3,
  TrendingUp,
  Search,
  Database,
  Mail,
  Users,
  Target,
  Zap,
} from "lucide-react";
import api from "@/lib/api";

interface AnalyticsSummary {
  total_searches: number;
  total_companies_discovered: number;
  total_enriched: number;
  total_leads: number;
  total_campaigns: number;
  total_emails_sent: number;
  total_emails_delivered: number;
  total_emails_opened: number;
  total_emails_clicked: number;
  total_emails_replied: number;
  total_emails_bounced: number;
  overall_open_rate: number;
  overall_click_rate: number;
  overall_reply_rate: number;
  overall_bounce_rate: number;
  leads_by_stage: Record<string, number>;
  enrichment_rate: number;
}

const defaults: AnalyticsSummary = {
  total_searches: 0,
  total_companies_discovered: 0,
  total_enriched: 0,
  total_leads: 0,
  total_campaigns: 0,
  total_emails_sent: 0,
  total_emails_delivered: 0,
  total_emails_opened: 0,
  total_emails_clicked: 0,
  total_emails_replied: 0,
  total_emails_bounced: 0,
  overall_open_rate: 0,
  overall_click_rate: 0,
  overall_reply_rate: 0,
  overall_bounce_rate: 0,
  leads_by_stage: {},
  enrichment_rate: 0,
};

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsSummary>(defaults);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/analytics/summary")
      .then(({ data }) => setData(data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex h-full items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    );
  }

  const discoveryCards = [
    { label: "Searches", value: data.total_searches, icon: Search, color: "bg-blue-500" },
    { label: "Companies Found", value: data.total_companies_discovered, icon: TrendingUp, color: "bg-green-500" },
    { label: "Enriched", value: data.total_enriched, icon: Zap, color: "bg-yellow-500" },
    { label: "Leads", value: data.total_leads, icon: Database, color: "bg-purple-500" },
  ];

  const outreachCards = [
    { label: "Campaigns", value: data.total_campaigns, icon: Target, color: "bg-indigo-500" },
    { label: "Emails Sent", value: data.total_emails_sent, icon: Mail, color: "bg-blue-500" },
    { label: "Opened", value: data.total_emails_opened, sub: `${(data.overall_open_rate * 100).toFixed(1)}%`, icon: Users, color: "bg-green-500" },
    { label: "Replied", value: data.total_emails_replied, sub: `${(data.overall_reply_rate * 100).toFixed(1)}%`, icon: Mail, color: "bg-teal-500" },
  ];

  const STAGE_COLORS: Record<string, string> = {
    new: "bg-gray-400",
    contacted: "bg-blue-400",
    replied: "bg-yellow-400",
    qualified: "bg-purple-400",
    won: "bg-green-400",
    lost: "bg-red-400",
  };

  const maxStageCount = Math.max(1, ...Object.values(data.leads_by_stage));

  return (
    <div>
      <div className="mb-8">
        <h1 className="flex items-center gap-2 text-2xl font-bold text-gray-900">
          <BarChart3 className="h-6 w-6" /> Analytics
        </h1>
        <p className="mt-1 text-sm text-gray-500">
          Discovery and outreach performance metrics
        </p>
      </div>

      <h2 className="mb-4 text-lg font-semibold text-gray-900">
        Discovery Funnel
      </h2>
      <div className="mb-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {discoveryCards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              className="rounded-xl bg-white p-5 shadow-sm"
            >
              <div className="flex items-center gap-3">
                <div
                  className={`flex h-10 w-10 items-center justify-center rounded-lg ${card.color} text-white`}
                >
                  <Icon className="h-5 w-5" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-gray-900">
                    {card.value.toLocaleString()}
                  </p>
                  <p className="text-xs text-gray-500">{card.label}</p>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <h2 className="mb-4 text-lg font-semibold text-gray-900">
        Outreach Metrics
      </h2>
      <div className="mb-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {outreachCards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              className="rounded-xl bg-white p-5 shadow-sm"
            >
              <div className="flex items-center gap-3">
                <div
                  className={`flex h-10 w-10 items-center justify-center rounded-lg ${card.color} text-white`}
                >
                  <Icon className="h-5 w-5" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-gray-900">
                    {card.value.toLocaleString()}
                  </p>
                  <p className="text-xs text-gray-500">{card.label}</p>
                  {card.sub && (
                    <p className="text-xs text-gray-400">{card.sub}</p>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-xl bg-white p-6 shadow-sm">
          <h3 className="mb-4 text-sm font-semibold text-gray-900">
            Lead Pipeline
          </h3>
          {Object.entries(data.leads_by_stage).length > 0 ? (
            <div className="space-y-3">
              {Object.entries(data.leads_by_stage).map(([stage, count]) => (
                <div key={stage}>
                  <div className="mb-1 flex justify-between text-sm">
                    <span className="capitalize text-gray-600">{stage}</span>
                    <span className="font-medium">{count}</span>
                  </div>
                  <div className="h-2 rounded-full bg-gray-100">
                    <div
                      className={`h-2 rounded-full ${STAGE_COLORS[stage] || "bg-gray-400"}`}
                      style={{
                        width: `${(count / maxStageCount) * 100}%`,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-gray-400">No lead data yet</p>
          )}
        </div>

        <div className="rounded-xl bg-white p-6 shadow-sm">
          <h3 className="mb-4 text-sm font-semibold text-gray-900">
            Email Performance
          </h3>
          <div className="space-y-4">
            {[
              { label: "Open Rate", value: data.overall_open_rate, color: "bg-blue-400" },
              { label: "Click Rate", value: data.overall_click_rate, color: "bg-green-400" },
              { label: "Reply Rate", value: data.overall_reply_rate, color: "bg-purple-400" },
              { label: "Bounce Rate", value: data.overall_bounce_rate, color: "bg-red-400" },
            ].map((metric) => (
              <div key={metric.label}>
                <div className="mb-1 flex justify-between text-sm">
                  <span className="text-gray-600">{metric.label}</span>
                  <span className="font-medium">
                    {(metric.value * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="h-2 rounded-full bg-gray-100">
                  <div
                    className={`h-2 rounded-full ${metric.color}`}
                    style={{ width: `${metric.value * 100}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
