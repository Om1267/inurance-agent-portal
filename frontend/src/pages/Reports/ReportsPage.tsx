import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import {
  BarChart3, TrendingUp, Shield, FileText, Download, RefreshCw, Send
} from 'lucide-react';
import {
  Chart as ChartJS, CategoryScale, LinearScale, BarElement,
  Title, Tooltip, Legend, ArcElement
} from 'chart.js';
import { Bar, Doughnut } from 'react-chartjs-2';
import api from '../../services/api';
import { formatCurrency, formatDate } from '../../lib/utils';
import toast from 'react-hot-toast';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend, ArcElement);

export default function ReportsPage() {
  const { data: revenue, isLoading } = useQuery({
    queryKey: ['revenue-report'],
    queryFn: () => api.get('/reports/revenue').then((r) => r.data.data),
  });

  const { data: renewalData } = useQuery({
    queryKey: ['renewals'],
    queryFn: () => api.get('/reports/renewals?days=30').then((r) => r.data.data),
  });

  const { data: companyData } = useQuery({
    queryKey: ['company-report'],
    queryFn: () => api.get('/reports/company').then((r) => r.data.data),
  });

  const handleExcelExport = async () => {
    try {
      const res = await api.get('/reports/export/revenue/excel', { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement('a'); a.href = url;
      a.download = 'revenue_report.xlsx'; a.click();
      toast.success('Revenue report exported');
    } catch { toast.error('Export failed'); }
  };

  const sendReminder = async (policy_no: string) => {
    try {
      await api.post(`/reports/send-renewal-reminder/${policy_no}`);
      toast.success('Renewal reminder sent!');
    } catch { toast.error('Failed to send reminder'); }
  };

  const companyChart = {
    labels: (companyData?.companies || []).map((c: any) => c._id),
    datasets: [{
      label: 'Policies',
      data: (companyData?.companies || []).map((c: any) => c.count),
      backgroundColor: ['rgba(59,130,246,0.8)', 'rgba(16,185,129,0.8)', 'rgba(245,158,11,0.8)'],
      borderRadius: 6,
    }],
  };

  const metrics = [
    { label: 'Total Policies', value: revenue?.total ?? 0, icon: FileText, color: 'bg-brand-600' },
    { label: 'Active Policies', value: revenue?.active ?? 0, icon: FileText, color: 'bg-emerald-500' },
    { label: 'Expired Policies', value: revenue?.expired ?? 0, icon: FileText, color: 'bg-red-500' },
    { label: 'Total Premium', value: formatCurrency(revenue?.total_premium ?? 0), icon: TrendingUp, color: 'bg-purple-500' },
    { label: 'Monthly Revenue', value: formatCurrency(revenue?.monthly_revenue ?? 0), icon: TrendingUp, color: 'bg-sky-500' },
    { label: 'Total Claims', value: revenue?.total_claims ?? 0, icon: Shield, color: 'bg-amber-500' },
    { label: 'Pending Claims', value: revenue?.pending_claims ?? 0, icon: Shield, color: 'bg-orange-500' },
    { label: 'Claim Amount', value: formatCurrency(revenue?.total_claim_amount ?? 0), icon: Shield, color: 'bg-rose-500' },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">Reports</h1>
          <p className="text-slate-500 text-sm">Analytics & business intelligence</p>
        </div>
        <button onClick={handleExcelExport} className="btn-primary" id="export-revenue-btn">
          <Download className="w-4 h-4" /> Export Revenue Report
        </button>
      </div>

      {/* Metrics grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {metrics.map((m) => (
          <motion.div
            key={m.label}
            whileHover={{ y: -2 }}
            className="glass-card p-5 flex items-center gap-4"
          >
            <div className={`w-10 h-10 rounded-xl ${m.color} flex items-center justify-center flex-shrink-0`}>
              <m.icon className="w-5 h-5 text-white" />
            </div>
            <div>
              <p className="text-xs text-slate-500">{m.label}</p>
              <p className="text-lg font-bold text-slate-800 dark:text-slate-100">{m.value}</p>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-card p-6">
          <h3 className="text-base font-semibold mb-4 text-slate-800 dark:text-slate-100">
            Policies by Company
          </h3>
          <Bar data={companyChart} options={{
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
              y: { grid: { color: 'rgba(148,163,184,0.1)' }, ticks: { color: '#94a3b8' } },
              x: { grid: { display: false }, ticks: { color: '#94a3b8' } },
            },
          }} />
        </div>

        {/* Upcoming renewals */}
        <div className="glass-card p-6">
          <h3 className="text-base font-semibold mb-4 text-slate-800 dark:text-slate-100">
            Upcoming Renewals (30 Days)
          </h3>
          <div className="space-y-2 max-h-72 overflow-y-auto">
            {(renewalData?.policies || []).length === 0 ? (
              <p className="text-slate-400 text-sm py-4 text-center">No policies expiring soon</p>
            ) : (
              (renewalData?.policies || []).map((p: any) => (
                <div key={p.policy_no}
                     className="flex items-center justify-between p-3 rounded-xl
                                bg-red-50/50 dark:bg-red-900/10">
                  <div>
                    <p className="text-sm font-medium text-slate-800 dark:text-slate-200">
                      {p.policy_no}
                    </p>
                    <p className="text-xs text-slate-500">
                      {p.proposer?.name} • {formatDate(p.end_date)}
                    </p>
                  </div>
                  <button
                    onClick={() => sendReminder(p.policy_no)}
                    className="btn-ghost text-xs py-1.5 px-2.5"
                    id={`send-reminder-${p.policy_no}`}
                  >
                    <Send className="w-3 h-3" /> Remind
                  </button>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
