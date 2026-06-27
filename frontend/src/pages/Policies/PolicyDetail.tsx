import React from 'react';
import { useParams, Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { FileText, Download, Edit2, Shield, AlertCircle, Clock, CheckCircle, User } from 'lucide-react';
import api from '../../services/api';
import { formatCurrency, formatDate, getStatusColor, daysUntil } from '../../lib/utils';
import { useAuth } from '../../contexts/AuthContext';
import toast from 'react-hot-toast';

export default function PolicyDetail() {
  const { policyNo } = useParams<{ policyNo: string }>();
  const { hasRole } = useAuth();

  const { data: policy, isLoading } = useQuery({
    queryKey: ['policy', policyNo],
    queryFn: () => api.get(`/policies/${policyNo}`).then(r => r.data.data),
  });

  const handlePDFExport = async () => {
    try {
      const res = await api.get(`/policies/${policyNo}/export/pdf`, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement('a'); a.href = url;
      a.download = `policy_${policyNo}.pdf`; a.click();
      toast.success('PDF downloaded');
    } catch { toast.error('Failed to export PDF'); }
  };

  if (isLoading) return <div className="p-8 text-center">Loading policy details...</div>;
  if (!policy) return <div className="p-8 text-center text-red-500">Policy not found</div>;

  const days = daysUntil(policy.end_date);
  const expiring = days <= 30 && days > 0;

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">
              Policy {policy.policy_no}
            </h1>
            <span className={getStatusColor(policy.status)}>{policy.status.toUpperCase()}</span>
          </div>
          <p className="text-slate-500 text-sm mt-1">{policy.company}</p>
        </div>
        <div className="flex gap-2">
          <button onClick={handlePDFExport} className="btn-ghost">
            <Download className="w-4 h-4 mr-2" /> PDF
          </button>
          {!hasRole('admin') && (
            <button className="btn-primary" onClick={() => toast('Edit feature coming soon!')}>
              <Edit2 className="w-4 h-4 mr-2" /> Edit
            </button>
          )}
        </div>
      </div>

      {expiring && (
        <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 p-4 rounded-xl flex items-start gap-3">
          <AlertCircle className="w-5 h-5 text-red-500 mt-0.5" />
          <div>
            <h4 className="text-red-800 dark:text-red-300 font-semibold">Expiring Soon!</h4>
            <p className="text-sm text-red-600 dark:text-red-400">This policy expires in {days} days on {formatDate(policy.end_date)}.</p>
          </div>
          {!hasRole('admin') && (
            <Link to={`/policies/${policyNo}/renew`} className="ml-auto btn-danger text-xs py-1.5">
              Renew Now
            </Link>
          )}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Coverage Details */}
        <div className="glass-card p-6 space-y-4">
          <h3 className="font-semibold text-lg flex items-center gap-2 border-b pb-2">
            <Shield className="w-5 h-5 text-brand-500" /> Coverage Details
          </h3>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <p className="text-slate-500">Sum Insured</p>
              <p className="font-semibold">{formatCurrency(policy.sum_insured)}</p>
            </div>
            <div>
              <p className="text-slate-500">Premium</p>
              <p className="font-semibold text-brand-600">{formatCurrency(policy.premium)}</p>
            </div>
            <div>
              <p className="text-slate-500">Start Date</p>
              <p className="font-semibold">{formatDate(policy.start_date)}</p>
            </div>
            <div>
              <p className="text-slate-500">End Date</p>
              <p className="font-semibold">{formatDate(policy.end_date)}</p>
            </div>
          </div>
        </div>

        {/* Proposer Details */}
        <div className="glass-card p-6 space-y-4">
          <h3 className="font-semibold text-lg flex items-center gap-2 border-b pb-2">
            <User className="w-5 h-5 text-brand-500" /> Proposer
          </h3>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <p className="text-slate-500">Name</p>
              <p className="font-semibold">{policy.proposer?.name}</p>
            </div>
            <div>
              <p className="text-slate-500">Phone</p>
              <p className="font-semibold">{policy.proposer?.contact?.phone}</p>
            </div>
            <div className="col-span-2">
              <p className="text-slate-500">Email</p>
              <p className="font-semibold">{policy.proposer?.contact?.email}</p>
            </div>
          </div>
        </div>

        {/* Claims History */}
        <div className="md:col-span-2 glass-card p-6 space-y-4">
          <div className="flex items-center justify-between border-b pb-2">
            <h3 className="font-semibold text-lg flex items-center gap-2">
              <FileText className="w-5 h-5 text-brand-500" /> Claims History
            </h3>
            {!hasRole('admin') && (
              <Link to={`/claims/new?policy_no=${policyNo}`} className="text-sm text-brand-600 font-medium">
                + File Claim
              </Link>
            )}
          </div>
          {policy.claims && policy.claims.length > 0 ? (
            <div className="space-y-3 mt-4">
              {policy.claims.map((c: any) => (
                <div key={c.claim_id} className="flex items-center justify-between p-3 rounded-lg bg-slate-50 dark:bg-slate-800">
                  <div>
                    <Link to={`/claims/${c.claim_id}`} className="font-medium text-brand-600 hover:underline">{c.claim_id}</Link>
                    <p className="text-xs text-slate-500">{c.claim_type.replace('_', ' ')} • {formatDate(c.incident_date)}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-medium">{formatCurrency(c.amount)}</p>
                    <span className={`text-[10px] uppercase font-bold ${
                      c.status === 'approved' || c.status === 'paid' ? 'text-emerald-500' :
                      c.status === 'rejected' ? 'text-red-500' : 'text-amber-500'
                    }`}>
                      {c.status.replace('_', ' ')}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-slate-500 text-center py-6">No claims filed against this policy.</p>
          )}
        </div>
      </div>
    </div>
  );
}
