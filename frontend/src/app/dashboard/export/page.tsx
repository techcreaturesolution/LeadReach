"use client";

import { useState } from "react";
import toast from "react-hot-toast";
import { Download, FileSpreadsheet } from "lucide-react";
import api from "@/lib/api";

export default function ExportPage() {
  const [format, setFormat] = useState<"xlsx" | "csv">("xlsx");
  const [exporting, setExporting] = useState(false);

  async function handleExport() {
    setExporting(true);
    try {
      const response = await api.post(
        "/export",
        { format },
        { responseType: "blob" }
      );
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const a = document.createElement("a");
      a.href = url;
      a.download = `leadreach_export.${format}`;
      a.click();
      window.URL.revokeObjectURL(url);
      toast.success("Export downloaded");
    } catch {
      toast.error("Export failed");
    }
    setExporting(false);
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="flex items-center gap-2 text-2xl font-bold text-gray-900">
          <Download className="h-6 w-6" /> Export Data
        </h1>
        <p className="mt-1 text-sm text-gray-500">
          Export your leads and company data to Excel or CSV
        </p>
      </div>

      <div className="max-w-lg rounded-xl bg-white p-6 shadow-sm">
        <div className="mb-6">
          <label className="mb-2 block text-sm font-medium text-gray-700">
            Export Format
          </label>
          <div className="flex gap-4">
            <label className="flex cursor-pointer items-center gap-3 rounded-lg border border-gray-200 p-4 has-[:checked]:border-blue-500 has-[:checked]:bg-blue-50">
              <input
                type="radio"
                name="format"
                value="xlsx"
                checked={format === "xlsx"}
                onChange={() => setFormat("xlsx")}
              />
              <div>
                <p className="text-sm font-medium text-gray-900">Excel (XLSX)</p>
                <p className="text-xs text-gray-500">
                  Formatted with headers, alternating rows
                </p>
              </div>
              <FileSpreadsheet className="ml-auto h-8 w-8 text-green-600" />
            </label>
            <label className="flex cursor-pointer items-center gap-3 rounded-lg border border-gray-200 p-4 has-[:checked]:border-blue-500 has-[:checked]:bg-blue-50">
              <input
                type="radio"
                name="format"
                value="csv"
                checked={format === "csv"}
                onChange={() => setFormat("csv")}
              />
              <div>
                <p className="text-sm font-medium text-gray-900">CSV</p>
                <p className="text-xs text-gray-500">
                  Universal, compatible with any tool
                </p>
              </div>
              <FileSpreadsheet className="ml-auto h-8 w-8 text-blue-600" />
            </label>
          </div>
        </div>

        <button
          onClick={handleExport}
          disabled={exporting}
          className="flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 py-3 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
        >
          <Download className="h-4 w-4" />
          {exporting ? "Exporting..." : "Download Export"}
        </button>
      </div>
    </div>
  );
}
