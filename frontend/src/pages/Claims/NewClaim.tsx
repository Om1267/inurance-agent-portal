import React, { useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useQuery, useMutation } from '@tanstack/react-query';
import { ShieldAlert, Save, Loader2 } from 'lucide-react';
import api from '../../services/api';
import toast from 'react-hot-toast';
import { formatCurrency } from '../../lib/utils';

export default function NewClaim() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const defaultPolicy = searchParams.get('policy_no') || '';

  const [formData, setFormData] = useState({
    policy_no: defaultPolicy,
    claimee_name: '',
    claim_type: 'hospitalization',
    amount: '',
    incident_date: '',
    description: '',
    hospital_name: '',
    doctor_name: '',
  });

  const { data: policyData, isLoading: isLoadingPolicy } = useQuery({
    queryKey: ['policy-members', formData.policy_no],
    queryFn: () => api.get(`/policies/${formData.policy_no}`).then((r) => r.data.data),
    enabled: formData.policy_no.length >= 5,
    retry: false,
  });

  const availableMembers = policyData 
    ? [policyData.proposer?.name, ...(policyData.insured_members || []).map((m: any) => m.name)].filter(Boolean)
    : [];

  const createClaimMutation = useMutation({
    mutationFn: (data: any) => api.post('/claims', data),
    onSuccess: () => {
      toast.success('Claim filed successfully!');
      navigate('/claims');
    },
    onError: (err: any) => {
      toast.error(err.response?.data?.message || 'Failed to file claim');
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const amt = parseFloat(formData.amount);
    if (policyData && amt > policyData.remaining_sum_insured) {
      toast.error(`Claim amount exceeds remaining sum insured (${formatCurrency(policyData.remaining_sum_insured)})`);
      return;
    }
    createClaimMutation.mutate({
      ...formData,
      amount: amt,
    });
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div className="flex items-center gap-3 border-b border-slate-200 dark:border-slate-800 pb-4">
        <div className="w-12 h-12 rounded-xl bg-red-100 dark:bg-red-900/30 flex items-center justify-center text-red-600 dark:text-red-400">
          <ShieldAlert className="w-6 h-6" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">File New Claim</h1>
          <p className="text-slate-500 text-sm mt-0.5">Submit a claim request for an existing policy</p>
        </div>
      </div>

      <div className="glass-card p-6">
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <label className="text-sm font-medium">Policy Number *</label>
              <input
                value={formData.policy_no}
                onChange={e => setFormData({ ...formData, policy_no: e.target.value })}
                className="input"
                placeholder="e.g. POL-12345"
                required
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-sm font-medium">Claimee Name *</label>
              <div className="relative">
                {isLoadingPolicy ? (
                  <div className="input flex items-center text-slate-500">
                    <Loader2 className="w-4 h-4 animate-spin mr-2" />
                    Fetching members...
                  </div>
                ) : availableMembers.length > 0 ? (
                  <select
                    value={formData.claimee_name}
                    onChange={e => setFormData({ ...formData, claimee_name: e.target.value })}
                    className="input"
                    required
                  >
                    <option value="" disabled>Select a member</option>
                    {availableMembers.map((name: string) => (
                      <option key={name} value={name}>{name}</option>
                    ))}
                  </select>
                ) : (
                  <input
                    value={formData.claimee_name}
                    onChange={e => setFormData({ ...formData, claimee_name: e.target.value })}
                    className="input"
                    placeholder="Enter policy number first"
                    required
                    disabled={formData.policy_no.length < 5}
                  />
                )}
              </div>
            </div>
            <div className="space-y-1.5">
              <label className="text-sm font-medium">Claim Type *</label>
              <select
                value={formData.claim_type}
                onChange={e => setFormData({ ...formData, claim_type: e.target.value })}
                className="input"
                required
              >
                <option value="hospitalization">Hospitalization</option>
                <option value="accident">Accident</option>
                <option value="critical_illness">Critical Illness</option>
                <option value="maternity">Maternity</option>
                <option value="outpatient">Outpatient</option>
                <option value="other">Other</option>
              </select>
            </div>

            <div className="space-y-1.5">
              <label className="text-sm font-medium">Claim Amount (₹) *</label>
              <input
                type="number"
                value={formData.amount}
                onChange={e => setFormData({ ...formData, amount: e.target.value })}
                className="input"
                min="1"
                required
              />
              {policyData && (
                <p className="text-xs text-slate-500 mt-1">
                  Remaining Sum Insured: <span className="font-semibold text-brand-600">{formatCurrency(policyData.remaining_sum_insured)}</span>
                </p>
              )}
            </div>
            <div className="space-y-1.5">
              <label className="text-sm font-medium">Incident Date *</label>
              <input
                type="date"
                value={formData.incident_date}
                onChange={e => setFormData({ ...formData, incident_date: e.target.value })}
                className="input"
                max={new Date().toISOString().split('T')[0]}
                required
              />
            </div>

            <div className="col-span-2 space-y-1.5">
              <label className="text-sm font-medium">Description of Incident *</label>
              <textarea
                value={formData.description}
                onChange={e => setFormData({ ...formData, description: e.target.value })}
                className="input min-h-[100px] resize-none"
                placeholder="Briefly describe what happened..."
                required
              />
            </div>

            <div className="col-span-2 border-t pt-4 mt-2">
              <h4 className="text-sm font-semibold mb-4 text-slate-800 dark:text-slate-200">Hospital Details</h4>
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-1.5">
                  <label className="text-sm font-medium">Hospital Name</label>
                  <input
                    value={formData.hospital_name}
                    onChange={e => setFormData({ ...formData, hospital_name: e.target.value })}
                    className="input"
                    placeholder="Enter hospital name"
                  />
                </div>
                <div className="space-y-1.5">
                  <label className="text-sm font-medium">Attending Doctor</label>
                  <input
                    value={formData.doctor_name}
                    onChange={e => setFormData({ ...formData, doctor_name: e.target.value })}
                    className="input"
                    placeholder="Dr. Name"
                  />
                </div>
              </div>
            </div>
          </div>

          <div className="flex justify-end pt-4">
            <button
              type="submit"
              disabled={createClaimMutation.isPending}
              className="btn-primary"
            >
              <Save className="w-4 h-4 mr-2" />
              {createClaimMutation.isPending ? 'Submitting...' : 'Submit Claim'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
