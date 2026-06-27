import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Users, Search, Plus, Eye, Edit2, Trash2, ChevronLeft, ChevronRight, RefreshCw,
  X, Mail, Phone, MapPin, Calendar, Activity, CreditCard
} from 'lucide-react';
import api from '../../services/api';
import { formatCurrency, formatDate, getInitials } from '../../lib/utils';
import { useAuth } from '../../contexts/AuthContext';
import toast from 'react-hot-toast';

export default function CustomerList() {
  const { hasRole } = useAuth();
  const qc = useQueryClient();
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const limit = 15;

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['customers', search, page],
    queryFn: () =>
      api.get('/customers', { params: { search, page, limit } })
         .then((r) => r.data.data),
    keepPreviousData: true,
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/customers/${id}`),
    onSuccess: () => {
      toast.success('Customer deleted');
      qc.invalidateQueries({ queryKey: ['customers'] });
    },
    onError: () => toast.error('Failed to delete customer'),
  });

  const customers = data?.items || [];
  const total = data?.total || 0;
  const pages = data?.pages || 1;

  const handleDelete = (id: string) => {
    if (window.confirm('Are you sure you want to delete this customer?')) {
      deleteMutation.mutate(id);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">Customers</h1>
          <p className="text-slate-500 text-sm mt-0.5">{total} total customers</p>
        </div>
        {!hasRole('admin') && (
          <button className="btn-primary" onClick={() => toast('New Customer form coming soon!', { icon: '🚧' })}>
            <Plus className="w-4 h-4" /> Add Customer
          </button>
        )}
      </div>

      {/* Filters */}
      <div className="glass-card p-4 flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-48">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
          <input
            id="customer-search"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1); }}
            placeholder="Search by name, email, phone, Aadhaar..."
            className="input pl-9"
          />
        </div>
        <button onClick={() => refetch()} className="btn-ghost text-sm">
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      {/* Grid view of customers */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
        {isLoading ? (
          Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="glass-card p-6 space-y-4">
              <div className="flex items-center gap-4">
                <div className="skeleton w-12 h-12 rounded-full" />
                <div className="space-y-2 flex-1">
                  <div className="skeleton h-4 w-3/4 rounded" />
                  <div className="skeleton h-3 w-1/2 rounded" />
                </div>
              </div>
              <div className="skeleton h-16 w-full rounded-xl" />
            </div>
          ))
        ) : customers.length === 0 ? (
          <div className="col-span-full py-12 text-center text-slate-400 glass-card">
            <Users className="w-10 h-10 mx-auto mb-2 opacity-30" />
            <p>No customers found</p>
          </div>
        ) : (
          customers.map((c: any, i: number) => (
            <motion.div
              key={c.customer_id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              className="glass-card p-6 flex flex-col group relative overflow-hidden"
            >
              {/* Decorative background gradient */}
              <div className="absolute -top-10 -right-10 w-32 h-32 bg-brand-500/10 rounded-full blur-2xl" />
              
              <div className="flex items-start justify-between relative z-10">
                <div className="flex items-center gap-4">
                  <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-brand-500 to-brand-700
                                 flex items-center justify-center text-white font-bold text-lg shadow-md">
                    {getInitials(c.name)}
                  </div>
                  <div>
                    <h3 className="font-semibold text-slate-800 dark:text-slate-100 text-lg leading-tight">
                      {c.name}
                    </h3>
                    <p className="text-xs text-brand-600 dark:text-brand-400 font-medium">
                      ID: {c.customer_id}
                    </p>
                  </div>
                </div>
                
                <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                  <button className="p-1.5 text-slate-400 hover:text-brand-600 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors">
                    <Edit2 className="w-4 h-4" />
                  </button>
                  {hasRole('admin') && (
                    <button onClick={() => handleDelete(c.customer_id)} className="p-1.5 text-slate-400 hover:text-red-500 rounded-lg hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors">
                      <Trash2 className="w-4 h-4" />
                    </button>
                  )}
                </div>
              </div>

              <div className="mt-6 space-y-3 relative z-10">
                <div className="flex items-center gap-3 text-sm text-slate-600 dark:text-slate-300">
                  <Mail className="w-4 h-4 text-slate-400" />
                  <span className="truncate">{c.email}</span>
                </div>
                <div className="flex items-center gap-3 text-sm text-slate-600 dark:text-slate-300">
                  <Phone className="w-4 h-4 text-slate-400" />
                  <span>{c.phone}</span>
                </div>
                {c.aadhaar && (
                  <div className="flex items-center gap-3 text-sm text-slate-600 dark:text-slate-300">
                    <CreditCard className="w-4 h-4 text-slate-400" />
                    <span>**** **** {c.aadhaar.slice(-4)}</span>
                  </div>
                )}
                {c.dob && (
                  <div className="flex items-center gap-3 text-sm text-slate-600 dark:text-slate-300">
                    <Calendar className="w-4 h-4 text-slate-400" />
                    <span>{formatDate(c.dob)}</span>
                  </div>
                )}
              </div>

              <div className="mt-auto pt-6">
                <div className="flex items-center justify-between text-xs font-medium px-3 py-2 bg-slate-50 dark:bg-slate-800/50 rounded-lg border border-slate-100 dark:border-slate-700">
                  <span className="text-slate-500">Joined</span>
                  <span className="text-slate-700 dark:text-slate-300">{formatDate(c.created_at)}</span>
                </div>
              </div>
            </motion.div>
          ))
        )}
      </div>

      {/* Pagination */}
      {pages > 1 && (
        <div className="flex items-center justify-center gap-4 mt-8">
          <button onClick={() => setPage((p) => Math.max(1, p - 1))}
                  disabled={page === 1}
                  className="btn-ghost disabled:opacity-40">
            <ChevronLeft className="w-4 h-4 mr-1" /> Previous
          </button>
          <span className="text-sm font-medium text-slate-600">
            Page {page} of {pages}
          </span>
          <button onClick={() => setPage((p) => Math.min(pages, p + 1))}
                  disabled={page === pages}
                  className="btn-ghost disabled:opacity-40">
            Next <ChevronRight className="w-4 h-4 ml-1" />
          </button>
        </div>
      )}
    </div>
  );
}
