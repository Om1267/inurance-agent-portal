import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import {
  FileText, Shield, Users, TrendingUp, AlertCircle,
  CheckCircle, Clock, RefreshCw, ArrowUpRight
} from 'lucide-react';
import {
  Chart as ChartJS, CategoryScale, LinearScale, BarElement,
  Title, Tooltip, Legend, ArcElement, LineElement, PointElement
} from 'chart.js';
import { Bar, Doughnut } from 'react-chartjs-2';
import { Link } from 'react-router-dom';
import api from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { formatCurrency, formatDate, getStatusColor } from '../lib/utils';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend,
                  ArcElement, LineElement, PointElement);

function StatCard({ title, value, subtitle, icon: Icon, color, href }: {
  title: string; value: string | number; subtitle?: string;
  icon: any; color: string; href?: string;
}) {
  const Card = (
    <motion.div
      whileHover={{ y: -2, scale: 1.01 }}
      className="stat-card cursor-pointer group"
    >
      <div className="flex items-start justify-between">
        <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${color}`}>
          <Icon className="w-6 h-6 text-white" />
        </div>
        {href && <ArrowUpRight className="w-4 h-4 text-slate-400 group-hover:text-brand-500 transition-colors" />}
      </div>
      <div>
        <p className="stat-label">{title}</p>
        <p className="stat-value">{value}</p>
        {subtitle && <p className="text-xs text-slate-400 mt-0.5">{subtitle}</p>}
      </div>
    </motion.div>
  );
  return href ? <Link to={href}>{Card}</Link> : Card;
}

function SkeletonCard() {
  return (
    <div className="stat-card">
      <div className="skeleton w-12 h-12 rounded-xl" />
      <div className="space-y-2">
        <div className="skeleton h-3 w-24 rounded" />
        <div className="skeleton h-8 w-16 rounded" />
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const { user, hasRole } = useAuth();

  const { data: statsData, isLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: () => api.get('/reports/dashboard').then((r) => r.data.data),
    refetchInterval: 60000,
  });

  const { data: monthlyData } = useQuery({
    queryKey: ['monthly-report'],
    queryFn: () => api.get('/reports/monthly').then((r) => r.data.data),
  });

  const { data: expiringData } = useQuery({
    queryKey: ['expiring-policies'],
    queryFn: () => api.get('/policies/expiring?days=30').then((r) => r.data.data),
  });

  const policies = statsData?.policies;
  const claims = statsData?.claims;

  // Chart data
  const monthlyChartData = {
    labels: (monthlyData?.monthly || [])
      .slice(0, 6).reverse()
      .map((m: any) => `${m._id.year}-${String(m._id.month).padStart(2, '0')}`),
    datasets: [{
      label: 'Premium Revenue (₹)',
      data: (monthlyData?.monthly || []).slice(0, 6).reverse().map((m: any) => m.revenue),
      backgroundColor: 'rgba(59, 130, 246, 0.8)',
      borderRadius: 6,
    }],
  };

  const companyChartData = {
    labels: (policies?.company_breakdown || []).map((c: any) => c._id),
    datasets: [{
      data: (policies?.company_breakdown || []).map((c: any) => c.count),
      backgroundColor: ['rgba(59,130,246,0.85)', 'rgba(16,185,129,0.85)', 'rgba(245,158,11,0.85)'],
      borderWidth: 0,
    }],
  };

  const cardData = [
    {
      title: 'Total Policies', value: policies?.total ?? 0,
      icon: FileText, color: 'bg-brand-600', href: '/policies',
      subtitle: `${policies?.active ?? 0} active`,
    },
    {
      title: 'Monthly Revenue', value: formatCurrency(policies?.monthly_revenue ?? 0),
      icon: TrendingUp, color: 'bg-emerald-500', href: '/reports',
      subtitle: `${policies?.monthly_count ?? 0} this month`,
    },
    {
      title: 'Total Claims', value: claims?.total ?? 0,
      icon: Shield, color: 'bg-amber-500', href: '/claims',
      subtitle: `${claims?.pending ?? 0} pending`,
    },
    {
      title: 'Expiring Soon', value: statsData?.expiring_soon ?? 0,
      icon: Clock, color: 'bg-red-500', href: '/policies',
      subtitle: 'Next 30 days',
    },
    {
      title: 'Total Premium', value: formatCurrency(policies?.total_premium ?? 0),
      icon: CheckCircle, color: 'bg-purple-500', href: '/reports',
      subtitle: 'All time',
    },
    {
      title: 'Expired Policies', value: policies?.expired ?? 0,
      icon: AlertCircle, color: 'bg-slate-500', href: '/policies',
      subtitle: 'Renewal needed',
    },
  ];

  if (hasRole('admin')) {
    cardData.unshift({
      title: 'Total Agents', value: statsData?.total_agents ?? 0,
      icon: Users, color: 'bg-blue-600', href: '/users',
      subtitle: 'Active agents',
    });
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">
            Dashboard
          </h1>
          <p className="text-slate-500 dark:text-slate-400 text-sm mt-0.5">
            Welcome back, <span className="font-medium text-brand-600">{user?.name}</span> 👋
          </p>
        </div>
        {!hasRole('admin') && (
          <Link to="/policies/new" className="btn-primary" id="dashboard-new-policy">
            <FileText className="w-4 h-4" />
            New Policy
          </Link>
        )}
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        {isLoading
          ? Array.from({ length: 6 }).map((_, i) => <SkeletonCard key={i} />)
          : cardData.map((card) => <StatCard key={card.title} {...card} />)
        }
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Monthly revenue bar chart */}
        <div className="glass-card p-6 col-span-2">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-semibold text-slate-800 dark:text-slate-100">
              Monthly Revenue
            </h3>
            <span className="badge-info">Last 6 months</span>
          </div>
          {monthlyChartData.labels.length > 0 ? (
            <Bar
              data={monthlyChartData}
              options={{
                responsive: true,
                plugins: { legend: { display: false } },
                scales: {
                  y: {
                    grid: { color: 'rgba(148,163,184,0.1)' },
                    ticks: {
                      callback: (val) => `₹${Number(val).toLocaleString('en-IN')}`,
                      color: '#94a3b8',
                    },
                  },
                  x: { grid: { display: false }, ticks: { color: '#94a3b8' } },
                },
              }}
            />
          ) : (
            <div className="h-48 flex items-center justify-center text-slate-400 text-sm">
              No data available
            </div>
          )}
        </div>

        {/* Company distribution doughnut */}
        <div className="glass-card p-6">
          <h3 className="text-base font-semibold text-slate-800 dark:text-slate-100 mb-4">
            Company Distribution
          </h3>
          {companyChartData.labels.length > 0 ? (
            <>
              <Doughnut
                data={companyChartData}
                options={{
                  responsive: true,
                  plugins: { legend: { position: 'bottom' } },
                  cutout: '70%',
                }}
              />
              <div className="mt-4 space-y-2">
                {(policies?.company_breakdown || []).map((c: any, i: number) => (
                  <div key={c._id} className="flex items-center justify-between text-sm">
                    <span className="text-slate-600 dark:text-slate-400">{c._id}</span>
                    <span className="font-medium text-slate-800 dark:text-slate-200">
                      {c.count} ({formatCurrency(c.premium)})
                    </span>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <div className="h-48 flex items-center justify-center text-slate-400 text-sm">
              No data available
            </div>
          )}
        </div>
      </div>

      {/* Expiring policies + Recent claims */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Expiring soon */}
        <div className="glass-card p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-semibold text-slate-800 dark:text-slate-100">
              Expiring Soon
            </h3>
            <Link to="/policies" className="text-sm text-brand-600 hover:text-brand-700">
              View all →
            </Link>
          </div>
          <div className="space-y-3">
            {(expiringData?.policies || []).slice(0, 5).length === 0 ? (
              <p className="text-slate-400 text-sm py-4 text-center">
                No policies expiring in the next 30 days 🎉
              </p>
            ) : (
              (expiringData?.policies || []).slice(0, 5).map((p: any) => (
                <Link
                  key={p.policy_no}
                  to={`/policies/${p.policy_no}`}
                  className="flex items-center justify-between p-3 rounded-xl
                             bg-red-50/50 dark:bg-red-900/10 hover:bg-red-50
                             dark:hover:bg-red-900/20 transition-colors"
                >
                  <div>
                    <p className="text-sm font-medium text-slate-800 dark:text-slate-200">
                      {p.policy_no}
                    </p>
                    <p className="text-xs text-slate-500">{p.proposer?.name} • {p.company}</p>
                  </div>
                  <div className="text-right">
                    <span className="badge-danger">{formatDate(p.end_date)}</span>
                  </div>
                </Link>
              ))
            )}
          </div>
        </div>

        {/* Claims summary */}
        <div className="glass-card p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-semibold text-slate-800 dark:text-slate-100">
              Claims Overview
            </h3>
            <Link to="/claims" className="text-sm text-brand-600 hover:text-brand-700">
              View all →
            </Link>
          </div>
          <div className="grid grid-cols-2 gap-3">
            {[
              { label: 'Total', value: claims?.total ?? 0, color: 'bg-slate-100 dark:bg-slate-800' },
              { label: 'Pending', value: claims?.pending ?? 0, color: 'bg-amber-50 dark:bg-amber-900/20' },
              { label: 'Approved', value: claims?.approved ?? 0, color: 'bg-emerald-50 dark:bg-emerald-900/20' },
              { label: 'Rejected', value: claims?.rejected ?? 0, color: 'bg-red-50 dark:bg-red-900/20' },
            ].map((item) => (
              <div key={item.label} className={`p-4 rounded-xl ${item.color}`}>
                <p className="text-2xl font-bold text-slate-800 dark:text-slate-100">
                  {item.value}
                </p>
                <p className="text-xs text-slate-500 mt-0.5">{item.label}</p>
              </div>
            ))}
          </div>
          <div className="mt-4 p-3 rounded-xl bg-blue-50 dark:bg-blue-900/20">
            <p className="text-sm text-blue-700 dark:text-blue-300">
              Total claim amount: <strong>{formatCurrency(claims?.total_amount ?? 0)}</strong>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
