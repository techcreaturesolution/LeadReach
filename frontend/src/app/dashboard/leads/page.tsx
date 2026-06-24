"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import toast from "react-hot-toast";
import {
  Database,
  Search,
  Download,
  Mail,
  Trash2,
  ChevronLeft,
  ChevronRight,
  Filter,
} from "lucide-react";
import api from "@/lib/api";

interface Lead {
  lead_id: string;
  company_id: string;
  company_name: string;
  company_city?: string;
  company_email?: string;
  company_phone?: string;
  pipeline_stage: string;
  added_at: string;
}

const STAGES = ["new", "contacted", "replied", "qualified", "won", "lost"];

const STAGE_COLORS: Record<string, string> = {
  new: "bg-gray-100 text-gray-700",
  contacted: "bg-blue-100 text-blue-700",
  replied: "bg-yellow-100 text-yellow-700",
  qualified: "bg-purple-100 text-purple-700",
  won: "bg-green-100 text-green-700",
  lost: "bg-red-100 text-red-700",
};

export default function LeadsPage() {
  const router = useRouter();
  const [leads, setLeads] = useState<Lead[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [stageFilter, setStageFilter] = useState("");
  const [searchTerm, setSearchTerm] = useState("");
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    api
      .get("/leads", {
        params: {
          page,
          page_size: 25,
          pipeline_stage: stageFilter || undefined,
          search: searchTerm || undefined,
        },
      })
      .then(({ data }) => {
        if (!cancelled) {
          setLeads(data.leads);
          setTotal(data.total);
          setLoading(false);
        }
      })
      .catch(() => {
        if (!cancelled) {
          toast.error("Failed to load leads");
          setLoading(false);
        }
      });
    return () => {
      cancelled = true;
    };
  }, [page, stageFilter, searchTerm]);

  async function updateStage(leadId: string, stage: string) {
    try {
      await api.patch(`/leads/${leadId}`, { pipeline_stage: stage });
      setLeads((prev) =>
        prev.map((l) =>
          l.lead_id === leadId ? { ...l, pipeline_stage: stage } : l
        )
      );
      toast.success("Lead updated");
    } catch {
      toast.error("Update failed");
    }
  }

  async function deleteLead(leadId: string) {
    try {
      await api.delete(`/leads/${leadId}`);
      setLeads((prev) => prev.filter((l) => l.lead_id !== leadId));
      setTotal((t) => t - 1);
      toast.success("Lead removed");
    } catch {
      toast.error("Delete failed");
    }
  }

  async function exportLeads() {
    try {
      const ids = selected.size > 0 ? Array.from(selected) : undefined;
      const response = await api.post(
        "/export",
        { lead_ids: ids, format: "xlsx" },
        { responseType: "blob" }
      );
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const a = document.createElement("a");
      a.href = url;
      a.download = "leadreach_leads_export.xlsx";
      a.click();
      window.URL.revokeObjectURL(url);
      toast.success("Export downloaded");
    } catch {
      toast.error("Export failed");
    }
  }

  async function createCampaignFromSelected() {
    if (selected.size === 0) {
      toast.error("Select leads first");
      return;
    }
    router.push(
      `/dashboard/campaigns/new?leads=${Array.from(selected).join(",")}`
    );
  }

  function toggleSelect(id: string) {
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  const totalPages = Math.ceil(total / 25);

  return (
    <div>
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-gray-900">
            <Database className="h-6 w-6" /> Lead Database
          </h1>
          <p className="mt-1 text-sm text-gray-500">{total} leads total</p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={createCampaignFromSelected}
            disabled={selected.size === 0}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-40"
          >
            <Mail className="h-4 w-4" /> Create Campaign ({selected.size})
          </button>
          <button
            onClick={exportLeads}
            className="flex items-center gap-2 rounded-lg border border-gray-300 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            <Download className="h-4 w-4" /> Export
          </button>
        </div>
      </div>

      <div className="mb-4 flex gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            placeholder="Search leads..."
            value={searchTerm}
            onChange={(e) => {
              setSearchTerm(e.target.value);
              setPage(1);
            }}
            className="w-full rounded-lg border border-gray-300 py-2.5 pl-10 pr-4 text-sm focus:border-blue-500 focus:outline-none"
          />
        </div>
        <div className="relative">
          <Filter className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
          <select
            value={stageFilter}
            onChange={(e) => {
              setStageFilter(e.target.value);
              setPage(1);
            }}
            className="rounded-lg border border-gray-300 py-2.5 pl-10 pr-8 text-sm focus:border-blue-500 focus:outline-none"
          >
            <option value="">All Stages</option>
            {STAGES.map((s) => (
              <option key={s} value={s}>
                {s.charAt(0).toUpperCase() + s.slice(1)}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="rounded-xl bg-white shadow-sm">
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
          </div>
        ) : leads.length === 0 ? (
          <div className="py-12 text-center text-sm text-gray-400">
            No leads found. Add companies from search results.
          </div>
        ) : (
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-100 text-left">
                <th className="px-6 py-3 text-xs font-medium text-gray-500">
                  <input
                    type="checkbox"
                    checked={
                      selected.size === leads.length && leads.length > 0
                    }
                    onChange={() => {
                      if (selected.size === leads.length) {
                        setSelected(new Set());
                      } else {
                        setSelected(new Set(leads.map((l) => l.lead_id)));
                      }
                    }}
                    className="rounded"
                  />
                </th>
                <th className="px-6 py-3 text-xs font-medium text-gray-500">
                  Company
                </th>
                <th className="px-6 py-3 text-xs font-medium text-gray-500">
                  City
                </th>
                <th className="px-6 py-3 text-xs font-medium text-gray-500">
                  Email
                </th>
                <th className="px-6 py-3 text-xs font-medium text-gray-500">
                  Phone
                </th>
                <th className="px-6 py-3 text-xs font-medium text-gray-500">
                  Stage
                </th>
                <th className="px-6 py-3 text-xs font-medium text-gray-500">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {leads.map((lead) => (
                <tr key={lead.lead_id} className="hover:bg-gray-50">
                  <td className="px-6 py-3">
                    <input
                      type="checkbox"
                      checked={selected.has(lead.lead_id)}
                      onChange={() => toggleSelect(lead.lead_id)}
                      className="rounded"
                    />
                  </td>
                  <td className="px-6 py-3">
                    <button
                      onClick={() =>
                        router.push(
                          `/dashboard/companies/${lead.company_id}`
                        )
                      }
                      className="text-sm font-medium text-gray-900 hover:text-blue-600"
                    >
                      {lead.company_name}
                    </button>
                  </td>
                  <td className="px-6 py-3 text-sm text-gray-500">
                    {lead.company_city}
                  </td>
                  <td className="px-6 py-3 text-sm text-gray-500">
                    {lead.company_email}
                  </td>
                  <td className="px-6 py-3 text-sm text-gray-500">
                    {lead.company_phone}
                  </td>
                  <td className="px-6 py-3">
                    <select
                      value={lead.pipeline_stage}
                      onChange={(e) =>
                        updateStage(lead.lead_id, e.target.value)
                      }
                      className={`rounded-full px-3 py-1 text-xs font-medium ${
                        STAGE_COLORS[lead.pipeline_stage] || ""
                      }`}
                    >
                      {STAGES.map((s) => (
                        <option key={s} value={s}>
                          {s.charAt(0).toUpperCase() + s.slice(1)}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="px-6 py-3">
                    <button
                      onClick={() => deleteLead(lead.lead_id)}
                      className="rounded p-1 text-gray-400 hover:bg-red-50 hover:text-red-500"
                      title="Remove lead"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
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
