import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Plus, Search, Filter, Download, FileText, RefreshCw,
  ChevronLeft, ChevronRight, Eye, RotateCcw, Trash2, XCircle
} from 'lucide-react';
import api from '../../services/api';
import { formatCurrency, formatDate, getStatusColor, daysUntil } from '../../lib/utils';
import { useAuth } from '../../contexts/AuthContext';
import toast from 'react-hot-toast';

export default function PolicyList() {
  const { hasRole } = useAuth();
  const [search, setSearch] = useState('');
  const [company, setCompany] = useState('');
  const [status, setStatus] = useState('');
  const [page, setPage] = useState(1);
  const limit = 15;

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['policies', search, company, status, page],
    queryFn: () =>
      api.get('/policies', { params: { search, company, status, page, limit } })
         .then((r) => r.data.data),
    keepPreviousData: true,
  });

  const handleExportPDF = async () => {
    try {
      const res = await api.get('/policies/export/pdf', { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement('a');
      a.href = url;
      a.download = 'policies_report.pdf';
      a.click();
      toast.success('PDF exported');
    } catch { toast.error('Export failed'); }
  };

  const handleExportExcel = async () => {
    try {
      const res = await api.get('/policies/export/excel', { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement('a');
      a.href = url;
      a.download = 'policies_export.xlsx';
      a.click();
      toast.success('Excel exported');
    } catch { toast.error('Export failed'); }
  };

  const policies = data?.items || [];
  const total = data?.total || 0;
  const pages = data?.pages || 1;

  const handleClearFilters = () => {
    setSearch('');
    setCompany('');
    setStatus('');
    setPage(1);
    toast.success('Filters cleared');
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">Policies</h1>
          <p className="text-slate-500 text-sm mt-0.5">{total} total policies</p>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={handleExportPDF} className="btn-ghost text-sm" id="export-pdf-btn">
            <Download className="w-4 h-4" /> PDF
          </button>
          <button onClick={handleExportExcel} className="btn-ghost text-sm" id="export-excel-btn">
            <Download className="w-4 h-4" /> Excel
          </button>
          {!hasRole('admin') && (
            <Link to="/policies/new" className="btn-primary" id="new-policy-btn">
              <Plus className="w-4 h-4" /> New Policy
            </Link>
          )}
        </div>
      </div>

      {/* Filters */}
      <div className="glass-card p-4 flex flex-wrap items-center gap-3">
        <div className="relative flex-1 min-w-48">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
          <input
            id="policy-search"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1); }}
            placeholder="Search by policy no, name, phone, email..."
            className="input pl-9"
          />
        </div>
        <select
          id="company-filter"
          value={company}
          onChange={(e) => { setCompany(e.target.value); setPage(1); }}
          className="input w-40"
        >
          <option value="">All Companies</option>
          <option value="ICICI">ICICI</option>
          <option value="NEW_INDIA">New India</option>
          <option value="TATA_AIG">TATA AIG</option>
        </select>
        <select
          id="status-filter"
          value={status}
          onChange={(e) => { setStatus(e.target.value); setPage(1); }}
          className="input w-36"
        >
          <option value="">All Status</option>
          <option value="active">Active</option>
          <option value="expired">Expired</option>
          <option value="cancelled">Cancelled</option>
        </select>
        <button onClick={() => refetch()} className="btn-ghost text-sm" id="refresh-policies">
          <RefreshCw className="w-4 h-4" />
        </button>
        {(search || company || status) && (
          <button
            onClick={handleClearFilters}
            className="btn-ghost text-sm text-red-500 hover:text-red-600 flex items-center gap-1"
            id="clear-policies-filters"
          >
            <XCircle className="w-4 h-4" /> Clear
          </button>
        )}
      </div>

      {/* Table */}
      <div className="glass-card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="table-header">
                <th className="px-4 py-3 text-left">Policy No.</th>
                <th className="px-4 py-3 text-left">Proposer</th>
                <th className="px-4 py-3 text-left">Company</th>
                <th className="px-4 py-3 text-right">Sum Insured</th>
                <th className="px-4 py-3 text-right">Premium</th>
                <th className="px-4 py-3 text-left">Expiry</th>
                <th className="px-4 py-3 text-center">Status</th>
                <th className="px-4 py-3 text-center">Actions</th>
              </tr>
            </thead>
            <tbody>
              {isLoading ? (
                Array.from({ length: 10 }).map((_, i) => (
                  <tr key={i} className="table-row">
                    {Array.from({ length: 8 }).map((_, j) => (
                      <td key={j} className="px-4 py-3">
                        <div className="skeleton h-4 rounded w-full" />
                      </td>
                    ))}
                  </tr>
                ))
              ) : policies.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-4 py-12 text-center text-slate-400">
                    <FileText className="w-10 h-10 mx-auto mb-2 opacity-30" />
                    <p>No policies found</p>
                  </td>
                </tr>
              ) : (
                policies.map((p: any, i: number) => {
                  const days = daysUntil(p.end_date);
                  const expiring = days <= 30 && days > 0;
                  return (
                    <motion.tr
                      key={p.policy_no}
                      initial={{ opacity: 0, y: 4 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.03 }}
                      className="table-row"
                    >
                      <td className="px-4 py-3">
                        <span className="font-mono text-sm font-medium text-brand-600">
                          {p.policy_no}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        <p className="text-sm font-medium text-slate-800 dark:text-slate-200">
                          {p.proposer?.name}
                        </p>
                        <p className="text-xs text-slate-400">{p.proposer?.contact?.phone}</p>
                      </td>
                      <td className="px-4 py-3 text-sm text-slate-600 dark:text-slate-400">
                        {p.company}
                      </td>
                      <td className="px-4 py-3 text-right text-sm font-medium text-slate-700 dark:text-slate-300">
                        {formatCurrency(p.sum_insured)}
                      </td>
                      <td className="px-4 py-3 text-right text-sm text-slate-600 dark:text-slate-400">
                        {formatCurrency(p.premium)}
                      </td>
                      <td className="px-4 py-3">
                        <p className={`text-sm ${expiring ? 'text-red-500 font-semibold' : 'text-slate-600 dark:text-slate-400'}`}>
                          {formatDate(p.end_date)}
                        </p>
                        {expiring && (
                          <p className="text-xs text-red-400">{days} days left</p>
                        )}
                      </td>
                      <td className="px-4 py-3 text-center">
                        <span className={getStatusColor(p.status)}>{p.status}</span>
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex items-center justify-center gap-1">
                          <Link
                            to={`/policies/${p.policy_no}`}
                            className="p-1.5 rounded-lg text-slate-400 hover:text-brand-600
                                       hover:bg-brand-50 dark:hover:bg-brand-900/20 transition-colors"
                            title="View Details"
                          >
                            <Eye className="w-4 h-4" />
                          </Link>
                          {!hasRole('admin') && (
                            <Link
                              to={`/policies/${p.policy_no}/renew`}
                              className="p-1.5 rounded-lg text-slate-400 hover:text-emerald-600
                                         hover:bg-emerald-50 dark:hover:bg-emerald-900/20 transition-colors"
                              title="Renew Policy"
                            >
                              <RotateCcw className="w-4 h-4" />
                            </Link>
                          )}
                        </div>
                      </td>
                    </motion.tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {pages > 1 && (
          <div className="flex items-center justify-between px-4 py-3
                         border-t border-slate-100 dark:border-slate-700/50">
            <p className="text-sm text-slate-500">
              Showing {((page - 1) * limit) + 1}–{Math.min(page * limit, total)} of {total}
            </p>
            <div className="flex items-center gap-1">
              <button
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page === 1}
                className="p-1.5 rounded-lg disabled:opacity-40 hover:bg-slate-100
                           dark:hover:bg-slate-800 transition-colors"
                id="prev-page"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <span className="px-3 py-1 text-sm text-slate-600 dark:text-slate-400">
                {page} / {pages}
              </span>
              <button
                onClick={() => setPage((p) => Math.min(pages, p + 1))}
                disabled={page === pages}
                className="p-1.5 rounded-lg disabled:opacity-40 hover:bg-slate-100
                           dark:hover:bg-slate-800 transition-colors"
                id="next-page"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
