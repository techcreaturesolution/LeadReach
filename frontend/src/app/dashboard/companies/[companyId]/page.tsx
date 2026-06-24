"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  Globe,
  Mail,
  Phone,
  MapPin,
  Star,
  ArrowLeft,
  ExternalLink,
  Users,
  Building2,
} from "lucide-react";
import api from "@/lib/api";

interface Contact {
  contact_id: string;
  first_name: string;
  last_name: string;
  role_title?: string;
  email?: string;
  phone?: string;
}

interface Company {
  company_id: string;
  name: string;
  category_id?: string;
  city?: string;
  state_province?: string;
  country?: string;
  address_full?: string;
  postal_code?: string;
  phone_main?: string;
  phone_secondary?: string;
  email_main?: string;
  email_secondary?: string;
  website_url?: string;
  domain?: string;
  google_place_id?: string;
  google_rating?: number;
  google_review_count?: number;
  business_status?: string;
  description?: string;
  services?: string[];
  products?: string[];
  linkedin_url?: string;
  facebook_url?: string;
  instagram_url?: string;
  twitter_url?: string;
  youtube_url?: string;
  employee_count_range?: string;
  year_founded?: number;
  enrichment_status?: string;
}

export default function CompanyDetailPage() {
  const params = useParams();
  const router = useRouter();
  const companyId = params.companyId as string;
  const [company, setCompany] = useState<Company | null>(null);
  const [contacts, setContacts] = useState<Contact[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get(`/companies/${companyId}`),
      api.get(`/companies/${companyId}/contacts`),
    ])
      .then(([compRes, contRes]) => {
        setCompany(compRes.data);
        setContacts(contRes.data);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [companyId]);

  if (loading) {
    return (
      <div className="flex h-full items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    );
  }

  if (!company) {
    return (
      <div className="py-12 text-center text-sm text-gray-400">
        Company not found
      </div>
    );
  }

  return (
    <div>
      <button
        onClick={() => router.back()}
        className="mb-4 flex items-center gap-1 text-sm text-gray-500 hover:text-gray-900"
      >
        <ArrowLeft className="h-4 w-4" /> Back
      </button>

      <div className="rounded-xl bg-white p-6 shadow-sm">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{company.name}</h1>
            <div className="mt-2 flex flex-wrap gap-4 text-sm text-gray-500">
              {company.city && (
                <span className="flex items-center gap-1">
                  <MapPin className="h-4 w-4" /> {company.city}
                  {company.state_province && `, ${company.state_province}`}
                  {company.country && `, ${company.country}`}
                </span>
              )}
              {company.employee_count_range && (
                <span className="flex items-center gap-1">
                  <Building2 className="h-4 w-4" /> {company.employee_count_range} employees
                </span>
              )}
              {company.year_founded && (
                <span>Founded {company.year_founded}</span>
              )}
            </div>
          </div>
          {company.google_rating && (
            <div className="flex items-center gap-1 rounded-lg bg-yellow-50 px-3 py-2">
              <Star className="h-5 w-5 fill-yellow-400 text-yellow-400" />
              <span className="text-lg font-bold">{company.google_rating}</span>
              <span className="text-sm text-gray-500">
                ({company.google_review_count} reviews)
              </span>
            </div>
          )}
        </div>

        {company.description && (
          <p className="mt-4 text-sm leading-relaxed text-gray-600">
            {company.description}
          </p>
        )}

        <div className="mt-6 grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          <div>
            <h3 className="mb-3 text-sm font-semibold text-gray-900">
              Contact Information
            </h3>
            <div className="space-y-2 text-sm">
              {company.phone_main && (
                <p className="flex items-center gap-2 text-gray-600">
                  <Phone className="h-4 w-4 text-gray-400" />
                  {company.phone_main}
                </p>
              )}
              {company.email_main && (
                <p className="flex items-center gap-2 text-gray-600">
                  <Mail className="h-4 w-4 text-gray-400" />
                  {company.email_main}
                </p>
              )}
              {company.website_url && (
                <a
                  href={company.website_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-2 text-blue-600 hover:underline"
                >
                  <Globe className="h-4 w-4" />
                  {company.domain || company.website_url}
                </a>
              )}
              {company.address_full && (
                <p className="flex items-start gap-2 text-gray-600">
                  <MapPin className="mt-0.5 h-4 w-4 text-gray-400" />
                  {company.address_full}
                </p>
              )}
            </div>
          </div>

          <div>
            <h3 className="mb-3 text-sm font-semibold text-gray-900">
              Social Media
            </h3>
            <div className="space-y-2 text-sm">
              {company.linkedin_url && (
                <a
                  href={company.linkedin_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-2 text-blue-600 hover:underline"
                >
                  <ExternalLink className="h-4 w-4" /> LinkedIn
                </a>
              )}
              {company.facebook_url && (
                <a
                  href={company.facebook_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-2 text-blue-600 hover:underline"
                >
                  <ExternalLink className="h-4 w-4" /> Facebook
                </a>
              )}
              {company.instagram_url && (
                <a
                  href={company.instagram_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-2 text-pink-600 hover:underline"
                >
                  <ExternalLink className="h-4 w-4" /> Instagram
                </a>
              )}
              {company.youtube_url && (
                <a
                  href={company.youtube_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-2 text-red-600 hover:underline"
                >
                  <ExternalLink className="h-4 w-4" /> YouTube
                </a>
              )}
            </div>
          </div>

          {(company.services?.length || company.products?.length) && (
            <div>
              <h3 className="mb-3 text-sm font-semibold text-gray-900">
                Services & Products
              </h3>
              {company.services && company.services.length > 0 && (
                <div className="mb-2 flex flex-wrap gap-1">
                  {company.services.map((s, i) => (
                    <span
                      key={i}
                      className="rounded-full bg-blue-50 px-2.5 py-1 text-xs text-blue-700"
                    >
                      {s}
                    </span>
                  ))}
                </div>
              )}
              {company.products && company.products.length > 0 && (
                <div className="flex flex-wrap gap-1">
                  {company.products.map((p, i) => (
                    <span
                      key={i}
                      className="rounded-full bg-green-50 px-2.5 py-1 text-xs text-green-700"
                    >
                      {p}
                    </span>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {contacts.length > 0 && (
        <div className="mt-6 rounded-xl bg-white p-6 shadow-sm">
          <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-gray-900">
            <Users className="h-5 w-5" /> Contacts
          </h2>
          <div className="divide-y divide-gray-50">
            {contacts.map((contact) => (
              <div
                key={contact.contact_id}
                className="flex items-center justify-between py-3"
              >
                <div>
                  <p className="text-sm font-medium text-gray-900">
                    {contact.first_name} {contact.last_name}
                  </p>
                  {contact.role_title && (
                    <p className="text-xs text-gray-500">{contact.role_title}</p>
                  )}
                </div>
                <div className="flex gap-4 text-sm text-gray-500">
                  {contact.email && (
                    <a
                      href={`mailto:${contact.email}`}
                      className="text-blue-600 hover:underline"
                    >
                      {contact.email}
                    </a>
                  )}
                  {contact.phone && <span>{contact.phone}</span>}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
