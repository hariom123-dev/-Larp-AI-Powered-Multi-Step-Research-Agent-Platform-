// src/components/NewResearchView.tsx
import React, { useState, useRef } from 'react';
import { ResearchMode, AttachedFile } from '../types';

interface NewResearchViewProps {
  onSynthesize: (query: string, mode: ResearchMode, attachedFiles: AttachedFile[]) => void;
}

export const NewResearchView: React.FC<NewResearchViewProps> = ({ onSynthesize }) => {
  const [query, setQuery] = useState('');
  const [mode, setMode] = useState<ResearchMode>('quick');
  const [attachedFiles, setAttachedFiles] = useState<AttachedFile[]>([]);
  const [isHoveringDropzone, setIsHoveringDropzone] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleSubmit = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!query.trim()) return;
    onSynthesize(query, mode, attachedFiles);
  };

  const handleSelectSuggested = (suggestedQuery: string) => {
    setQuery(suggestedQuery);
  };

  const handleFileUpload = (files: FileList | null) => {
    if (!files || files.length === 0) return;
    const newFiles: AttachedFile[] = Array.from(files).map((file, idx) => ({
      id: `file-${Date.now()}-${idx}`,
      name: file.name,
      size: `${(file.size / (1024 * 1024)).toFixed(1)} MB`,
      type: file.type || 'document'
    }));
    setAttachedFiles((prev) => [...prev, ...newFiles]);
  };

  const removeFile = (id: string) => {
    setAttachedFiles((prev) => prev.filter((f) => f.id !== id));
  };

  const toggleMode = () => {
    setMode((prev) => (prev === 'quick' ? 'deep' : 'quick'));
  };

  const suggestionChips = [
    { label: 'CRISPR toxicity', query: 'I need a summary of recent advancements in CRISPR toxicity vectors.' },
    { label: 'Solid-state batteries', query: 'I need a summary of recent advancements in solid-state batteries.' },
    { label: 'Solid-state-batteries', query: 'Explain recent breakthroughs in solid-state-batteries.' },
    { label: 'Health-carnotormies', query: 'Summarize the latest clinical insights on health-carnotormies.' },
    { label: 'Solid-state batteries', query: 'Detail the current scaling limits of solid-state batteries.' }
  ];

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setIsHoveringDropzone(true);
      }}
      className="flex-1 flex flex-col items-center justify-center p-6 md:p-12 bg-[#090D16] text-[#E5E7EB] relative"
    >
      {/* Full Screen File Drop Overlay */}
      {isHoveringDropzone && (
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setIsHoveringDropzone(true);
          }}
          onDragLeave={() => setIsHoveringDropzone(false)}
          onDrop={(e) => {
            e.preventDefault();
            setIsHoveringDropzone(false);
            handleFileUpload(e.dataTransfer.files);
          }}
          className="fixed inset-0 bg-[#090D16]/90 border-4 border-dashed border-primary backdrop-blur-xs z-50 flex flex-col items-center justify-center text-center p-6"
        >
          <span className="material-symbols-outlined text-[48px] text-primary mb-3 animate-bounce">
            cloud_upload
          </span>
          <h3 className="font-bold text-[20px] text-white mb-1">Drop Materials Here</h3>
          <p className="text-[13px] text-zinc-400 max-w-sm leading-relaxed">
            Release to instantly attach reference documents.
          </p>
        </div>
      )}

      <div className="w-full max-w-[620px] flex flex-col gap-6 items-center">
        {/* Modern AI Assistant Welcome Header */}
        <h2 className="text-[30px] md:text-[34px] font-medium text-white tracking-tight leading-tight text-center font-sans mb-2">
          What would you like to research?
        </h2>

        {/* Premium Floating Composer */}
        <form
          onSubmit={handleSubmit}
          className="w-full bg-[#0D1525]/30 rounded-2xl border border-[#1F2E49] p-3 flex flex-col focus-within:border-primary/80 focus-within:ring-2 focus-within:ring-primary/10 transition-all shadow-xl"
        >
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSubmit();
              }
            }}
            placeholder="Ask a research question..."
            className="w-full bg-transparent border-none focus:outline-none focus:ring-0 resize-none min-h-[90px] p-2 text-[14.5px] text-white placeholder-zinc-500 font-sans leading-relaxed"
          />

          {/* Attached Files chip list inside composer */}
          {attachedFiles.length > 0 && (
            <div className="flex flex-wrap gap-2 p-2 border-t border-[#1F2E49]/30 mb-2">
              {attachedFiles.map((file) => (
                <div
                  key={file.id}
                  className="flex items-center gap-1.5 bg-[#172237] text-white border border-[#253550] px-2 py-0.5 rounded-md text-[10px]"
                >
                  <span className="material-symbols-outlined text-[12px] text-primary">description</span>
                  <span className="truncate max-w-[120px]">{file.name}</span>
                  <button
                    type="button"
                    onClick={() => removeFile(file.id)}
                    className="hover:text-red-400 ml-1 font-bold outline-none cursor-pointer"
                  >
                    ×
                  </button>
                </div>
              ))}
            </div>
          )}

          {/* Composer Controls Bar */}
          <div className="flex items-center justify-between gap-3 px-1 mt-1">
            <div className="flex items-center gap-2">
              {/* Attach File Button (Paperclip) */}
              <input
                type="file"
                ref={fileInputRef}
                onChange={(e) => handleFileUpload(e.target.files)}
                multiple
                className="hidden"
                accept=".pdf,.csv,.json,.txt,.doc,.docx"
              />
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                className="w-8.5 h-8.5 rounded-full flex items-center justify-center text-zinc-400 hover:text-white bg-[#172237]/40 hover:bg-[#172237] border border-[#253550]/60 transition-colors cursor-pointer outline-none"
                title="Attach Materials"
              >
                <span className="material-symbols-outlined text-[18px]">attach_file</span>
              </button>

              {/* Mode Toggle Button (Contrast/Split Icon) */}
              <button
                type="button"
                onClick={toggleMode}
                className={`w-8.5 h-8.5 rounded-full flex items-center justify-center border transition-all cursor-pointer outline-none ${
                  mode === 'deep'
                    ? 'bg-primary text-white border-primary shadow-sm'
                    : 'text-zinc-400 hover:text-white bg-[#172237]/40 hover:bg-[#172237] border-[#253550]/60'
                }`}
                title={mode === 'deep' ? 'Mode: Deep Dive' : 'Mode: Quick Scan'}
              >
                <span className="material-symbols-outlined text-[18px]">contrast</span>
              </button>
              
              {mode === 'deep' && (
                <span className="text-[10px] font-bold text-primary tracking-wider uppercase ml-1 animate-pulse">
                  Deep search active
                </span>
              )}
            </div>

            {/* Submit Action Button (Circular Up Arrow) */}
            <button
              type="submit"
              disabled={!query.trim()}
              className={`w-9.5 h-9.5 rounded-full flex items-center justify-center transition-all cursor-pointer shadow-md shrink-0 outline-none ${
                query.trim()
                  ? 'bg-primary text-white hover:bg-blue-600 scale-100'
                  : 'bg-zinc-800 text-zinc-600 cursor-not-allowed'
              }`}
            >
              <span className="material-symbols-outlined text-[18px] font-bold">arrow_upward</span>
            </button>
          </div>
        </form>

        {/* Centered Suggested Chips matching the mockup exact items */}
        <div className="flex flex-wrap gap-2 justify-center max-w-[580px] mt-2">
          {suggestionChips.map((chip, idx) => (
            <button
              key={`${chip.label}-${idx}`}
              type="button"
              onClick={() => handleSelectSuggested(chip.query)}
              className="px-4 py-1.5 rounded-full border border-[#1F2E49]/60 bg-[#0D1525]/10 hover:bg-[#131E35] text-[11.5px] text-[#8A8F98] hover:text-white transition-all cursor-pointer outline-none"
            >
              {chip.label}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};
