// src/components/Sidebar.tsx
import React from 'react';
import { ActiveTab, ResearchProject } from '../types';

interface SidebarProps {
  activeTab: ActiveTab;
  setActiveTab: (tab: ActiveTab) => void;
  isOpenMobile: boolean;
  setIsOpenMobile: (open: boolean) => void;
  onUpgradeClick: () => void;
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
  projects = [],
  onSelectProject
}) => {
  const handleTabClick = (tab: ActiveTab) => {
    if (tab === 'new') {
      onNewResearchClick();
    } else {
      setActiveTab(tab);
    }
    setIsOpenMobile(false);
  };

  const handleRecentClick = (project: ResearchProject) => {
    if (onSelectProject) {
      onSelectProject(project);
    }
    setIsOpenMobile(false);
  };

  const bottomNavItems: { id: ActiveTab; label: string; icon: string }[] = [
    { id: 'library', label: 'Library', icon: 'book' },
    { id: 'history', label: 'History', icon: 'history' },
    { id: 'settings', label: 'Settings', icon: 'settings' }
  ];

  // Show last 6 recent threads in sidebar
  const recentProjects = projects.slice(0, 6);

  const sidebarContent = (
    <div className="flex flex-col h-full bg-[#000000] text-[#E5E7EB] font-sans border-r border-zinc-900">
      {/* Top Header with Collapse Icon only */}
      <div className="p-4 pt-6 pb-2 flex items-center justify-end">
        <button
          onClick={() => setIsOpenMobile(false)}
          className="text-zinc-500 hover:text-white p-1 rounded-md transition-colors cursor-pointer outline-none flex items-center justify-center"
          title="Close Sidebar"
        >
          <span className="material-symbols-outlined text-[18px]">keyboard_tab</span>
        </button>
      </div>

      {/* Primary Action (New Research Button) - Clean Outlined Style */}
      <div className="px-3 mb-2.5">
        <button
          onClick={() => handleTabClick('new')}
          className="w-full flex items-center gap-2.5 px-3.5 py-2.5 rounded-lg bg-zinc-950/60 hover:bg-zinc-900 border border-zinc-800/80 hover:border-zinc-700/80 text-zinc-300 hover:text-white font-medium text-[13px] transition-all duration-200 text-left outline-none cursor-pointer group shadow-xs"
        >
          <span className="material-symbols-outlined text-[16px] text-zinc-400 group-hover:text-white transition-colors">add</span>
          <span>New Research</span>
        </button>
      </div>

      {/* Scrollable Recent Threads Body (Centered Section) */}
      <div className="flex-1 overflow-y-auto px-2 space-y-4 scrollbar-none pb-4">
        {recentProjects.length > 0 && (
          <div className="space-y-1">
            <div className="px-3.5 mb-1.5">
              <span className="text-[10px] uppercase font-bold tracking-wider text-zinc-500">Recent Threads</span>
            </div>
            <div className="space-y-0.5">
              {recentProjects.map((project) => {
                const isProjectActive = activeTab === 'chat' && project.id === projects.find((p) => p.title === project.title)?.id;
                return (
                  <button
                    key={project.id}
                    onClick={() => handleRecentClick(project)}
                    className={`w-full text-left text-[13px] py-2 px-3.5 transition-all duration-200 outline-none cursor-pointer block whitespace-normal break-words leading-snug rounded-lg ${
                      isProjectActive
                        ? 'text-white font-semibold bg-zinc-900/60 border border-zinc-800/40'
                        : 'text-[#8A8F98] hover:text-white hover:bg-zinc-900/30'
                    }`}
                  >
                    {project.title}
                  </button>
                );
              })}
            </div>
          </div>
        )}
      </div>

      {/* Main Navigation Menu pinned at the bottom left */}
      <div className="p-2 border-t border-zinc-900/80 bg-zinc-950/20 space-y-1 shrink-0">
        {bottomNavItems.map((item) => {
          const isActive =
            item.id === 'library'
              ? activeTab === 'library' || activeTab === 'bibliography'
              : activeTab === item.id;

          return (
            <button
              key={item.id}
              onClick={() => handleTabClick(item.id)}
              className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-left text-[13px] transition-all duration-200 outline-none cursor-pointer ${
                isActive
                  ? 'bg-zinc-900/80 border border-zinc-800/60 text-white font-medium shadow-xs'
                  : 'text-zinc-400 hover:text-zinc-200 hover:bg-zinc-900/30'
              }`}
            >
              <span
                className={`material-symbols-outlined text-[18px] shrink-0 text-zinc-500 ${
                  isActive ? 'text-primary' : ''
                }`}
              >
                {item.icon}
              </span>
              <span className="truncate">{item.label}</span>
            </button>
          );
        })}
      </div>
    </div>
  );

  return (
    <>
      {/* Desktop Sidebar Rail */}
      <aside className="w-[240px] h-screen sticky left-0 top-0 hidden md:flex flex-col shrink-0 z-20 overflow-hidden shadow-xl">
        {sidebarContent}
      </aside>

      {/* Mobile Sidebar Overlay & Drawer */}
      {isOpenMobile && (
        <div className="fixed inset-0 z-50 md:hidden flex">
          <div
            className="fixed inset-0 bg-black/60 backdrop-blur-xs"
            onClick={() => setIsOpenMobile(false)}
          />
          <aside className="relative w-[240px] h-full flex flex-col z-10 shadow-2xl">
            {sidebarContent}
          </aside>
        </div>
      )}
    </>
  );
};
