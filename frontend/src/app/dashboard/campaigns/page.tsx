"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import toast from "react-hot-toast";
import { Mail, Plus, Play, Pause, Eye, ChevronLeft, ChevronRight } from "lucide-react";
import api from "@/lib/api";

interface Campaign {
  campaign_id: string;
  name: string;
  status: string;
  recipient_count?: number;
  created_at: string;
}

const STATUS_COLORS: Record<string, string> = {
  draft: "bg-gray-100 text-gray-700",
  active: "bg-green-100 text-green-700",
  paused: "bg-yellow-100 text-yellow-700",
  completed: "bg-blue-100 text-blue-700",
};

export default function CampaignsPage() {
  const router = useRouter();
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/campaigns", { params: { page, page_size: 20 } })
      .then(({ data }) => {
        setCampaigns(data.campaigns);
        setTotal(data.total);
      })
      .catch(() => toast.error("Failed to load campaigns"))
      .finally(() => setLoading(false));
  }, [page]);

  async function toggleCampaign(id: string, currentStatus: string) {
    const newStatus = currentStatus === "active" ? "paused" : "active";
    try {
      if (newStatus === "active") {
        await api.post(`/campaigns/${id}/send`);
      } else {
        await api.patch(`/campaigns/${id}`, { status: newStatus });
      }
      setCampaigns((prev) =>
        prev.map((c) => (c.campaign_id === id ? { ...c, status: newStatus } : c))
      );
      toast.success(`Campaign ${newStatus}`);
    } catch {
      toast.error("Action failed");
    }
  }

  const totalPages = Math.ceil(total / 20);

  return (
    <div>
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-gray-900">
            <Mail className="h-6 w-6" /> Email Campaigns
          </h1>
          <p className="mt-1 text-sm text-gray-500">{total} campaigns</p>
        </div>
        <button
          onClick={() => router.push("/dashboard/campaigns/new")}
          className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
        >
          <Plus className="h-4 w-4" /> New Campaign
        </button>
      </div>

      <div className="rounded-xl bg-white shadow-sm">
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
          </div>
        ) : campaigns.length === 0 ? (
          <div className="py-12 text-center text-sm text-gray-400">
            No campaigns yet. Create one from your leads.
          </div>
        ) : (
          <div className="divide-y divide-gray-50">
            {campaigns.map((campaign) => (
              <div
                key={campaign.campaign_id}
                className="flex items-center justify-between px-6 py-4 hover:bg-gray-50"
              >
                <div>
                  <p className="text-sm font-semibold text-gray-900">
                    {campaign.name}
                  </p>
                  <p className="mt-0.5 text-xs text-gray-400">
                    {campaign.recipient_count || 0} recipients &middot;{" "}
                    {new Date(campaign.created_at).toLocaleDateString()}
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  <span
                    className={`rounded-full px-3 py-1 text-xs font-medium ${
                      STATUS_COLORS[campaign.status] || ""
                    }`}
                  >
                    {campaign.status}
                  </span>
                  <button
                    onClick={() =>
                      toggleCampaign(campaign.campaign_id, campaign.status)
                    }
                    className="rounded p-1.5 text-gray-400 hover:bg-gray-100 hover:text-gray-700"
                    title={
                      campaign.status === "active" ? "Pause" : "Start"
                    }
                  >
                    {campaign.status === "active" ? (
                      <Pause className="h-4 w-4" />
                    ) : (
                      <Play className="h-4 w-4" />
                    )}
                  </button>
                  <button
                    onClick={() =>
                      router.push(
                        `/dashboard/campaigns/${campaign.campaign_id}`
                      )
                    }
                    className="rounded p-1.5 text-gray-400 hover:bg-gray-100 hover:text-gray-700"
                    title="View details"
                  >
                    <Eye className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}

        {totalPages > 1 && (
          <div className="flex items-center justify-between border-t border-gray-100 px-6 py-3">
            <button
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page === 1}
              className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-900 disabled:opacity-40"
            >
              <ChevronLeft className="h-4 w-4" /> Previous
            </button>
            <span className="text-sm text-gray-500">
              Page {page} of {totalPages}
            </span>
            <button
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              disabled={page === totalPages}
              className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-900 disabled:opacity-40"
            >
              Next <ChevronRight className="h-4 w-4" />
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
