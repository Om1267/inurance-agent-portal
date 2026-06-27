import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Command } from 'cmdk';
import { FileText, Shield, Users, BarChart3, LogOut, Settings, Plus } from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';

interface CommandPaletteProps {
  open: boolean;
  onClose: () => void;
}

const commands = [
  { label: 'View Policies', icon: FileText, href: '/policies', group: 'Navigate' },
  { label: 'Create New Policy', icon: Plus, href: '/policies/new', group: 'Actions' },
  { label: 'View Claims', icon: Shield, href: '/claims', group: 'Navigate' },
  { label: 'File New Claim', icon: Plus, href: '/claims/new', group: 'Actions' },
  { label: 'Customers', icon: Users, href: '/customers', group: 'Navigate' },
  { label: 'Reports', icon: BarChart3, href: '/reports', group: 'Navigate' },
  { label: 'Settings', icon: Settings, href: '/settings', group: 'Navigate' },
];

export default function CommandPalette({ open, onClose }: CommandPaletteProps) {
  const navigate = useNavigate();
  const { logout } = useAuth();

  if (!open) return null;

  const runCommand = (href: string) => {
    onClose();
    navigate(href);
  };

  const handleLogout = async () => {
    onClose();
    await logout();
    navigate('/login');
  };

  const groups = [...new Set(commands.map((c) => c.group))];

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center pt-24"
      style={{ background: 'rgba(0,0,0,0.5)', backdropFilter: 'blur(4px)' }}
      onClick={onClose}
    >
      <Command
        className="w-full max-w-lg bg-white dark:bg-slate-900 rounded-2xl shadow-2xl
                   border border-slate-200 dark:border-slate-700 overflow-hidden"
        onClick={(e) => e.stopPropagation()}
        id="command-palette"
      >
        <Command.Input
          placeholder="Search commands..."
          className="w-full px-4 py-3.5 text-sm text-slate-800 dark:text-slate-200
                     placeholder-slate-400 bg-transparent border-b border-slate-200
                     dark:border-slate-700 focus:outline-none"
          autoFocus
        />
        <Command.List className="max-h-80 overflow-y-auto p-2">
          <Command.Empty className="px-4 py-8 text-center text-sm text-slate-400">
            No results found.
          </Command.Empty>

          {groups.map((group) => (
            <Command.Group
              key={group}
              heading={
                <span className="px-3 py-1 text-xs font-semibold text-slate-400 uppercase tracking-wider">
                  {group}
                </span>
              }
            >
              {commands
                .filter((c) => c.group === group)
                .map((cmd) => (
                  <Command.Item
                    key={cmd.href}
                    onSelect={() => runCommand(cmd.href)}
                    className="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm
                               text-slate-700 dark:text-slate-300 cursor-pointer
                               hover:bg-brand-50 dark:hover:bg-brand-900/20
                               hover:text-brand-700 dark:hover:text-brand-300
                               transition-colors data-[selected]:bg-brand-50
                               dark:data-[selected]:bg-brand-900/20"
                    id={`cmd-${cmd.label.toLowerCase().replace(/\s+/g, '-')}`}
                  >
                    <cmd.icon className="w-4 h-4 text-slate-400" />
                    {cmd.label}
                  </Command.Item>
                ))}
            </Command.Group>
          ))}

          <Command.Group
            heading={
              <span className="px-3 py-1 text-xs font-semibold text-slate-400 uppercase tracking-wider">
                Account
              </span>
            }
          >
            <Command.Item
              onSelect={handleLogout}
              className="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm
                         text-red-600 dark:text-red-400 cursor-pointer
                         hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors"
              id="cmd-logout"
            >
              <LogOut className="w-4 h-4" />
              Logout
            </Command.Item>
          </Command.Group>
        </Command.List>

        <div className="px-4 py-2.5 border-t border-slate-200 dark:border-slate-700
                       flex items-center gap-4 text-xs text-slate-400">
          <span>↵ Select</span>
          <span>↑↓ Navigate</span>
          <span>Esc Close</span>
        </div>
      </Command>
    </div>
  );
}
