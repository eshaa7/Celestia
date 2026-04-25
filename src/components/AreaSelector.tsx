import React from 'react';
import { Search, MapPin } from 'lucide-react';

const AREAS = [
  'Koramangala', 'Jayanagar', 'JP Nagar', 'BTM Layout',
  'Basavanagudi', 'HSR Layout', 'Indiranagar', 'Marathahalli',
  'Whitefield', 'Bellandur', 'Domlur', 'Hebbal',
  'Yelahanka', 'RT Nagar'
];

export const AreaSelector: React.FC = () => {
  const [selected, setSelected] = React.useState('JP Nagar');

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center gap-2">
        <MapPin className="w-3 h-3 text-blueprint-cyan" />
        <span className="text-[10px] uppercase font-bold tracking-widest text-slate-500">Area Selection</span>
      </div>

      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
        <input 
          type="text" 
          placeholder="Search Bangalore area..."
          className="w-full bg-slate-900 border border-blueprint-grid rounded-lg py-2 pl-10 pr-4 text-xs focus:border-blueprint-cyan outline-none transition-colors"
        />
      </div>

      <div className="grid grid-cols-2 gap-2">
        {AREAS.map((area) => (
          <button
            key={area}
            onClick={() => setSelected(area)}
            className={`text-left px-3 py-2 rounded-lg text-[10px] font-bold transition-all border ${
              selected === area 
                ? 'bg-blueprint-cyan/10 border-blueprint-cyan text-blueprint-cyan shadow-[0_0_10px_rgba(0,247,255,0.1)]' 
                : 'bg-slate-900/50 border-transparent text-slate-500 hover:border-slate-700'
            }`}
          >
            {area}
          </button>
        ))}
      </div>
    </div>
  );
};
