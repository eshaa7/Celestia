import React from 'react';
import { Home, Landmark, Building2, Hotel, Flame, Factory, Briefcase, Trees, Bus, Bike, Layers } from 'lucide-react';
import { AreaSelector } from './AreaSelector';

const TOOLS = [
  { id: 'residential', name: 'Residential', icon: Home, color: 'text-blueprint-cyan' },
  { id: 'smart_home', name: 'Smart Home', icon: Landmark, color: 'text-blueprint-green' },
  { id: 'commercial', name: 'Commercial', icon: Building2, color: 'text-blueprint-yellow' },
  { id: 'hotel', name: 'Hotel', icon: Hotel, color: 'text-blueprint-orange' },
  { id: 'gas_agency', name: 'Gas Agency', icon: Flame, color: 'text-blueprint-purple' },
  { id: 'factory', name: 'Chemical Factory', icon: Factory, color: 'text-blueprint-red' },
  { id: 'workstation', name: 'Workstation', icon: Briefcase, color: 'text-gray-400' },
  { id: 'tree', name: 'Tree', icon: Trees, color: 'text-blueprint-green' },
  { id: 'bus_stop', name: 'Bus Stop', icon: Bus, color: 'text-blueprint-orange' },
  { id: 'bike_parking', name: 'Bike Parking', icon: Bike, color: 'text-blueprint-cyan' },
];

interface ToolbarProps {
  onDragStart: (type: string) => void;
}

export const Toolbar: React.FC<ToolbarProps> = ({ onDragStart }) => {
  return (
    <div className="w-80 bg-slate-950/80 border-r border-blueprint-grid p-6 flex flex-col gap-8 overflow-y-auto backdrop-blur-md">
      <AreaSelector />

      <div className="flex flex-col gap-6">
        <div className="flex items-center gap-2">
          <Layers className="w-3 h-3 text-blueprint-pink" />
          <span className="text-[10px] uppercase font-bold tracking-widest text-slate-500">Interventions</span>
        </div>
        
        <p className="text-[10px] text-slate-500 italic leading-relaxed">
          Drag & drop onto any road — or click a road first, then apply below
        </p>

        <div className="space-y-4">
           {/* Tree Intervention Card */}
           <div className="p-4 bg-slate-900 border border-blueprint-grid rounded-xl hover:border-blueprint-green/50 transition-colors group">
             <div className="flex items-center gap-3 mb-3">
               <div className="p-2 bg-blueprint-green/10 rounded-lg group-hover:bg-blueprint-green/20 transition-colors">
                <Trees className="w-5 h-5 text-blueprint-green" />
               </div>
               <div>
                 <div className="text-xs font-bold">Plant Trees</div>
                 <div className="text-[9px] text-slate-500">Reduce PM2.5 • Improve walkability</div>
               </div>
             </div>
             <input type="range" className="w-full h-1 bg-slate-800 accent-blueprint-green rounded-lg appearance-none cursor-pointer" />
           </div>

           {/* Bike Lane Card */}
           <div className="p-4 bg-slate-900 border border-blueprint-grid rounded-xl hover:border-blueprint-cyan/50 transition-colors group">
             <div className="flex items-center gap-3 mb-3">
               <div className="p-2 bg-blueprint-cyan/10 rounded-lg group-hover:bg-blueprint-cyan/20 transition-colors">
                <Bike className="w-5 h-5 text-blueprint-cyan" />
               </div>
               <div>
                 <div className="text-xs font-bold">Bike Lane</div>
                 <div className="text-[9px] text-slate-500">-10% CO2 • +8 walkability</div>
               </div>
             </div>
             <input type="range" className="w-full h-1 bg-slate-800 accent-blueprint-cyan rounded-lg appearance-none cursor-pointer" />
           </div>
        </div>
      </div>

      <div className="flex flex-col gap-4">
        <div className="text-[10px] text-slate-500 uppercase tracking-widest border-b border-blueprint-grid pb-2">
          Infrastructure Library
        </div>
        <div className="grid grid-cols-2 gap-2">
          {TOOLS.map((tool) => (
            <div
              key={tool.id}
              draggable
              onDragStart={() => onDragStart(tool.id)}
              className="flex items-center gap-3 p-2 bg-slate-900/50 border border-blueprint-grid rounded hover:border-blueprint-cyan hover:bg-slate-900 transition-all cursor-grab active:cursor-grabbing group"
            >
              <tool.icon className={`w-4 h-4 ${tool.color}`} />
              <span className="text-[9px] uppercase font-bold text-slate-400 group-hover:text-white">
                {tool.name}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
