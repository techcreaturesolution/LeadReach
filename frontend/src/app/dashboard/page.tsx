"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Search, Database, Mail, BarChart3, TrendingUp, Users } from "lucide-react";
import api from "@/lib/api";

interface Summary {
  total_searches: number;
  total_companies_discovered: number;
  total_leads: number;
  total_campaigns: number;
  total_emails_sent: number;
  leads_by_stage: Record<string, number>;
}

const defaultSummary: Summary = {
  total_searches: 0,
  total_companies_discovered: 0,
  total_leads: 0,
  total_campaigns: 0,
  total_emails_sent: 0,
  leads_by_stage: {},
};

export default function DashboardPage() {
  const [summary, setSummary] = useState<Summary>(defaultSummary);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/analytics/summary")
      .then(({ data }) => setSummary(data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const stats = [
    {
      label: "Searches",
      value: summary.total_searches,
      icon: Search,
      color: "bg-blue-500",
      href: "/dashboard/search",
    },
    {
      label: "Companies Found",
      value: summary.total_companies_discovered,
      icon: TrendingUp,
      color: "bg-green-500",
      href: "/dashboard/search",
    },
    {
      label: "Leads",
      value: summary.total_leads,
      icon: Database,
      color: "bg-purple-500",
      href: "/dashboard/leads",
    },
    {
      label: "Campaigns",
      value: summary.total_campaigns,
      icon: Mail,
      color: "bg-orange-500",
      href: "/dashboard/campaigns",
    },
    {
      label: "Emails Sent",
      value: summary.total_emails_sent,
      icon: Users,
      color: "bg-pink-500",
      href: "/dashboard/campaigns",
    },
  ];

  if (loading) {
    return (
      <div className="flex h-full items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-1 text-sm text-gray-500">
          Overview of your lead discovery and outreach activity
        </p>
      </div>

      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <Link
              key={stat.label}
              href={stat.href}
              className="rounded-xl bg-white p-6 shadow-sm transition hover:shadow-md"
            >
              <div className="flex items-center gap-4">
                <div
                  className={`flex h-12 w-12 items-center justify-center rounded-lg ${stat.color} text-white`}
                >
                  <Icon className="h-6 w-6" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-gray-900">
                    {stat.value.toLocaleString()}
                  </p>
                  <p className="text-sm text-gray-500">{stat.label}</p>
                </div>
              </div>
            </Link>
          );
        })}
      </div>

      <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-xl bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-lg font-semibold text-gray-900">
            Lead Pipeline
          </h2>
          <div className="space-y-3">
            {Object.entries(summary.leads_by_stage).length > 0 ? (
              Object.entries(summary.leads_by_stage).map(([stage, count]) => (
                <div key={stage} className="flex items-center justify-between">
                  <span className="text-sm capitalize text-gray-600">{stage}</span>
                  <span className="text-sm font-semibold text-gray-900">{count}</span>
                </div>
              ))
            ) : (
              <p className="text-sm text-gray-400">
                No leads yet. Start by searching for businesses.
              </p>
            )}
          </div>
        </div>

        <div className="rounded-xl bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-lg font-semibold text-gray-900">
            Quick Actions
          </h2>
          <div className="grid grid-cols-2 gap-3">
            <Link
              href="/dashboard/search"
              className="flex items-center gap-2 rounded-lg border border-gray-200 p-4 text-sm font-medium text-gray-700 transition hover:bg-gray-50"
            >
              <Search className="h-5 w-5 text-blue-500" />
              New Search
            </Link>
            <Link
              href="/dashboard/leads"
              className="flex items-center gap-2 rounded-lg border border-gray-200 p-4 text-sm font-medium text-gray-700 transition hover:bg-gray-50"
            >
              <Database className="h-5 w-5 text-purple-500" />
              View Leads
            </Link>
            <Link
              href="/dashboard/campaigns"
              className="flex items-center gap-2 rounded-lg border border-gray-200 p-4 text-sm font-medium text-gray-700 transition hover:bg-gray-50"
            >
              <Mail className="h-5 w-5 text-orange-500" />
              Campaigns
            </Link>
            <Link
              href="/dashboard/analytics"
              className="flex items-center gap-2 rounded-lg border border-gray-200 p-4 text-sm font-medium text-gray-700 transition hover:bg-gray-50"
            >
              <BarChart3 className="h-5 w-5 text-green-500" />
              Analytics
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
