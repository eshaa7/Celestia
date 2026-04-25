import React from 'react';
import { AlertTriangle, Leaf, Lightbulb, X, DollarSign, Clock, ShieldAlert, BarChart3 } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface AnalysisData {
  score: number;
  conflicts: string[];
  cost: string;
  time: string;
  impact: {
    pollution: string;
    greenSpace: string;
  };
  recommendations: string[];
}

interface AnalysisPanelProps {
  data: AnalysisData | null;
  loading: boolean;
  onClose: () => void;
  onApprove: () => void;
}

export const AnalysisPanel: React.FC<AnalysisPanelProps> = ({ data, loading, onClose, onApprove }) => {
  return (
    <AnimatePresence>
      {(loading || data) && (
        <div className="fixed inset-0 z-[500] flex items-center justify-center p-6 bg-slate-950/80 backdrop-blur-md">
          {loading ? (
            <motion.div 
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              className="bg-slate-900 border border-blueprint-cyan/30 p-12 rounded-3xl flex flex-col items-center gap-6 shadow-[0_0_50px_rgba(0,247,255,0.2)]"
            >
              <div className="w-16 h-16 border-4 border-blueprint-cyan border-t-transparent rounded-full animate-spin shadow-[0_0_20px_#00f7ff]" />
              <div className="text-blueprint-cyan font-bold text-lg uppercase tracking-[0.3em] animate-pulse">Running AI Simulation...</div>
              <div className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">Processing Utility Intersections // JP_NAGAR</div>
            </motion.div>
          ) : data && (
            <motion.div 
              initial={{ scale: 0.9, opacity: 0, y: 20 }}
              animate={{ scale: 1, opacity: 1, y: 0 }}
              exit={{ scale: 0.9, opacity: 0, y: 20 }}
              className="relative w-full max-w-5xl bg-slate-900 border border-blueprint-grid rounded-3xl shadow-[0_0_100px_rgba(0,0,0,0.8)] overflow-hidden"
            >
              {/* Header */}
              <div className="bg-blueprint-cyan/10 border-b border-blueprint-grid px-10 py-8 flex justify-between items-center">
                <div className="flex items-center gap-4">
                  <div className="p-3 bg-blueprint-cyan/20 rounded-xl shadow-[0_0_15px_rgba(0,247,255,0.2)]">
                    <BarChart3 className="text-blueprint-cyan w-8 h-8" />
                  </div>
                  <div>
                    <h2 className="text-2xl font-black text-white tracking-tighter">PROJECT_INTELLIGENCE_REPORT</h2>
                    <p className="text-[11px] text-blueprint-cyan font-bold uppercase tracking-[0.2em] opacity-80">Sector Analysis Engine V4.2 // JP_NAGAR_BLOCK_71</p>
                  </div>
                </div>
                <button 
                  onClick={onClose}
                  className="p-3 hover:bg-white/10 rounded-full transition-all border border-transparent hover:border-white/10"
                >
                  <X className="text-slate-400 w-8 h-8" />
                </button>
              </div>

              <div className="p-10 grid grid-cols-1 lg:grid-cols-12 gap-10">
                {/* Score Section */}
                <div className="lg:col-span-4 flex flex-col gap-8">
                  <div className="bg-slate-950/50 p-10 rounded-3xl border border-blueprint-grid flex flex-col items-center text-center shadow-inner">
                    <div className="text-[11px] text-slate-500 font-bold uppercase tracking-widest mb-4">Feasibility Score</div>
                    <div className="relative">
                      <svg className="w-40 h-40 transform -rotate-90">
                        <circle cx="80" cy="80" r="74" fill="none" stroke="#0f172a" strokeWidth="12" />
                        <circle 
                          cx="80" cy="80" r="74" fill="none" stroke="#00f7ff" strokeWidth="12" 
                          strokeDasharray={465} 
                          strokeDashoffset={465 - (465 * data.score) / 100}
                          strokeLinecap="round"
                          className="transition-all duration-1000 shadow-[0_0_10px_#00f7ff]"
                        />
                      </svg>
                      <div className="absolute inset-0 flex items-center justify-center flex-col">
                        <span className="text-5xl font-black text-white tracking-tighter">{data.score}</span>
                        <span className="text-[10px] font-bold text-slate-500 mt-[-4px]">/100</span>
                      </div>
                    </div>
                    <div className="mt-6 px-6 py-2 bg-blueprint-cyan/10 text-blueprint-cyan text-[11px] font-bold rounded-full border border-blueprint-cyan/20">
                      OPTIMAL_EXECUTION_ZONE
                    </div>
                  </div>

                  <div className="grid grid-cols-1 gap-4">
                    <div className="bg-slate-950/50 p-5 rounded-2xl border border-blueprint-grid flex items-center gap-5">
                      <div className="p-3 bg-blueprint-green/10 rounded-lg">
                        <DollarSign className="text-blueprint-green w-6 h-6" />
                      </div>
                      <div>
                        <div className="text-[9px] text-slate-500 uppercase font-bold tracking-widest">Est. CAPEX Investment</div>
                        <div className="text-xl font-bold text-white">{data.cost}</div>
                      </div>
                    </div>
                    <div className="bg-slate-950/50 p-5 rounded-2xl border border-blueprint-grid flex items-center gap-5">
                      <div className="p-3 bg-blueprint-cyan/10 rounded-lg">
                        <Clock className="text-blueprint-cyan w-6 h-6" />
                      </div>
                      <div>
                        <div className="text-[9px] text-slate-500 uppercase font-bold tracking-widest">Timeline Threshold</div>
                        <div className="text-xl font-bold text-white">{data.time}</div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Conflict & Details Section */}
                <div className="lg:col-span-8 flex flex-col gap-8">
                  {/* Critical Conflicts */}
                  <div>
                    <div className="flex items-center gap-3 mb-4">
                      <ShieldAlert className="text-red-500 w-5 h-5" />
                      <span className="text-xs font-bold text-white uppercase tracking-[0.2em]">Spatial Conflict Detection</span>
                      <div className="flex-1 h-px bg-gradient-to-r from-red-500/50 to-transparent" />
                    </div>
                    <div className="grid grid-cols-1 gap-3">
                      {data.conflicts.map((conflict, i) => (
                        <motion.div 
                          initial={{ x: -20, opacity: 0 }}
                          animate={{ x: 0, opacity: 1 }}
                          transition={{ delay: i * 0.1 }}
                          key={i} 
                          className="p-4 bg-red-500/5 border border-red-500/20 rounded-xl flex items-start gap-4 hover:bg-red-500/10 transition-colors"
                        >
                          <div className="p-1.5 bg-red-500/20 rounded text-red-500 text-[10px] font-bold">ERR_0{i+1}</div>
                          <span className="text-[13px] text-slate-300 leading-relaxed font-medium">{conflict}</span>
                        </motion.div>
                      ))}
                    </div>
                  </div>

                  {/* Recommendations */}
                  <div className="bg-slate-950/50 p-8 rounded-3xl border border-blueprint-grid shadow-inner">
                    <div className="flex items-center gap-3 mb-6">
                      <Lightbulb className="text-blueprint-cyan w-5 h-5" />
                      <span className="text-xs font-bold text-slate-400 uppercase tracking-[0.2em]">AI Strategic Recommendations</span>
                    </div>
                    <div className="space-y-4">
                      {data.recommendations.map((rec, i) => (
                        <div key={i} className="flex items-start gap-4 text-sm text-slate-300">
                          <div className="w-6 h-6 bg-slate-900 border border-blueprint-grid rounded-lg flex items-center justify-center text-[11px] font-bold text-blueprint-cyan shrink-0 mt-0.5">
                            {i + 1}
                          </div>
                          <p className="leading-relaxed opacity-90">{rec}</p>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Impact Scorecards */}
                  <div className="grid grid-cols-2 gap-6">
                    <div className="p-5 bg-blueprint-green/5 border border-blueprint-green/20 rounded-2xl flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <Leaf className="text-blueprint-green w-5 h-5" />
                        <div>
                          <div className="text-[9px] text-blueprint-green font-bold uppercase tracking-widest">Eco Impact</div>
                          <div className="text-lg font-bold text-white">{data.impact.pollution}</div>
                        </div>
                      </div>
                      <div className="text-[10px] text-blueprint-green bg-blueprint-green/20 px-2 py-1 rounded font-bold">STABLE</div>
                    </div>
                    <div className="p-5 bg-blueprint-cyan/5 border border-blueprint-cyan/20 rounded-2xl flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <BarChart3 className="text-blueprint-cyan w-5 h-5" />
                        <div>
                          <div className="text-[9px] text-blueprint-cyan font-bold uppercase tracking-widest">Public Value</div>
                          <div className="text-lg font-bold text-white">+8.2%</div>
                        </div>
                      </div>
                      <div className="text-[10px] text-blueprint-cyan bg-blueprint-cyan/20 px-2 py-1 rounded font-bold">INCREASED</div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Action Bar */}
              <div className="bg-slate-950 border-t border-blueprint-grid p-8 flex justify-end items-center gap-6">
                <div className="mr-auto text-[10px] text-slate-500 font-bold uppercase tracking-widest">
                  Simulation Metadata: Node_Count: 14,204 // GPU_Load: 32% // Latency: 24ms
                </div>
                <button 
                  onClick={onClose}
                  className="px-8 py-3 text-[11px] font-bold text-slate-400 uppercase tracking-[0.2em] hover:text-white transition-colors"
                >
                  Discard Intervention
                </button>
                <button 
                  onClick={onApprove}
                  className="px-10 py-4 bg-blueprint-cyan text-slate-950 text-[11px] font-black uppercase tracking-[0.2em] rounded-xl hover:bg-white hover:scale-105 transition-all shadow-[0_0_30px_rgba(0,247,255,0.4)]"
                >
                  APPROVE_FOR_IMPLEMENTATION
                </button>
              </div>
            </motion.div>
          )}
        </div>
      )}
    </AnimatePresence>
  );
};
