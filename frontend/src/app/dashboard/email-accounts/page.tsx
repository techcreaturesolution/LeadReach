"use client";

import { useEffect, useState } from "react";
import toast from "react-hot-toast";
import { Users, Plus, Trash2, Mail } from "lucide-react";
import api from "@/lib/api";

interface EmailAccount {
  email_account_id: string;
  provider: string;
  email_address: string;
  is_active: boolean;
  daily_send_limit: number;
  sends_today: number;
}

export default function EmailAccountsPage() {
  const [accounts, setAccounts] = useState<EmailAccount[]>([]);
  const [loading, setLoading] = useState(true);
  const [showSmtp, setShowSmtp] = useState(false);
  const [smtpForm, setSmtpForm] = useState({
    email_address: "",
    smtp_host: "",
    smtp_port: 587,
    smtp_username: "",
    smtp_password: "",
    daily_send_limit: 200,
  });

  useEffect(() => {
    api
      .get("/email-accounts")
      .then(({ data }) => setAccounts(data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  function connectGmail() {
    const clientId = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID;
    if (!clientId) {
      toast.error("Google OAuth not configured");
      return;
    }
    const redirect = `${window.location.origin}/auth/google/email-callback`;
    const url = `https://accounts.google.com/o/oauth2/v2/auth?client_id=${clientId}&redirect_uri=${encodeURIComponent(redirect)}&response_type=code&scope=https://www.googleapis.com/auth/gmail.send+https://www.googleapis.com/auth/userinfo.email&access_type=offline&prompt=consent`;
    window.location.href = url;
  }

  async function addSmtp(e: React.FormEvent) {
    e.preventDefault();
    try {
      const { data } = await api.post("/email-accounts/smtp", smtpForm);
      setAccounts((prev) => [...prev, data]);
      setShowSmtp(false);
      setSmtpForm({
        email_address: "",
        smtp_host: "",
        smtp_port: 587,
        smtp_username: "",
        smtp_password: "",
        daily_send_limit: 200,
      });
      toast.success("SMTP account added");
    } catch {
      toast.error("Failed to add account");
    }
  }

  async function removeAccount(id: string) {
    try {
      await api.delete(`/email-accounts/${id}`);
      setAccounts((prev) => prev.filter((a) => a.email_account_id !== id));
      toast.success("Account removed");
    } catch {
      toast.error("Failed to remove account");
    }
  }

  return (
    <div>
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-gray-900">
            <Users className="h-6 w-6" /> Email Accounts
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            Connect email accounts for sending campaigns
          </p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={connectGmail}
            className="flex items-center gap-2 rounded-lg bg-red-500 px-4 py-2.5 text-sm font-medium text-white hover:bg-red-600"
          >
            <Mail className="h-4 w-4" /> Connect Gmail
          </button>
          <button
            onClick={() => setShowSmtp(true)}
            className="flex items-center gap-2 rounded-lg border border-gray-300 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            <Plus className="h-4 w-4" /> Add SMTP
          </button>
        </div>
      </div>

      {showSmtp && (
        <form
          onSubmit={addSmtp}
          className="mb-6 rounded-xl bg-white p-6 shadow-sm"
        >
          <h2 className="mb-4 text-lg font-semibold text-gray-900">
            Add SMTP Account
          </h2>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <input
              type="email"
              placeholder="Email Address"
              value={smtpForm.email_address}
              onChange={(e) =>
                setSmtpForm({ ...smtpForm, email_address: e.target.value })
              }
              className="rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
              required
            />
            <input
              type="text"
              placeholder="SMTP Host"
              value={smtpForm.smtp_host}
              onChange={(e) =>
                setSmtpForm({ ...smtpForm, smtp_host: e.target.value })
              }
              className="rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
              required
            />
            <input
              type="number"
              placeholder="SMTP Port"
              value={smtpForm.smtp_port}
              onChange={(e) =>
                setSmtpForm({
                  ...smtpForm,
                  smtp_port: parseInt(e.target.value),
                })
              }
              className="rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
              required
            />
            <input
              type="text"
              placeholder="SMTP Username"
              value={smtpForm.smtp_username}
              onChange={(e) =>
                setSmtpForm({ ...smtpForm, smtp_username: e.target.value })
              }
              className="rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
              required
            />
            <input
              type="password"
              placeholder="SMTP Password"
              value={smtpForm.smtp_password}
              onChange={(e) =>
                setSmtpForm({ ...smtpForm, smtp_password: e.target.value })
              }
              className="rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
              required
            />
            <input
              type="number"
              placeholder="Daily Send Limit"
              value={smtpForm.daily_send_limit}
              onChange={(e) =>
                setSmtpForm({
                  ...smtpForm,
                  daily_send_limit: parseInt(e.target.value),
                })
              }
              className="rounded-lg border border-gray-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none"
            />
          </div>
          <div className="mt-4 flex gap-3">
            <button
              type="submit"
              className="rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
            >
              Add Account
            </button>
            <button
              type="button"
              onClick={() => setShowSmtp(false)}
              className="rounded-lg border border-gray-300 px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
            >
              Cancel
            </button>
          </div>
        </form>
      )}

      <div className="rounded-xl bg-white shadow-sm">
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
          </div>
        ) : accounts.length === 0 ? (
          <div className="py-12 text-center text-sm text-gray-400">
            No email accounts connected. Connect Gmail or add SMTP.
          </div>
        ) : (
          <div className="divide-y divide-gray-50">
            {accounts.map((acc) => (
              <div
                key={acc.email_account_id}
                className="flex items-center justify-between px-6 py-4"
              >
                <div className="flex items-center gap-3">
                  <div
                    className={`flex h-10 w-10 items-center justify-center rounded-full ${
                      acc.provider === "gmail"
                        ? "bg-red-100 text-red-600"
                        : "bg-blue-100 text-blue-600"
                    }`}
                  >
                    <Mail className="h-5 w-5" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-gray-900">
                      {acc.email_address}
                    </p>
                    <p className="text-xs text-gray-400">
                      {acc.provider.toUpperCase()} &middot;{" "}
                      {acc.sends_today}/{acc.daily_send_limit} sent today
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  <span
                    className={`rounded-full px-2 py-0.5 text-xs ${
                      acc.is_active
                        ? "bg-green-100 text-green-700"
                        : "bg-gray-100 text-gray-500"
                    }`}
                  >
                    {acc.is_active ? "Active" : "Inactive"}
                  </span>
                  <button
                    onClick={() => removeAccount(acc.email_account_id)}
                    className="rounded p-1 text-gray-400 hover:bg-red-50 hover:text-red-500"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
