import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQuery } from '@tanstack/react-query';
import { ChevronRight, Check, Activity, Shield, Info, ArrowLeft } from 'lucide-react';
import api from '../../services/api';
import toast from 'react-hot-toast';
import { formatCurrency } from '../../lib/utils';

export default function NewPolicy() {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  
  // Step 1 State
  const [memberCount, setMemberCount] = useState(1);
  const [sumInsured, setSumInsured] = useState(500000);

  // Step 2 State (DOBs)
  const [dobs, setDobs] = useState<string[]>(['']);
  const [quotesData, setQuotesData] = useState<any>(null);

  // Step 3 State (Company Selection)
  const [selectedCompany, setSelectedCompany] = useState('');

  // Step 4 State (Details)
  const [startDate, setStartDate] = useState(new Date().toISOString().split('T')[0]);
  const [proposer, setProposer] = useState({ name: '', aadhaar: '', phone: '', email: '' });
  const [members, setMembers] = useState<any[]>([]);

  const { data: siOptions } = useQuery({
    queryKey: ['available-si'],
    queryFn: () => api.get('/quotes/available-si').then(r => r.data.data.sum_insured_options),
  });

  const getQuotesMutation = useMutation({
    mutationFn: (data: any) => api.post('/quotes', data),
    onSuccess: (res) => {
      setQuotesData(res.data.data);
      setStep(3);
    },
    onError: (err: any) => toast.error(err.response?.data?.message || 'Failed to get quotes'),
  });

  const createPolicyMutation = useMutation({
    mutationFn: (data: any) => api.post('/policies', data),
    onSuccess: (res) => {
      toast.success('Policy created successfully!');
      navigate(`/policies/${res.data.data.policy_no}`);
    },
    onError: (err: any) => toast.error(err.response?.data?.message || 'Failed to create policy'),
  });

  const handleStep1Submit = (e: React.FormEvent) => {
    e.preventDefault();
    setDobs(Array(memberCount).fill(''));
    setStep(2);
  };

  const handleStep2Submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (dobs.some(dob => !dob)) {
      toast.error('Please enter Date of Birth for all members');
      return;
    }
    getQuotesMutation.mutate({ si: sumInsured, dobs });
  };

  const handleStep3Submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCompany) {
      toast.error('Please select an insurance company');
      return;
    }
    // Initialize member details array for N-1 dependents
    setMembers(Array(memberCount - 1).fill({ name: '', aadhaar: '', relation: '' }));
    setStep(4);
  };

  const handleStep4Submit = (e: React.FormEvent) => {
    e.preventDefault();
    const today = new Date().toISOString().split('T')[0];
    if (startDate < today) {
      toast.error('Policy start date cannot be in the past');
      return;
    }
    createPolicyMutation.mutate({
      company: selectedCompany,
      sum_insured: sumInsured,
      start_date: startDate,
      proposer_name: proposer.name,
      proposer_aadhaar: proposer.aadhaar,
      proposer_phone: proposer.phone,
      proposer_email: proposer.email,
      proposer_dob: dobs[0], // First DOB is always proposer
      members: members.map((m, i) => ({
        ...m,
        dob: dobs[i + 1] // Remaining DOBs are dependents
      }))
    });
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">Create New Policy</h1>
        <p className="text-slate-500 text-sm mt-0.5">Follow the wizard to generate quotes and issue a policy</p>
      </div>

      <div className="flex items-center gap-2 mb-8 overflow-x-auto pb-2">
        {['Requirements', 'Member Ages', 'Select Quote', 'Final Details'].map((label, idx) => {
          const s = idx + 1;
          return (
            <div key={s} className="flex items-center gap-2 whitespace-nowrap">
              <div className={`w-8 h-8 rounded-full flex items-center justify-center font-bold text-sm flex-shrink-0 ${
                step >= s ? 'bg-brand-600 text-white shadow-md' : 'bg-slate-200 dark:bg-slate-800 text-slate-500'
              }`}>
                {step > s ? <Check className="w-4 h-4" /> : s}
              </div>
              <span className={`text-sm font-medium ${step >= s ? 'text-brand-600 dark:text-brand-400' : 'text-slate-400'}`}>
                {label}
              </span>
              {s < 4 && <div className={`w-12 h-1 mx-2 rounded-full ${step > s ? 'bg-brand-600' : 'bg-slate-200 dark:bg-slate-800'}`} />}
            </div>
          );
        })}
      </div>

      <div className="glass-card p-6 md:p-8">
        
        {/* STEP 1: Basic Requirements */}
        {step === 1 && (
          <form onSubmit={handleStep1Submit} className="space-y-6">
            <h3 className="text-xl font-semibold border-b pb-4 text-slate-800 dark:text-slate-100">
              Basic Requirements
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-2">
                <label className="text-sm font-medium text-slate-700 dark:text-slate-300">Number of Members</label>
                <input
                  type="number"
                  min="1"
                  max="10"
                  value={memberCount}
                  onChange={e => setMemberCount(parseInt(e.target.value) || 1)}
                  className="input text-lg"
                  required
                />
                <p className="text-xs text-slate-500">Include proposer and all dependents.</p>
              </div>
              <div className="space-y-2">
                <label className="text-sm font-medium text-slate-700 dark:text-slate-300">Sum Insured</label>
                <select
                  value={sumInsured}
                  onChange={e => setSumInsured(parseInt(e.target.value))}
                  className="input text-lg font-medium"
                  required
                >
                  {siOptions?.map((si: number) => (
                    <option key={si} value={si}>{formatCurrency(si)}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="flex justify-end pt-4">
              <button type="submit" className="btn-primary px-8">
                Next <ChevronRight className="w-4 h-4 ml-2" />
              </button>
            </div>
          </form>
        )}

        {/* STEP 2: Member Ages */}
        {step === 2 && (
          <form onSubmit={handleStep2Submit} className="space-y-6">
            <h3 className="text-xl font-semibold border-b pb-4 text-slate-800 dark:text-slate-100">
              Member Ages
            </h3>
            <div className="bg-blue-50 dark:bg-blue-900/20 p-4 rounded-xl flex gap-3 text-sm text-blue-800 dark:text-blue-300 mb-6">
              <Info className="w-5 h-5 flex-shrink-0" />
              <p>Enter the Date of Birth for the proposer and all dependents. This will be used to fetch accurate quotes from all insurance providers.</p>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {dobs.map((dob, idx) => (
                <div key={idx} className="space-y-2">
                  <label className="text-sm font-medium text-slate-700 dark:text-slate-300">
                    {idx === 0 ? "Proposer's Date of Birth" : `Dependent ${idx}'s Date of Birth`}
                  </label>
                  <input
                    type="date"
                    value={dob}
                    max={new Date().toISOString().split('T')[0]}
                    onChange={(e) => {
                      const newDobs = [...dobs];
                      newDobs[idx] = e.target.value;
                      setDobs(newDobs);
                    }}
                    className="input"
                    required
                  />
                </div>
              ))}
            </div>

            <div className="flex justify-between pt-6 border-t border-slate-100 dark:border-slate-800">
              <button type="button" onClick={() => setStep(1)} className="btn-ghost">
                <ArrowLeft className="w-4 h-4 mr-2" /> Back
              </button>
              <button type="submit" disabled={getQuotesMutation.isPending} className="btn-primary px-8">
                {getQuotesMutation.isPending ? 'Calculating...' : 'Generate Quotes'} 
                {!getQuotesMutation.isPending && <ChevronRight className="w-4 h-4 ml-2" />}
              </button>
            </div>
          </form>
        )}

        {/* STEP 3: Select Company */}
        {step === 3 && quotesData && (
          <form onSubmit={handleStep3Submit} className="space-y-6">
            <div className="flex justify-between items-center border-b pb-4">
              <h3 className="text-xl font-semibold text-slate-800 dark:text-slate-100">Select Insurance Provider</h3>
              <span className="badge-info text-sm">Sum Insured: {formatCurrency(quotesData.si)}</span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 py-4">
              {Object.entries(quotesData.quotes).map(([company, data]: [string, any]) => (
                <div 
                  key={company}
                  onClick={() => setSelectedCompany(company)}
                  className={`relative p-6 rounded-2xl border-2 cursor-pointer transition-all ${
                    selectedCompany === company 
                      ? 'border-brand-500 bg-brand-50 dark:bg-brand-900/10 shadow-lg scale-[1.02]' 
                      : 'border-slate-200 dark:border-slate-700 hover:border-brand-300 hover:bg-slate-50 dark:hover:bg-slate-800'
                  }`}
                >
                  {selectedCompany === company && (
                    <div className="absolute top-4 right-4 text-brand-500">
                      <Check className="w-6 h-6" />
                    </div>
                  )}
                  <h4 className="text-xl font-bold text-slate-800 dark:text-slate-100 mb-4">
                    {company.replace('_', ' ')}
                  </h4>
                  <div className="space-y-2 mb-6 text-sm text-slate-600 dark:text-slate-400 border-t border-slate-200 dark:border-slate-700 pt-4">
                    {data.members.map((m: any, idx: number) => (
                      <div key={idx} className="flex justify-between">
                        <span>{idx === 0 ? 'Proposer' : `Dep ${idx}`} (Age {m.age})</span>
                        <span>{formatCurrency(m.premium)}</span>
                      </div>
                    ))}
                  </div>
                  <div className="pt-4 border-t border-slate-200 dark:border-slate-700">
                    <p className="text-sm text-slate-500 mb-1">Total Annual Premium</p>
                    <p className="text-3xl font-bold text-brand-600 dark:text-brand-400">
                      {formatCurrency(data.total)}
                    </p>
                  </div>
                </div>
              ))}
            </div>

            <div className="flex justify-between pt-6 border-t border-slate-100 dark:border-slate-800">
              <button type="button" onClick={() => setStep(2)} className="btn-ghost">
                <ArrowLeft className="w-4 h-4 mr-2" /> Back
              </button>
              <button type="submit" disabled={!selectedCompany} className="btn-primary px-8">
                Proceed with {selectedCompany.replace('_', ' ')} <ChevronRight className="w-4 h-4 ml-2" />
              </button>
            </div>
          </form>
        )}

        {/* STEP 4: Final Details */}
        {step === 4 && (
          <form onSubmit={handleStep4Submit} className="space-y-8">
            <div>
              <h3 className="text-xl font-semibold border-b pb-4 text-slate-800 dark:text-slate-100 mb-6">
                Proposer Details
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Full Name</label>
                  <input
                    value={proposer.name}
                    onChange={e => setProposer({...proposer, name: e.target.value})}
                    className="input"
                    required
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Aadhaar Number</label>
                  <input
                    value={proposer.aadhaar}
                    onChange={e => setProposer({...proposer, aadhaar: e.target.value})}
                    className="input"
                    maxLength={12}
                    required
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Mobile Number</label>
                  <input
                    type="tel"
                    value={proposer.phone}
                    onChange={e => setProposer({...proposer, phone: e.target.value})}
                    className="input"
                    required
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Email Address</label>
                  <input
                    type="email"
                    value={proposer.email}
                    onChange={e => setProposer({...proposer, email: e.target.value})}
                    className="input"
                    required
                  />
                </div>
                <div className="space-y-2 md:col-span-2">
                  <label className="text-sm font-medium">Policy Start Date</label>
                  <input
                    type="date"
                    value={startDate}
                    min={new Date().toISOString().split('T')[0]}
                    onChange={e => setStartDate(e.target.value)}
                    className="input"
                    required
                  />
                  <p className="text-xs text-slate-500">End date will automatically be set to 1 year from the start date.</p>
                </div>
              </div>
            </div>

            {members.length > 0 && (
              <div>
                <h3 className="text-xl font-semibold border-b pb-4 text-slate-800 dark:text-slate-100 mb-6">
                  Dependent Details
                </h3>
                <div className="space-y-6">
                  {members.map((m, idx) => (
                    <div key={idx} className="p-4 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900/50">
                      <h4 className="font-medium text-slate-700 dark:text-slate-300 mb-4">Dependent {idx + 1} (DOB: {dobs[idx + 1]})</h4>
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div className="space-y-1.5">
                          <label className="text-xs font-medium">Name</label>
                          <input
                            value={m.name}
                            onChange={(e) => {
                              const newM = [...members];
                              newM[idx].name = e.target.value;
                              setMembers(newM);
                            }}
                            className="input text-sm"
                            required
                          />
                        </div>
                        <div className="space-y-1.5">
                          <label className="text-xs font-medium">Aadhaar</label>
                          <input
                            value={m.aadhaar}
                            onChange={(e) => {
                              const newM = [...members];
                              newM[idx].aadhaar = e.target.value;
                              setMembers(newM);
                            }}
                            className="input text-sm"
                            maxLength={12}
                            required
                          />
                        </div>
                        <div className="space-y-1.5">
                          <label className="text-xs font-medium">Relation to Proposer</label>
                          <select
                            value={m.relation}
                            onChange={(e) => {
                              const newM = [...members];
                              newM[idx].relation = e.target.value;
                              setMembers(newM);
                            }}
                            className="input text-sm"
                            required
                          >
                            <option value="">Select Relation</option>
                            <option value="Spouse">Spouse</option>
                            <option value="Child">Child</option>
                            <option value="Parent">Parent</option>
                            <option value="Other">Other</option>
                          </select>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div className="flex justify-between pt-6 border-t border-slate-100 dark:border-slate-800">
              <button type="button" onClick={() => setStep(3)} className="btn-ghost">
                <ArrowLeft className="w-4 h-4 mr-2" /> Back
              </button>
              <button type="submit" disabled={createPolicyMutation.isPending} className="btn-primary px-8">
                {createPolicyMutation.isPending ? 'Issuing Policy...' : 'Issue Policy'}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
