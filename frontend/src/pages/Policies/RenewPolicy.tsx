import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Shield, RefreshCw, UserPlus, Trash2, ArrowUpCircle } from 'lucide-react';
import api from '../../services/api';
import toast from 'react-hot-toast';
import { formatCurrency, formatDate, daysUntil } from '../../lib/utils';

export default function RenewPolicy() {
  const { policyNo } = useParams<{ policyNo: string }>();
  const navigate = useNavigate();
  const qc = useQueryClient();

  const [newMember, setNewMember] = useState({ name: '', aadhaar: '', relation: '', dob: '' });
  const [upgradeData, setUpgradeData] = useState({ company: '', sum_insured: 0 });
  const [startDate, setStartDate] = useState(new Date().toISOString().split('T')[0]);

  const { data: policy, isLoading } = useQuery({
    queryKey: ['policy', policyNo],
    queryFn: () => api.get(`/policies/${policyNo}`).then(r => r.data.data),
  });

  const { data: siOptions } = useQuery({
    queryKey: ['available-si'],
    queryFn: () => api.get('/quotes/available-si').then(r => r.data.data.sum_insured_options),
  });

  const addMemberMutation = useMutation({
    mutationFn: (data: any) => api.post(`/policies/${policyNo}/members`, data),
    onSuccess: (res) => {
      toast.success(res.data.message);
      setNewMember({ name: '', aadhaar: '', relation: '', dob: '' });
      qc.invalidateQueries({ queryKey: ['policy', policyNo] });
    },
    onError: (err: any) => toast.error(err.response?.data?.message || 'Failed to add member'),
  });

  const removeMemberMutation = useMutation({
    mutationFn: (index: number) => api.delete(`/policies/${policyNo}/members/${index}`),
    onSuccess: (res) => {
      toast.success(res.data.message);
      qc.invalidateQueries({ queryKey: ['policy', policyNo] });
    },
    onError: (err: any) => toast.error(err.response?.data?.message || 'Failed to remove member'),
  });

  const upgradeMutation = useMutation({
    mutationFn: (data: any) => api.put(`/policies/${policyNo}/upgrade`, data),
    onSuccess: (res) => {
      toast.success(res.data.message);
      setUpgradeData({ company: '', sum_insured: 0 });
      qc.invalidateQueries({ queryKey: ['policy', policyNo] });
    },
    onError: (err: any) => toast.error(err.response?.data?.message || 'Failed to upgrade policy'),
  });

  const renewMutation = useMutation({
    mutationFn: (data: any) => api.post(`/policies/${policyNo}/renew`, data),
    onSuccess: (res) => {
      toast.success(res.data.message);
      navigate(`/policies/${policyNo}`);
    },
    onError: (err: any) => toast.error(err.response?.data?.message || 'Failed to renew policy'),
  });

  if (isLoading) return <div className="p-8 text-center">Loading...</div>;
  if (!policy) return <div className="p-8 text-center text-red-500">Policy not found</div>;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex items-center gap-3 border-b border-slate-200 dark:border-slate-800 pb-4">
        <div className="w-12 h-12 rounded-xl bg-emerald-100 dark:bg-emerald-900/30 flex items-center justify-center text-emerald-600 dark:text-emerald-400">
          <RefreshCw className="w-6 h-6" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">Renew Policy {policyNo}</h1>
          <p className="text-slate-500 text-sm mt-0.5">Modify members, upgrade SI/Company, and renew</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Left Col: Current Details & Renewal Form */}
        <div className="lg:col-span-2 space-y-6">
          <div className="glass-card p-6 bg-brand-50/50 dark:bg-brand-900/10 border-brand-200 dark:border-brand-800">
            <h3 className="font-semibold text-lg border-b border-brand-200 dark:border-brand-800 pb-2 mb-4 text-brand-800 dark:text-brand-300">
              Current Policy Snapshot
            </h3>
            <div className="grid grid-cols-2 gap-4 text-sm mb-4">
              <div>
                <p className="text-slate-500">Company</p>
                <p className="font-semibold text-slate-800 dark:text-slate-200">{policy.company}</p>
              </div>
              <div>
                <p className="text-slate-500">Sum Insured</p>
                <p className="font-semibold text-slate-800 dark:text-slate-200">{formatCurrency(policy.sum_insured)}</p>
              </div>
              <div>
                <p className="text-slate-500">Expiry Date</p>
                <p className="font-semibold text-red-600 dark:text-red-400">{formatDate(policy.end_date)}</p>
              </div>
              <div>
                <p className="text-slate-500">Current Premium</p>
                <p className="font-semibold text-brand-600 dark:text-brand-400">{formatCurrency(policy.premium)}</p>
              </div>
            </div>
            
            <form onSubmit={(e) => { 
              e.preventDefault(); 
              const today = new Date().toISOString().split('T')[0];
              if (startDate < today) {
                toast.error('Renewal start date cannot be in the past');
                return;
              }
              renewMutation.mutate({ start_date: startDate }); 
            }} className="pt-4 border-t border-brand-200 dark:border-brand-800">
              <div className="flex items-end gap-4">
                <div className="flex-1 space-y-1.5">
                  <label className="text-sm font-medium text-slate-700 dark:text-slate-300">New Start Date</label>
                  <input
                    type="date"
                    value={startDate}
                    min={new Date().toISOString().split('T')[0]}
                    onChange={e => setStartDate(e.target.value)}
                    className="input bg-white dark:bg-slate-900"
                    required
                  />
                  <p className="text-xs text-slate-500">End date will be +1 year. Claim history will be cleared.</p>
                </div>
                <button type="submit" disabled={renewMutation.isPending} className="btn-primary py-2.5">
                  <Shield className="w-4 h-4 mr-2" /> Renew Policy
                </button>
              </div>
            </form>
          </div>

          <div className="glass-card p-6">
            <h3 className="font-semibold text-lg border-b pb-2 mb-4 text-slate-800 dark:text-slate-100 flex items-center gap-2">
              <UserPlus className="w-5 h-5 text-brand-500" /> Manage Members
            </h3>
            
            {/* List Members */}
            <div className="space-y-3 mb-6">
              <div className="flex items-center justify-between p-3 rounded-lg bg-slate-50 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700">
                <div>
                  <p className="font-medium text-slate-800 dark:text-slate-200">{policy.proposer.name} (Proposer)</p>
                  <p className="text-xs text-slate-500">Age: {policy.proposer.age}</p>
                </div>
              </div>
              {policy.insured_members?.map((m: any, idx: number) => (
                <div key={idx} className="flex items-center justify-between p-3 rounded-lg bg-slate-50 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700">
                  <div>
                    <p className="font-medium text-slate-800 dark:text-slate-200">{m.name} ({m.relation})</p>
                    <p className="text-xs text-slate-500">Age: {m.age} | Aadhaar: {m.aadhaar}</p>
                  </div>
                  <button onClick={() => removeMemberMutation.mutate(idx)} className="p-1.5 text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-md transition-colors">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>

            {/* Add Member Form */}
            <form onSubmit={(e) => { e.preventDefault(); addMemberMutation.mutate(newMember); }} className="bg-slate-50 dark:bg-slate-800/50 p-4 rounded-xl border border-slate-200 dark:border-slate-700 space-y-4">
              <h4 className="text-sm font-semibold text-slate-700 dark:text-slate-300">Add New Member</h4>
              <div className="grid grid-cols-2 gap-4">
                <input placeholder="Full Name" value={newMember.name} onChange={e => setNewMember({...newMember, name: e.target.value})} className="input text-sm" required />
                <input placeholder="Aadhaar" maxLength={12} value={newMember.aadhaar} onChange={e => setNewMember({...newMember, aadhaar: e.target.value})} className="input text-sm" required />
                <input type="date" value={newMember.dob} max={new Date().toISOString().split('T')[0]} onChange={e => setNewMember({...newMember, dob: e.target.value})} className="input text-sm" required />
                <select value={newMember.relation} onChange={e => setNewMember({...newMember, relation: e.target.value})} className="input text-sm" required>
                  <option value="">Relation</option>
                  <option value="Spouse">Spouse</option>
                  <option value="Child">Child</option>
                  <option value="Parent">Parent</option>
                  <option value="Other">Other</option>
                </select>
              </div>
              <button type="submit" disabled={addMemberMutation.isPending} className="btn-primary w-full text-sm py-2">
                Add Member & Recalculate Premium
              </button>
            </form>
          </div>
        </div>

        {/* Right Col: Upgrade SI / Company */}
        <div className="space-y-6">
          <div className="glass-card p-6">
            <h3 className="font-semibold text-lg border-b pb-2 mb-4 text-slate-800 dark:text-slate-100 flex items-center gap-2">
              <ArrowUpCircle className="w-5 h-5 text-amber-500" /> Port / Upgrade
            </h3>
            <p className="text-xs text-slate-500 mb-4">Change the insurance company or increase the sum insured for this policy. This will recalculate the premium for all existing members.</p>
            
            <form onSubmit={(e) => { 
              e.preventDefault(); 
              if (!upgradeData.company && !upgradeData.sum_insured) {
                toast.error('Select a new company or sum insured');
                return;
              }
              upgradeMutation.mutate({
                company: upgradeData.company || undefined,
                sum_insured: upgradeData.sum_insured || undefined
              });
            }} className="space-y-4">
              <div className="space-y-1.5">
                <label className="text-sm font-medium text-slate-700 dark:text-slate-300">Change Company</label>
                <select 
                  value={upgradeData.company} 
                  onChange={e => setUpgradeData({...upgradeData, company: e.target.value})}
                  className="input"
                >
                  <option value="">Keep Current ({policy.company})</option>
                  <option value="ICICI">ICICI Lombard</option>
                  <option value="NEW_INDIA">New India Assurance</option>
                  <option value="TATA_AIG">Tata AIG</option>
                </select>
              </div>

              <div className="space-y-1.5">
                <label className="text-sm font-medium text-slate-700 dark:text-slate-300">Change Sum Insured</label>
                <select 
                  value={upgradeData.sum_insured} 
                  onChange={e => setUpgradeData({...upgradeData, sum_insured: parseInt(e.target.value)})}
                  className="input"
                >
                  <option value={0}>Keep Current ({formatCurrency(policy.sum_insured)})</option>
                  {siOptions?.filter((si: number) => si > policy.sum_insured).map((si: number) => (
                    <option key={si} value={si}>{formatCurrency(si)}</option>
                  ))}
                </select>
              </div>

              <button type="submit" disabled={upgradeMutation.isPending} className="w-full btn-ghost border border-amber-200 dark:border-amber-800 text-amber-700 dark:text-amber-500 hover:bg-amber-50 dark:hover:bg-amber-900/20">
                Apply Upgrade
              </button>
            </form>
          </div>
        </div>

      </div>
    </div>
  );
}
