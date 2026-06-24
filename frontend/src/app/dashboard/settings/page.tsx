"use client";

import { useState } from "react";
import toast from "react-hot-toast";
import { Settings, User, Building2 } from "lucide-react";
import { useAuthStore } from "@/lib/store";

export default function SettingsPage() {
  const user = useAuthStore((s) => s.user);
  const [fullName, setFullName] = useState(user?.full_name || "");

  function handleSave(e: React.FormEvent) {
    e.preventDefault();
    toast.success("Settings saved");
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="flex items-center gap-2 text-2xl font-bold text-gray-900">
          <Settings className="h-6 w-6" /> Settings
        </h1>
      </div>

      <div className="max-w-2xl space-y-6">
        <form
          onSubmit={handleSave}
          className="rounded-xl bg-white p-6 shadow-sm"
        >
          <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-gray-900">
            <User className="h-5 w-5" /> Profile
          </h2>
          <div className="space-y-4">
            <div>
              <label className="mb-1.5 block text-sm font-medium text-gray-700">
                Full Name
              </label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1.5 block text-sm font-medium text-gray-700">
                Email
              </label>
              <input
                type="email"
                value={user?.email || ""}
                disabled
                className="w-full rounded-lg border border-gray-200 bg-gray-50 px-4 py-3 text-sm text-gray-500"
              />
            </div>
            <div>
              <label className="mb-1.5 block text-sm font-medium text-gray-700">
                Role
              </label>
              <input
                type="text"
                value={user?.role || ""}
                disabled
                className="w-full rounded-lg border border-gray-200 bg-gray-50 px-4 py-3 text-sm capitalize text-gray-500"
              />
            </div>
          </div>
          <button
            type="submit"
            className="mt-4 rounded-lg bg-blue-600 px-6 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
          >
            Save Changes
          </button>
        </form>

        <div className="rounded-xl bg-white p-6 shadow-sm">
          <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-gray-900">
            <Building2 className="h-5 w-5" /> Organization
          </h2>
          <p className="text-sm text-gray-500">
            Organization ID: <code className="text-xs">{user?.org_id}</code>
          </p>
        </div>
      </div>
    </div>
  );
}
