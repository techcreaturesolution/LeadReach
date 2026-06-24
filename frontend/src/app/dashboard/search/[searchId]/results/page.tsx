"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import toast from "react-hot-toast";
import {
  Globe,
  Mail,
  Phone,
  MapPin,
  Star,
  Check,
  Download,
  Plus,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";
import api from "@/lib/api";

interface Company {
  company_id: string;
  name: string;
  city: string;
  address_full?: string;
  phone_main?: string;
  email_main?: string;
  website_url?: string;
  google_rating?: number;
  google_review_count?: number;
  business_status?: string;
  enrichment_status?: string;
}

interface SearchStatus {
  search_id: string;
  status: string;
  result_count: number;
}

export default function SearchResultsPage() {
  const params = useParams();
  const router = useRouter();
  const searchId = params.searchId as string;
  const [companies, setCompanies] = useState<Company[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [status, setStatus] = useState<SearchStatus | null>(null);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    async function poll() {
      try {
        const { data } = await api.get(`/search/${searchId}/status`);
        if (cancelled) return;
        setStatus(data);
        if (data.status === "completed") {
          const res = await api.get(`/search/${searchId}/results`, {
            params: { page, page_size: 25 },
          });
          if (!cancelled) {
            setCompanies(res.data.companies);
            setTotal(res.data.total);
            setLoading(false);
          }
          clearInterval(interval);
        }
      } catch {
        if (!cancelled) {
          toast.error("Failed to load search");
        }
      }
    }

    poll();
    const interval = setInterval(poll, 3000);
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, [searchId, page]);

  function toggleSelect(id: string) {
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  function selectAll() {
    if (selected.size === companies.length) {
      setSelected(new Set());
    } else {
      setSelected(new Set(companies.map((c) => c.company_id)));
    }
  }

  async function addToLeads() {
    if (selected.size === 0) {
      toast.error("Select companies first");
      return;
    }
    try {
      await api.post("/leads", { company_ids: Array.from(selected) });
      toast.success(`${selected.size} companies added to leads`);
      setSelected(new Set());
    } catch {
      toast.error("Failed to add leads");
    }
  }

  async function exportResults() {
    try {
      const ids = selected.size > 0 ? Array.from(selected) : undefined;
      const response = await api.post(
        "/export",
        {
          search_id: selected.size === 0 ? searchId : undefined,
          company_ids: ids,
          format: "xlsx",
        },
        { responseType: "blob" }
      );
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const a = document.createElement("a");
      a.href = url;
      a.download = `leadreach_export_${searchId.slice(0, 8)}.xlsx`;
      a.click();
      window.URL.revokeObjectURL(url);
      toast.success("Export downloaded");
    } catch {
      toast.error("Export failed");
    }
  }

  const totalPages = Math.ceil(total / 25);

  if (status?.status === "running" || status?.status === "pending") {
    return (
      <div className="flex h-full flex-col items-center justify-center gap-4">
        <div className="h-12 w-12 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
        <p className="text-lg font-medium text-gray-700">
          Discovering businesses...
        </p>
        <p className="text-sm text-gray-400">
          Our AI agents are searching and enriching data
        </p>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Search Results</h1>
          <p className="mt-1 text-sm text-gray-500">
            {total} companies found
          </p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={addToLeads}
            disabled={selected.size === 0}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-40"
          >
            <Plus className="h-4 w-4" />
            Add to Leads ({selected.size})
          </button>
          <button
            onClick={exportResults}
            className="flex items-center gap-2 rounded-lg border border-gray-300 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            <Download className="h-4 w-4" />
            Export
          </button>
        </div>
      </div>

      <div className="rounded-xl bg-white shadow-sm">
        <div className="border-b border-gray-100 px-6 py-3">
          <label className="flex items-center gap-2 text-sm text-gray-500">
            <input
              type="checkbox"
              checked={selected.size === companies.length && companies.length > 0}
              onChange={selectAll}
              className="rounded"
            />
            Select All
          </label>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-12">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
          </div>
        ) : companies.length === 0 ? (
          <div className="py-12 text-center text-sm text-gray-400">
            No results found
          </div>
        ) : (
          <div className="divide-y divide-gray-50">
            {companies.map((company) => (
              <div
                key={company.company_id}
                className="flex items-start gap-4 px-6 py-4 hover:bg-gray-50"
              >
                <input
                  type="checkbox"
                  checked={selected.has(company.company_id)}
                  onChange={() => toggleSelect(company.company_id)}
                  className="mt-1 rounded"
                />
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() =>
                        router.push(
                          `/dashboard/companies/${company.company_id}`
                        )
                      }
                      className="text-sm font-semibold text-gray-900 hover:text-blue-600"
                    >
                      {company.name}
                    </button>
                    {company.enrichment_status === "enriched" && (
                      <span className="flex items-center gap-1 rounded-full bg-green-100 px-2 py-0.5 text-xs text-green-700">
                        <Check className="h-3 w-3" /> Enriched
                      </span>
                    )}
                  </div>
                  <div className="mt-1 flex flex-wrap gap-4 text-xs text-gray-500">
                    {company.city && (
                      <span className="flex items-center gap-1">
                        <MapPin className="h-3 w-3" />
                        {company.city}
                      </span>
                    )}
                    {company.phone_main && (
                      <span className="flex items-center gap-1">
                        <Phone className="h-3 w-3" />
                        {company.phone_main}
                      </span>
                    )}
                    {company.email_main && (
                      <span className="flex items-center gap-1">
                        <Mail className="h-3 w-3" />
                        {company.email_main}
                      </span>
                    )}
                    {company.website_url && (
                      <a
                        href={company.website_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex items-center gap-1 text-blue-500 hover:underline"
                      >
                        <Globe className="h-3 w-3" />
                        Website
                      </a>
                    )}
                  </div>
                </div>
                {company.google_rating && (
                  <div className="flex items-center gap-1 text-sm">
                    <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                    <span className="font-medium">{company.google_rating}</span>
                    <span className="text-xs text-gray-400">
                      ({company.google_review_count})
                    </span>
                  </div>
                )}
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
