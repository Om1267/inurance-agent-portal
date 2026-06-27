import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Search, RefreshCw, Eye, Shield, ChevronLeft, ChevronRight,
  Download, CheckCircle, XCircle, Clock, AlertCircle
} from 'lucide-react';
import api from '../../services/api';
import { formatCurrency, formatDate, getStatusColor } from '../../lib/utils';
import { useAuth } from '../../contexts/AuthContext';
import toast from 'react-hot-toast';

const STATUS_FLOW = ['submitted', 'under_review', 'investigation', 'approved', 'rejected', 'paid'];

export default function ClaimList() {
  const { hasRole } = useAuth();
  const qc = useQueryClient();
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('');
  const [page, setPage] = useState(1);
  const limit = 15;

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['claims', search, status, page],
    queryFn: () =>
      api.get('/claims', { params: { search, status, page, limit } })
         .then((r) => r.data.data),
    keepPreviousData: true,
  });

  const updateStatusMutation = useMutation({
    mutationFn: ({ claim_id, new_status }: { claim_id: string; new_status: string }) =>
      api.put(`/claims/${claim_id}/status`, { status: new_status }),
    onSuccess: () => {
      toast.success('Claim status updated');
      qc.invalidateQueries({ queryKey: ['claims'] });
    },
    onError: () => toast.error('Failed to update status'),
  });

  const handleExcelExport = async () => {
    try {
      const res = await api.get('/claims/export/excel', { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement('a');
      a.href = url;
      a.download = 'claims_export.xlsx';
      a.click();
      toast.success('Excel exported');
    } catch { toast.error('Export failed'); }
  };

  const claims = data?.items || [];
  const total = data?.total || 0;
  const pages = data?.pages || 1;

  const statusIcons: Record<string, any> = {
    submitted: Clock,
    under_review: AlertCircle,
    investigation: Search,
    approved: CheckCircle,
    rejected: XCircle,
    paid: CheckCircle,
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">Claims</h1>
          <p className="text-slate-500 text-sm mt-0.5">{total} total claims</p>
        </div>
        <div className="flex gap-2">
          <button onClick={handleExcelExport} className="btn-ghost text-sm" id="export-claims-excel">
            <Download className="w-4 h-4" /> Export
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="glass-card p-4 flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-48">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
          <input
            id="claim-search"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1); }}
            placeholder="Search by claim ID, policy no, claimee..."
            className="input pl-9"
          />
        </div>
        <select
          id="claim-status-filter"
          value={status}
          onChange={(e) => { setStatus(e.target.value); setPage(1); }}
          className="input w-44"
        >
          <option value="">All Statuses</option>
          {STATUS_FLOW.map((s) => (
            <option key={s} value={s}>{s.replace('_', ' ').toUpperCase()}</option>
          ))}
        </select>
        <button onClick={() => refetch()} className="btn-ghost text-sm">
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      {/* Table */}
      <div className="glass-card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="table-header">
                <th className="px-4 py-3 text-left">Claim ID</th>
                <th className="px-4 py-3 text-left">Policy No.</th>
                <th className="px-4 py-3 text-left">Claimee</th>
                <th className="px-4 py-3 text-left">Type</th>
                <th className="px-4 py-3 text-right">Amount</th>
                <th className="px-4 py-3 text-left">Incident</th>
                <th className="px-4 py-3 text-center">Status</th>
                {hasRole('admin', 'manager') && (
                  <th className="px-4 py-3 text-center">Update Status</th>
                )}
              </tr>
            </thead>
            <tbody>
              {isLoading ? (
                Array.from({ length: 8 }).map((_, i) => (
                  <tr key={i} className="table-row">
                    {Array.from({ length: 7 }).map((_, j) => (
                      <td key={j} className="px-4 py-3">
                        <div className="skeleton h-4 rounded w-full" />
                      </td>
                    ))}
                  </tr>
                ))
              ) : claims.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-4 py-12 text-center text-slate-400">
                    <Shield className="w-10 h-10 mx-auto mb-2 opacity-30" />
                    <p>No claims found</p>
                  </td>
                </tr>
              ) : (
                claims.map((c: any, i: number) => {
                  const Icon = statusIcons[c.status] || Clock;
                  return (
                    <motion.tr
                      key={c.claim_id}
                      initial={{ opacity: 0, y: 4 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.03 }}
                      className="table-row"
                    >
                      <td className="px-4 py-3">
                        <span className="font-mono text-sm font-medium text-brand-600">
                          {c.claim_id}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        <Link
                          to={`/policies/${c.policy_no}`}
                          className="text-sm text-brand-600 hover:underline"
                        >
                          {c.policy_no}
                        </Link>
                      </td>
                      <td className="px-4 py-3 text-sm text-slate-700 dark:text-slate-300">
                        {c.claimee_name}
                      </td>
                      <td className="px-4 py-3">
                        <span className="badge-info capitalize">
                          {c.claim_type?.replace('_', ' ')}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-right text-sm font-medium text-slate-700 dark:text-slate-300">
                        {formatCurrency(c.amount)}
                      </td>
                      <td className="px-4 py-3 text-sm text-slate-500">
                        {formatDate(c.incident_date)}
                      </td>
                      <td className="px-4 py-3 text-center">
                        <span className={`badge ${getStatusColor(c.status)} flex items-center gap-1 w-fit mx-auto`}>
                          <Icon className="w-3 h-3" />
                          {c.status.replace('_', ' ')}
                        </span>
                      </td>
                      {hasRole('admin', 'manager') && (
                        <td className="px-4 py-3 text-center">
                          <select
                            value={c.status}
                            onChange={(e) => updateStatusMutation.mutate({
                              claim_id: c.claim_id,
                              new_status: e.target.value,
                            })}
                            className="text-xs rounded-lg border border-slate-200 dark:border-slate-700
                                       bg-white dark:bg-slate-800 px-2 py-1 cursor-pointer
                                       focus:outline-none focus:ring-1 focus:ring-brand-500"
                          >
                            {STATUS_FLOW.map((s) => (
                              <option key={s} value={s}>{s.replace('_', ' ').toUpperCase()}</option>
                            ))}
                          </select>
                        </td>
                      )}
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
              <button onClick={() => setPage((p) => Math.max(1, p - 1))}
                      disabled={page === 1}
                      className="p-1.5 rounded-lg disabled:opacity-40 hover:bg-slate-100 dark:hover:bg-slate-800"
                      id="claims-prev-page">
                <ChevronLeft className="w-4 h-4" />
              </button>
              <span className="px-3 text-sm text-slate-600">{page} / {pages}</span>
              <button onClick={() => setPage((p) => Math.min(pages, p + 1))}
                      disabled={page === pages}
                      className="p-1.5 rounded-lg disabled:opacity-40 hover:bg-slate-100 dark:hover:bg-slate-800"
                      id="claims-next-page">
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
