// src/components/Sidebar.tsx
import React from 'react';
import { ActiveTab, ResearchProject } from '../types';

interface SidebarProps {
  activeTab: ActiveTab;
  setActiveTab: (tab: ActiveTab) => void;
  isOpenMobile: boolean;
  setIsOpenMobile: (open: boolean) => void;
  onUpgradeClick?: () => void;
  onNewResearchClick: () => void;
  projects?: ResearchProject[];
  onSelectProject?: (project: ResearchProject) => void;
  authUser?: { email: string; name: string } | null;
  onProfileClick?: () => void;
  onLogout?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activeTab,
  setActiveTab,
  isOpenMobile,
  setIsOpenMobile,
  onNewResearchClick,
}) => {
  const handleTabClick = (tab: ActiveTab | string) => {
    if (tab === 'new' || tab === 'dashboard') {
      onNewResearchClick();
    } else {
      setActiveTab(tab as ActiveTab);
    }
    setIsOpenMobile(false);
  };

  const navItems = [
    { id: 'new', label: 'Dashboard', icon: 'home' },
    { id: 'library', label: 'Library', icon: 'auto_stories' },
    { id: 'history', label: 'Projects', icon: 'folder' },
    { id: 'agents', label: 'AI Agents', icon: 'temp_preferences_custom' },
    { id: 'settings', label: 'Settings & Wallet', icon: 'settings' }
  ];

  const sidebarContent = (
    <div className="flex flex-col h-full bg-[#0A0A0A] text-[#E5E7EB] font-sans border-r border-[#1F1F1F]">
      {/* Top Header with 'R' Logo */}
      <div className="p-6 pb-8">
        <div className="w-10 h-10 rounded-xl bg-[#222222] text-[#EEEEEE] flex items-center justify-center font-bold text-[18px]">
          R
        </div>
      </div>

      {/* Main Navigation Menu */}
      <div className="px-3 space-y-1.5 flex-1">
        {navItems.map((item) => {
          // 'new' maps to Dashboard
          // 'settings' maps to Settings & Wallet
          const isActive = activeTab === item.id || (item.id === 'settings' && activeTab === 'settings');

          return (
            <button
              key={item.id}
              onClick={() => handleTabClick(item.id)}
              className={`w-full flex items-center gap-3.5 px-4 py-3 rounded-xl text-left text-[14px] transition-all duration-200 outline-none cursor-pointer ${
                isActive
                  ? 'bg-[#222222] text-[#EDEDED] font-medium'
                  : 'text-[#888888] hover:text-[#CCCCCC] hover:bg-[#1A1A1A]'
              }`}
            >
              <span
                className={`material-symbols-outlined text-[20px] shrink-0 ${
                  isActive ? 'text-[#EDEDED]' : 'text-[#888888]'
                }`}
              >
                {item.icon}
              </span>
              <span className="tracking-wide">{item.label}</span>
            </button>
          );
        })}
      </div>
    </div>
  );

  return (
    <>
      {/* Desktop Sidebar Rail */}
      <aside className="w-[260px] h-screen sticky left-0 top-0 hidden md:flex flex-col shrink-0 z-20">
        {sidebarContent}
      </aside>

      {/* Mobile Sidebar Overlay & Drawer */}
      {isOpenMobile && (
        <div className="fixed inset-0 z-50 md:hidden flex">
          <div
            className="fixed inset-0 bg-black/60 backdrop-blur-xs"
            onClick={() => setIsOpenMobile(false)}
          />
          <div className="relative w-[280px] h-full animate-slide-in-left shadow-2xl">
            {sidebarContent}
          </div>
        </div>
      )}
    </>
  );
};
