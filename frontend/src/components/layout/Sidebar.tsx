import React, { useState, useEffect } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard, FileText, Shield, Users, BarChart3, Bell, Settings,
  ChevronLeft, LogOut, Building2, FileSearch, AlertCircle, ChevronDown
} from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';
import { cn, getInitials } from '../../lib/utils';

const navItems = [
  { label: 'Dashboard', icon: LayoutDashboard, href: '/dashboard', roles: ['admin', 'manager', 'agent', 'customer'] },
  { label: 'Policies', icon: FileText, href: '/policies', roles: ['admin', 'manager', 'agent'] },
  { label: 'Claims', icon: Shield, href: '/claims', roles: ['admin', 'manager', 'agent', 'customer'] },
  { label: 'Customers', icon: Users, href: '/customers', roles: ['admin', 'manager', 'agent'] },
  { label: 'Reports', icon: BarChart3, href: '/reports', roles: ['admin', 'manager'] },
  { label: 'Users', icon: Building2, href: '/users', roles: ['admin'] },
  { label: 'Settings', icon: Settings, href: '/settings', roles: ['admin', 'manager', 'agent'] },
];

export default function Sidebar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [collapsed, setCollapsed] = useState(false);

  const filteredNav = navItems.filter(
    (item) => user && item.roles.includes(user.role)
  );

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <motion.aside
      animate={{ width: collapsed ? 72 : 256 }}
      transition={{ duration: 0.25, ease: 'easeInOut' }}
      className="relative flex flex-col h-full bg-white dark:bg-slate-900
                 border-r border-slate-200 dark:border-slate-700/50
                 shadow-sm overflow-hidden"
    >
      {/* Logo */}
      <div className="flex items-center gap-3 px-4 py-5 border-b border-slate-100 dark:border-slate-700/50">
        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-600 to-brand-500
                       flex items-center justify-center flex-shrink-0 shadow-md">
          <Shield className="w-5 h-5 text-white" />
        </div>
        <AnimatePresence>
          {!collapsed && (
            <motion.div
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -10 }}
              transition={{ duration: 0.15 }}
            >
              <p className="text-sm font-bold text-slate-800 dark:text-slate-100 leading-tight">
                Enterprise
              </p>
              <p className="text-xs text-brand-500 font-medium">Insurance CRM</p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Collapse Toggle */}
      <button
        onClick={() => setCollapsed((c) => !c)}
        className="absolute top-5 -right-3 w-6 h-6 rounded-full bg-white dark:bg-slate-800
                   border border-slate-200 dark:border-slate-700 shadow-sm
                   flex items-center justify-center text-slate-500 hover:text-brand-600
                   transition-colors z-10"
        id="sidebar-toggle"
      >
        <motion.div animate={{ rotate: collapsed ? 180 : 0 }} transition={{ duration: 0.2 }}>
          <ChevronLeft className="w-3.5 h-3.5" />
        </motion.div>
      </button>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 overflow-y-auto space-y-1">
        {filteredNav.map((item) => (
          <NavLink key={item.href} to={item.href} id={`nav-${item.label.toLowerCase()}`}>
            {({ isActive }) => (
              <motion.div
                whileHover={{ x: 2 }}
                whileTap={{ scale: 0.98 }}
                className={cn('sidebar-item', isActive && 'active')}
                title={collapsed ? item.label : undefined}
              >
                <item.icon className="w-5 h-5 flex-shrink-0" />
                <AnimatePresence>
                  {!collapsed && (
                    <motion.span
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      exit={{ opacity: 0 }}
                      transition={{ duration: 0.1 }}
                      className="truncate"
                    >
                      {item.label}
                    </motion.span>
                  )}
                </AnimatePresence>
              </motion.div>
            )}
          </NavLink>
        ))}
      </nav>

      {/* User Profile */}
      <div className="px-3 pb-4 border-t border-slate-100 dark:border-slate-700/50 pt-3">
        <div className={cn(
          'flex items-center gap-3 p-2 rounded-xl',
          'hover:bg-slate-50 dark:hover:bg-slate-800 cursor-pointer transition-colors'
        )}>
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-500 to-brand-700
                         flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
            {user ? getInitials(user.name) : 'U'}
          </div>
          <AnimatePresence>
            {!collapsed && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="flex-1 min-w-0"
              >
                <p className="text-xs font-semibold text-slate-700 dark:text-slate-200 truncate">
                  {user?.name}
                </p>
                <p className="text-xs text-slate-400 capitalize">{user?.role}</p>
              </motion.div>
            )}
          </AnimatePresence>
          <AnimatePresence>
            {!collapsed && (
              <motion.button
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                onClick={handleLogout}
                id="logout-btn"
                className="p-1.5 rounded-lg text-slate-400 hover:text-red-500
                           hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors"
                title="Logout"
              >
                <LogOut className="w-4 h-4" />
              </motion.button>
            )}
          </AnimatePresence>
        </div>
      </div>
    </motion.aside>
  );
}
