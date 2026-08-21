// src/components/UpgradeModal.tsx
import React from 'react';

interface UpgradeModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const UpgradeModal: React.FC<UpgradeModalProps> = ({ isOpen, onClose }) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-black/60 backdrop-blur-xs transition-opacity"
        onClick={onClose}
      />

      {/* Modal Dialog */}
      <div className="relative bg-[#0D1626] rounded-2xl border border-[#1B2536] shadow-2xl max-w-md w-full p-6 z-10 space-y-6 text-[#E5E7EB] animate-fade-in-down">
        <div className="flex justify-between items-start">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-primary/10 border border-primary/25 text-primary flex items-center justify-center">
              <span className="material-symbols-outlined text-[18px]">workspace_premium</span>
            </div>
            <div>
              <h3 className="text-[16px] font-bold text-white leading-none">Upgrade Plan</h3>
              <p className="text-[9px] font-bold uppercase tracking-wider text-zinc-400 mt-1">Academic Lab Tiers</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-zinc-400 hover:text-white p-1 rounded-lg hover:bg-zinc-900 outline-none cursor-pointer"
          >
            <span className="material-symbols-outlined text-[18px]">close</span>
          </button>
        </div>

        <div className="space-y-4">
          {/* Unlocked Plan Block */}
          <div className="p-3.5 rounded-xl bg-zinc-950/20 border border-zinc-900 flex items-center justify-between">
            <div className="space-y-0.5">
              <span className="font-semibold text-[13px] text-zinc-300">Basic Tier</span>
              <p className="text-[10px] text-zinc-500">Quick scan summaries, local history cache</p>
            </div>
            <div className="flex items-center gap-1.5 px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 text-[9px] font-bold uppercase tracking-wider">
              <span className="material-symbols-outlined text-[11px] font-bold">check</span>
              Active
            </div>
          </div>

          {/* Locked Pro Plan Block */}
          <div className="p-4 rounded-xl bg-[#070B13] border border-[#1B2536] space-y-3 relative overflow-hidden">
            <div className="absolute top-0 right-0 p-1.5 bg-amber-500/10 text-amber-500 border-b border-l border-[#1B2536] text-[8px] font-bold uppercase tracking-wider rounded-bl-lg flex items-center gap-1">
              <span className="material-symbols-outlined text-[10px]">lock</span>
              Locked
            </div>

            <div className="space-y-1">
              <div className="flex justify-between items-center">
                <span className="font-bold text-[14px] text-white">Research Pro</span>
                <span className="text-[16px] font-bold text-white">$29 <span className="text-[11px] font-normal text-zinc-500">/ mo</span></span>
              </div>
              <p className="text-[11px] text-zinc-400 leading-relaxed">
                Designed for scholars, university researchers, and lab directors requiring deep agent iterations.
              </p>
            </div>

            <div className="h-px bg-[#1B2536]/60 my-1" />

            <ul className="space-y-2 text-[12px] text-zinc-300">
              <li className="flex items-center gap-2">
                <span className="material-symbols-outlined text-primary text-[15px]">add_task</span>
                Unlimited Deep Dive literature syntheses
              </li>
              <li className="flex items-center gap-2">
                <span className="material-symbols-outlined text-primary text-[15px]">travel_explore</span>
                Real-time Google Search & Tavily grounding
              </li>
              <li className="flex items-center gap-2">
                <span className="material-symbols-outlined text-primary text-[15px]">import_export</span>
                BibTeX, Zotero RIS reference downloads
              </li>
              <li className="flex items-center gap-2">
                <span className="material-symbols-outlined text-primary text-[15px]">upload_file</span>
                Large PDF, CSV & JSON dataset uploads
              </li>
            </ul>
          </div>
        </div>

        <div className="flex gap-3 pt-2">
          <button
            onClick={onClose}
            className="flex-1 py-2 px-3 rounded-lg border border-[#1B2536] hover:border-zinc-700 text-zinc-300 hover:text-white font-bold text-[11px] uppercase tracking-wider transition-colors outline-none cursor-pointer"
          >
            Cancel
          </button>
          <button
            onClick={() => {
              alert('Plan upgraded successfully! Welcome to Research Lab Pro.');
              onClose();
            }}
            className="flex-1 py-2 px-3 rounded-lg bg-primary text-white hover:bg-blue-600 font-bold text-[11px] uppercase tracking-wider transition-colors shadow-md outline-none cursor-pointer flex items-center justify-center gap-1.5"
          >
            <span className="material-symbols-outlined text-[13px] font-bold">lock_open</span>
            Unlock Pro
          </button>
        </div>
      </div>
    </div>
  );
};
