"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import toast from "react-hot-toast";
import { Search, MapPin, Tag, Clock, ExternalLink } from "lucide-react";
import api from "@/lib/api";

interface Category {
  category_id: string;
  name: string;
  slug: string;
  icon?: string;
  subcategories?: Category[];
}

interface SearchHistory {
  search_id: string;
  city: string;
  status: string;
  result_count: number;
  created_at: string;
}

export default function SearchPage() {
  const router = useRouter();
  const [city, setCity] = useState("");
  const [categoryId, setCategoryId] = useState("");
  const [subCategoryId, setSubCategoryId] = useState("");
  const [categories, setCategories] = useState<Category[]>([]);
  const [history, setHistory] = useState<SearchHistory[]>([]);
  const [searching, setSearching] = useState(false);

  useEffect(() => {
    api.get("/categories").then(({ data }) => setCategories(data)).catch(() => {});
    api
      .get("/search/history")
      .then(({ data }) => setHistory(data.searches || []))
      .catch(() => {});
  }, []);

  const selectedCategory = categories.find(
    (c) => c.category_id === categoryId
  );

  async function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    if (!city || !categoryId) {
      toast.error("City and category are required");
      return;
    }
    setSearching(true);
    try {
      const { data } = await api.post("/search", {
        city,
        category_id: categoryId,
        sub_category_id: subCategoryId || undefined,
      });
      toast.success("Search started");
      router.push(`/dashboard/search/${data.search_id}/results`);
    } catch {
      toast.error("Search failed");
    } finally {
      setSearching(false);
    }
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Business Search</h1>
        <p className="mt-1 text-sm text-gray-500">
          Discover businesses by city and category using AI-powered search
        </p>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <form
            onSubmit={handleSearch}
            className="rounded-xl bg-white p-6 shadow-sm"
          >
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <div>
                <label className="mb-1.5 block text-sm font-medium text-gray-700">
                  <MapPin className="mr-1 inline h-4 w-4" />
                  City
                </label>
                <input
                  type="text"
                  placeholder="e.g., New York, London, Mumbai"
                  value={city}
                  onChange={(e) => setCity(e.target.value)}
                  className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
                  required
                />
              </div>
              <div>
                <label className="mb-1.5 block text-sm font-medium text-gray-700">
                  <Tag className="mr-1 inline h-4 w-4" />
                  Category
                </label>
                <select
                  value={categoryId}
                  onChange={(e) => {
                    setCategoryId(e.target.value);
                    setSubCategoryId("");
                  }}
                  className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
                  required
                >
                  <option value="">Select Category</option>
                  {categories.map((cat) => (
                    <option key={cat.category_id} value={cat.category_id}>
                      {cat.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {selectedCategory?.subcategories &&
              selectedCategory.subcategories.length > 0 && (
                <div className="mt-4">
                  <label className="mb-1.5 block text-sm font-medium text-gray-700">
                    Sub-Category (optional)
                  </label>
                  <select
                    value={subCategoryId}
                    onChange={(e) => setSubCategoryId(e.target.value)}
                    className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
                  >
                    <option value="">All</option>
                    {selectedCategory.subcategories.map((sub) => (
                      <option key={sub.category_id} value={sub.category_id}>
                        {sub.name}
                      </option>
                    ))}
                  </select>
                </div>
              )}

            <button
              type="submit"
              disabled={searching}
              className="mt-6 flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 py-3 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
            >
              <Search className="h-4 w-4" />
              {searching ? "Searching..." : "Search Businesses"}
            </button>
          </form>
        </div>

        <div>
          <div className="rounded-xl bg-white p-6 shadow-sm">
            <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-gray-900">
              <Clock className="h-5 w-5" />
              Recent Searches
            </h2>
            {history.length > 0 ? (
              <div className="space-y-3">
                {history.slice(0, 10).map((s) => (
                  <button
                    key={s.search_id}
                    onClick={() =>
                      router.push(
                        `/dashboard/search/${s.search_id}/results`
                      )
                    }
                    className="flex w-full items-center justify-between rounded-lg border border-gray-100 p-3 text-left transition hover:bg-gray-50"
                  >
                    <div>
                      <p className="text-sm font-medium text-gray-900">
                        {s.city}
                      </p>
                      <p className="text-xs text-gray-400">
                        {s.result_count} results
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <span
                        className={`rounded-full px-2 py-0.5 text-xs ${
                          s.status === "completed"
                            ? "bg-green-100 text-green-700"
                            : s.status === "running"
                              ? "bg-yellow-100 text-yellow-700"
                              : "bg-gray-100 text-gray-600"
                        }`}
                      >
                        {s.status}
                      </span>
                      <ExternalLink className="h-3.5 w-3.5 text-gray-400" />
                    </div>
                  </button>
                ))}
              </div>
            ) : (
              <p className="text-sm text-gray-400">No searches yet</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
