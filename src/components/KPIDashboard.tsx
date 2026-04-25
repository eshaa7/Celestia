import React from 'react';
import { Wind, Activity, Footprints, Layers } from 'lucide-react';

interface KPIData {
  label: string;
  value: string;
  unit: string;
  delta: string;
  color: string;
  icon: any;
  percent: number;
}

const METRICS: KPIData[] = [
  { label: 'CO2 Emissions', value: '9,136', unit: 'kg/day', delta: '+6,316', color: 'text-blueprint-red', icon: Wind, percent: 75 },
  { label: 'PM2.5', value: '42,003', unit: 'g/day', delta: '+40,953', color: 'text-blueprint-orange', icon: Activity, percent: 85 },
  { label: 'Walkability', value: '56', unit: '/100', delta: '+2', color: 'text-blueprint-green', icon: Footprints, percent: 56 },
];

export const KPIDashboard: React.FC = () => {
  return (
    <div className="w-80 bg-slate-950/80 border-l border-blueprint-grid p-6 flex flex-col gap-6 overflow-y-auto backdrop-blur-md">
      <div className="flex items-center gap-2 mb-2">
        <div className="w-2 h-2 bg-blueprint-cyan shadow-[0_0_8px_#00f7ff]" />
        <h2 className="text-[10px] font-bold uppercase tracking-[0.2em] text-slate-400">Live KPIs</h2>
      </div>
      
      <div className="text-2xl font-bold tracking-tight mb-4">JP Nagar</div>

      <div className="flex flex-col gap-8">
        {METRICS.map((m, i) => (
          <div key={i} className="group cursor-default">
            <div className="flex items-center gap-2 mb-3">
              <m.icon className={`w-4 h-4 ${m.color}`} />
              <span className="text-[10px] uppercase font-bold tracking-wider text-slate-500">{m.label}</span>
            </div>
            
            <div className="flex items-baseline gap-2 mb-2">
              <span className="text-3xl font-black font-technical tracking-tighter">{m.value}</span>
              <span className="text-[10px] text-slate-500 font-bold">{m.unit}</span>
              <span className={`ml-auto text-[10px] font-bold ${m.delta.startsWith('+') ? 'text-blueprint-red' : 'text-blueprint-green'}`}>
                {m.delta} {m.unit}
              </span>
            </div>

            <div className="h-1 w-full bg-slate-800 overflow-hidden rounded-full">
              <div 
                className={`h-full transition-all duration-1000 ${m.color.replace('text-', 'bg-')}`}
                style={{ width: `${m.percent}%`, boxShadow: '0 0 10px currentColor' }}
              />
            </div>
          </div>
        ))}
      </div>

      <div className="mt-auto border-t border-blueprint-grid pt-6">
         <div className="flex items-center gap-2 mb-4">
          <Layers className="w-4 h-4 text-blueprint-purple" />
          <span className="text-[10px] uppercase font-bold text-slate-500">Project Stats</span>
        </div>
        <div className="flex flex-col gap-4">
          <div className="flex justify-between items-baseline">
            <span className="text-[10px] text-slate-400 uppercase">Segments Modified</span>
            <span className="text-xl font-bold">8 <span className="text-[10px] text-slate-600">of 71</span></span>
          </div>
          
          <div className="p-4 bg-blueprint-cyan/5 border border-blueprint-cyan/20 rounded">
            <div className="text-[9px] uppercase text-blueprint-cyan mb-2">Cost Estimate (INR)</div>
            <div className="flex justify-between text-xs text-slate-400 mb-1">
              <span>Base Cost</span>
              <span>₹12.5L</span>
            </div>
            <div className="flex justify-between text-xs text-slate-400 mb-2">
              <span>Conflict Multiplier</span>
              <span>x1.4</span>
            </div>
            <div className="text-2xl font-black text-blueprint-cyan">₹17.5L</div>
          </div>
        </div>
      </div>
    </div>
  );
};
