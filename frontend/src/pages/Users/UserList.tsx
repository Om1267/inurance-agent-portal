import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  Users, Search, Plus, Trash2, Edit2, Shield, UserCog, Mail, Phone,
  CheckCircle, XCircle
} from 'lucide-react';
import api from '../../services/api';
import { formatDate, getInitials } from '../../lib/utils';
import toast from 'react-hot-toast';

export default function UserList() {
  const qc = useQueryClient();
  const [role, setRole] = useState('');
  
  const { data, isLoading } = useQuery({
    queryKey: ['users', role],
    queryFn: () => api.get('/users', { params: { role } }).then(r => r.data.data),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/users/${id}`),
    onSuccess: () => {
      toast.success('User deleted');
      qc.invalidateQueries({ queryKey: ['users'] });
    },
  });

  const users = data?.items || [];

  const roleColors: Record<string, string> = {
    admin: 'badge-danger',
    manager: 'badge-warning',
    agent: 'badge-info',
    customer: 'badge-success',
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800 dark:text-slate-100">User Management</h1>
          <p className="text-slate-500 text-sm mt-0.5">Manage system access and roles</p>
        </div>
        <button className="btn-primary" onClick={() => toast('User creation modal coming soon!')}>
          <Plus className="w-4 h-4" /> Add User
        </button>
      </div>

      {/* Filters */}
      <div className="glass-card p-4 flex gap-4">
        <select
          value={role}
          onChange={(e) => setRole(e.target.value)}
          className="input w-48"
        >
          <option value="">All Roles</option>
          <option value="admin">Admin</option>
          <option value="manager">Manager</option>
          <option value="agent">Agent</option>
          <option value="customer">Customer</option>
        </select>
      </div>

      {/* Table */}
      <div className="glass-card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="table-header">
                <th className="px-6 py-4 text-left">User</th>
                <th className="px-6 py-4 text-left">Contact</th>
                <th className="px-6 py-4 text-center">Role</th>
                <th className="px-6 py-4 text-center">Status</th>
                <th className="px-6 py-4 text-right">Joined</th>
                <th className="px-6 py-4 text-center">Actions</th>
              </tr>
            </thead>
            <tbody>
              {isLoading ? (
                <tr><td colSpan={6} className="px-6 py-8 text-center text-slate-500">Loading users...</td></tr>
              ) : users.length === 0 ? (
                <tr>
                  <td colSpan={6} className="px-6 py-12 text-center text-slate-400">
                    <UserCog className="w-10 h-10 mx-auto mb-2 opacity-30" />
                    <p>No users found</p>
                  </td>
                </tr>
              ) : (
                users.map((u: any) => (
                  <tr key={u.id} className="table-row">
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-full bg-slate-100 dark:bg-slate-800 flex items-center justify-center text-slate-600 dark:text-slate-300 font-semibold text-sm">
                          {getInitials(u.name)}
                        </div>
                        <div>
                          <p className="font-medium text-slate-800 dark:text-slate-200">{u.name}</p>
                          <p className="text-xs text-slate-500">{u.id}</p>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 space-y-1 text-sm text-slate-600 dark:text-slate-400">
                      <div className="flex items-center gap-2">
                        <Mail className="w-3.5 h-3.5" /> {u.email}
                      </div>
                      {u.phone && (
                        <div className="flex items-center gap-2">
                          <Phone className="w-3.5 h-3.5" /> {u.phone}
                        </div>
                      )}
                    </td>
                    <td className="px-6 py-4 text-center">
                      <span className={roleColors[u.role] || 'badge-neutral'}>
                        {u.role.toUpperCase()}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-center">
                      {u.is_active ? (
                        <span className="inline-flex items-center gap-1 text-emerald-600 text-sm font-medium">
                          <CheckCircle className="w-4 h-4" /> Active
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-red-600 text-sm font-medium">
                          <XCircle className="w-4 h-4" /> Disabled
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4 text-right text-sm text-slate-500">
                      {formatDate(u.created_at)}
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center justify-center gap-2">
                        <button className="p-1.5 text-slate-400 hover:text-brand-600 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-lg">
                          <Edit2 className="w-4 h-4" />
                        </button>
                        <button 
                          onClick={() => window.confirm('Delete user?') && deleteMutation.mutate(u.id)}
                          className="p-1.5 text-slate-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
