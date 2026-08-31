import React, { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { uploadSandboxCall } from '../api';
import {
  X, UploadCloud, FileAudio,
  AlertTriangle, Loader2, Play, Sparkles, RefreshCw
} from 'lucide-react';

interface JudgeSandboxModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: (callId: string) => void;
}

export const JudgeSandboxModal: React.FC<JudgeSandboxModalProps> = ({
  isOpen,
  onClose,
  onSuccess,
}) => {
  const [file, setFile] = useState<File | null>(null);
  const [customerName, setCustomerName] = useState('');
  const [agentName, setAgentName] = useState('');
  const [uploading, setUploading] = useState(false);
  const [progressStage, setProgressStage] = useState<string>('');
  const [error, setError] = useState<string | null>(null);

  const resetState = () => {
    setFile(null);
    setCustomerName('');
    setAgentName('');
    setUploading(false);
    setProgressStage('');
    setError(null);
  };

  const handleClose = () => {
    resetState();
    onClose();
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: { 'audio/*': ['.mp3', '.wav', '.m4a'] },
    maxFiles: 1,
    onDrop: (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        setFile(acceptedFiles[0]);
        setError(null);
        setUploading(false);
        setProgressStage('');
      }
    }
  });

  if (!isOpen) return null;

  const handleUpload = async () => {
    if (!file) {
      setError('Please select an audio recording first.');
      return;
    }

    setUploading(true);
    setError(null);
    setProgressStage('Demuxing stereo channels (Left=Agent, Right=Customer)...');

    const timer1 = setTimeout(() => setProgressStage('Transcribing agent & customer channels with faster-whisper word timestamps...'), 1200);
    const timer2 = setTimeout(() => setProgressStage('Analyzing intent, dual sentiment trajectory, and resolution...'), 2600);
    const timer3 = setTimeout(() => setProgressStage('Verifying citation quotes against transcript with RapidFuzz...'), 4200);

    try {
      const res = await uploadSandboxCall(file, customerName, agentName);
      clearTimeout(timer1);
      clearTimeout(timer2);
      clearTimeout(timer3);
      setProgressStage('Analysis complete with verified citations!');
      setTimeout(() => {
        const cid = res.call_id;
        resetState();
        onSuccess(cid);
        onClose();
      }, 700);
    } catch (e: any) {
      clearTimeout(timer1);
      clearTimeout(timer2);
      clearTimeout(timer3);
      setError(e.response?.data?.detail || e.message || 'Pipeline ingestion error');
      setUploading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40 backdrop-blur-md animate-apple-in">
      <div className="w-full max-w-lg bg-[#faf8f4] border border-[rgba(120,110,95,0.25)] rounded-3xl shadow-2xl overflow-hidden apple-glass space-y-5 p-6">
        
        {/* Header */}
        <div className="flex items-center justify-between border-b border-[rgba(120,110,95,0.12)] pb-4">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-2xl bg-gradient-to-br from-emerald-800 to-emerald-950 flex items-center justify-center shadow-md shadow-emerald-950/20">
              <Sparkles className="w-4 h-4 fill-emerald-200 text-emerald-200" />
            </div>
            <div>
              <h2 className="text-sm font-bold text-stone-900 tracking-tight">Judge's Sandbox Live Ingest</h2>
              <p className="text-xs text-stone-500">Process an unindexed raw call in &lt;25 seconds</p>
            </div>
          </div>
          <button
            onClick={handleClose}
            className="text-stone-400 hover:text-stone-700 p-1.5 rounded-full hover:bg-[#eae5db] transition-all apple-btn-active"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Dropzone Area */}
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-2xl p-6 text-center cursor-pointer transition-all ${
            isDragActive
              ? 'border-emerald-700 bg-emerald-50/80'
              : file
              ? 'border-emerald-600/70 bg-emerald-50/60'
              : 'border-[rgba(120,110,95,0.25)] hover:border-[rgba(120,110,95,0.4)] bg-[#f4f1ea]/80'
          }`}
        >
          <input {...getInputProps()} />
          {file ? (
            <div className="space-y-1.5">
              <FileAudio className="w-9 h-9 text-emerald-700 mx-auto" />
              <p className="text-sm font-semibold text-stone-900">{file.name}</p>
              <p className="text-xs text-stone-500 font-mono">{(file.size / (1024 * 1024)).toFixed(2)} MB</p>
              <p className="text-[11px] text-emerald-800 font-bold">Click or drop to replace file</p>
            </div>
          ) : (
            <div className="space-y-1.5">
              <UploadCloud className="w-9 h-9 text-stone-400 mx-auto" />
              <p className="text-sm font-semibold text-stone-800">Drop raw support recording (.mp3, .wav)</p>
              <p className="text-xs text-stone-500">Stereo 8kHz telephony recording</p>
            </div>
          )}
        </div>

        {/* Replace / Clear File Button if file selected */}
        {file && !uploading && (
          <div className="flex justify-end">
            <button
              onClick={(e) => {
                e.stopPropagation();
                resetState();
              }}
              className="text-[11px] font-bold text-stone-600 hover:text-stone-900 flex items-center gap-1.5 py-1 px-2.5 rounded-lg bg-[#eae5db] hover:bg-[#ded8cb] transition-all"
            >
              <RefreshCw className="w-3 h-3" /> Choose Different File
            </button>
          </div>
        )}

        {/* Optional Metadata Inputs */}
        <div className="grid grid-cols-2 gap-3 text-xs">
          <div>
            <label className="block text-stone-600 font-semibold mb-1">Customer Name (Optional)</label>
            <input
              type="text"
              placeholder="e.g. David Miller"
              value={customerName}
              onChange={(e) => setCustomerName(e.target.value)}
              disabled={uploading}
              className="w-full bg-[#f4f1ea] border border-[rgba(120,110,95,0.2)] rounded-xl px-3 py-2 text-stone-900 placeholder-stone-400 focus:outline-none focus:border-emerald-700"
            />
          </div>
          <div>
            <label className="block text-stone-600 font-semibold mb-1">Representative Name (Optional)</label>
            <input
              type="text"
              placeholder="e.g. Rachel Torres"
              value={agentName}
              onChange={(e) => setAgentName(e.target.value)}
              disabled={uploading}
              className="w-full bg-[#f4f1ea] border border-[rgba(120,110,95,0.2)] rounded-xl px-3 py-2 text-stone-900 placeholder-stone-400 focus:outline-none focus:border-emerald-700"
            />
          </div>
        </div>

        {/* Progress & Error Displays */}
        {uploading && (
          <div className="p-3.5 rounded-2xl bg-amber-50 border border-amber-300/80 flex items-center gap-3">
            <Loader2 className="w-4 h-4 text-amber-700 animate-spin shrink-0" />
            <p className="text-xs text-amber-900 font-semibold leading-tight">
              {progressStage}
            </p>
          </div>
        )}

        {error && (
          <div className="p-3.5 rounded-2xl bg-orange-50 border border-orange-300 flex items-center gap-2.5">
            <AlertTriangle className="w-4 h-4 text-orange-700 shrink-0" />
            <p className="text-xs text-orange-900 font-medium leading-tight">{error}</p>
          </div>
        )}

        {/* Ingest Action Button */}
        <button
          onClick={handleUpload}
          disabled={uploading || !file}
          className="w-full py-3 rounded-full bg-gradient-to-r from-emerald-800 to-emerald-900 hover:from-emerald-700 text-white text-xs font-bold shadow-md shadow-emerald-950/20 transition-all disabled:opacity-40 flex items-center justify-center gap-2 apple-btn-active"
        >
          {uploading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin text-white" />
              <span>Analyzing in Pipeline...</span>
            </>
          ) : (
            <>
              <Play className="w-3.5 h-3.5 fill-white" />
              <span>Run Live Pipeline & Ground Citations</span>
            </>
          )}
        </button>

      </div>
    </div>
  );
};
