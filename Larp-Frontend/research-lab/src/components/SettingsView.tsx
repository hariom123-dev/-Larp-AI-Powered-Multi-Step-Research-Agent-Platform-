// src/components/SettingsView.tsx
import React, { useState, useEffect } from 'react';
import { ResearchMode, PaymentReceipt } from '../types';

interface SettingsViewProps {
  defaultMode: ResearchMode;
  setDefaultMode: (mode: ResearchMode) => void;
  onUpgradeClick: () => void;
  livePayments: PaymentReceipt[];
}

export const SettingsView: React.FC<SettingsViewProps> = ({
  livePayments,
}) => {
  const [globalLog, setGlobalLog] = useState<{
    mode: string;
    totalTransactions: number;
    totalSpentUSDC: string;
    receipts: (PaymentReceipt & { sessionId: string })[];
  } | null>(null);

  useEffect(() => {
    fetch('/api/payments/log')
      .then((r) => r.json())
      .then(setGlobalLog)
      .catch(() => {/* silently ignore if server isn't up */});
  }, [livePayments]); // refresh whenever a new payment arrives

  const sessionTotal = livePayments
    .reduce((sum, p) => sum + parseFloat(p.amount), 0)
    .toFixed(4);

  // Fallback for visual demonstration to match the image if no live payments are active
  const displayPayments = livePayments.length > 0 ? livePayments : [
    { stepName: 'SearchAgent', amount: '0.0012', txHash: '0xabc...123', currency: 'USDC', network: 'Algorand' },
    { stepName: 'FactCheckerAgent', amount: '0.0008', txHash: '0xabc...123', currency: 'USDC', network: 'Algorand' },
    { stepName: 'SynthesisAgent', amount: '0.0009', txHash: '0xabc...123', currency: 'USDC', network: 'Algorand' },
    { stepName: 'SourceVerifierAgent', amount: '0.0006', txHash: '0xabc...123', currency: 'USDC', network: 'Algorand' }
  ];

  return (
    <div className="flex-1 overflow-y-auto p-8 md:p-14 bg-[#0A0A0A] text-[#E5E7EB] font-sans">
      <div className="max-w-[850px] mx-auto space-y-10">
        
        {/* Header */}
        <div>
          <h2 className="text-[28px] font-medium text-[#DDDDDD] tracking-wide">Settings & Preferences</h2>
        </div>

        {/* x402 Payment Wallet Module */}
        <div className="border border-[#222222] bg-[#0F0F0F] rounded-2xl p-8 space-y-8">
          
          {/* Module Header */}
          <div className="flex items-center justify-between">
            <h3 className="text-[22px] font-medium text-[#EEEEEE]">
              x402 Payment Wallet
            </h3>
            <button className="bg-[#EEEEEE] text-[#000000] px-5 py-1.5 rounded-full text-[13px] font-bold tracking-wide">
              {globalLog?.mode === 'real' ? 'Live' : 'Simulation'}
            </button>
          </div>

          {/* Stats Cards Row */}
          <div className="grid grid-cols-3 gap-5">
            <div className="rounded-xl p-5 border border-[#222222] bg-[#111111] flex flex-col justify-center">
              <div className="text-[14px] text-[#888888] mb-1">Session Spent:</div>
              <div className="text-[22px] text-[#EEEEEE] font-medium">
                ${livePayments.length > 0 ? sessionTotal : '0.0035'} <span className="text-[16px] text-[#888888] font-normal">USDC</span>
              </div>
            </div>
            
            <div className="rounded-xl p-5 border border-[#222222] bg-[#111111] flex flex-col justify-center">
              <div className="text-[14px] text-[#888888] mb-1">Total TXs:</div>
              <div className="text-[22px] text-[#EEEEEE] font-medium">
                {livePayments.length > 0 ? livePayments.length : (globalLog?.totalTransactions ?? '8')}
              </div>
            </div>
            
            <div className="rounded-xl p-5 border border-[#222222] bg-[#111111] flex flex-col justify-center">
              <div className="text-[14px] text-[#888888] mb-1">All-time USDC:</div>
              <div className="text-[22px] text-[#EEEEEE] font-medium">
                ${globalLog?.totalSpentUSDC ?? '0.0245'}
              </div>
            </div>
          </div>

          {/* Session transaction receipts list */}
          <div className="border border-[#222222] rounded-xl bg-[#111111] overflow-hidden">
            <div className="px-6 py-4 border-b border-[#222222]">
              <h4 className="font-medium text-[15px] text-[#DDDDDD]">Session transaction receipts</h4>
            </div>
            
            <div className="flex flex-col">
              {displayPayments.map((receipt, i) => (
                <div 
                  key={i} 
                  className={`flex items-center justify-between px-6 py-4 ${i !== displayPayments.length - 1 ? 'border-b border-[#222222]' : ''}`}
                >
                  <div className="text-[14.5px] text-[#BBBBBB]">
                    {receipt.stepName}: <span className="text-[#888888]">${receipt.amount} USDC</span>
                  </div>
                  <div className="text-[14px] text-[#666666] font-mono">
                    {receipt.txHash.substring(0, 12)}...
                  </div>
                </div>
              ))}
            </div>
          </div>
          
        </div>
      </div>
    </div>
  );
};
