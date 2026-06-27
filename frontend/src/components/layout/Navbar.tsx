import React from 'react';
import { Bell, Search, Sun, Moon, Command } from 'lucide-react';
import { useTheme } from '../../contexts/ThemeContext';
import { useAuth } from '../../contexts/AuthContext';
import { getInitials } from '../../lib/utils';

interface NavbarProps {
  onSearchOpen?: () => void;
}

export default function Navbar({ onSearchOpen }: NavbarProps) {
  const { theme, toggleTheme } = useTheme();
  const { user } = useAuth();

  return (
    <header className="h-16 border-b border-slate-200 dark:border-slate-700/50
                       bg-white/80 dark:bg-slate-900/80 backdrop-blur-sm
                       flex items-center px-6 gap-4 sticky top-0 z-30">
      {/* Search trigger */}
      <button
        onClick={onSearchOpen}
        id="search-trigger"
        className="flex-1 max-w-md flex items-center gap-3 px-4 py-2
                   bg-slate-100 dark:bg-slate-800 rounded-xl text-sm
                   text-slate-500 dark:text-slate-400 cursor-pointer
                   hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors"
      >
        <Search className="w-4 h-4" />
        <span>Search policies, claims...</span>
        <span className="ml-auto flex items-center gap-1 text-xs bg-white dark:bg-slate-700
                        px-1.5 py-0.5 rounded-md border border-slate-200 dark:border-slate-600">
          <Command className="w-3 h-3" />K
        </span>
      </button>

      <div className="flex items-center gap-2 ml-auto">
        {/* Theme toggle */}
        <button
          id="theme-toggle"
          onClick={toggleTheme}
          className="p-2 rounded-xl text-slate-500 hover:text-slate-700
                     dark:text-slate-400 dark:hover:text-slate-200
                     hover:bg-slate-100 dark:hover:bg-slate-800 transition-all"
        >
          {theme === 'dark' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
        </button>

        {/* Notifications bell */}
        <button
          id="notifications-btn"
          className="relative p-2 rounded-xl text-slate-500 hover:text-slate-700
                     dark:text-slate-400 dark:hover:text-slate-200
                     hover:bg-slate-100 dark:hover:bg-slate-800 transition-all"
        >
          <Bell className="w-5 h-5" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-brand-500" />
        </button>

        {/* Avatar */}
        <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-brand-500 to-brand-700
                       flex items-center justify-center text-white text-xs font-bold
                       shadow-md cursor-pointer">
          {user ? getInitials(user.name) : 'U'}
        </div>
      </div>
    </header>
  );
}
