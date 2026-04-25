import React, { useState } from 'react';
import { Toolbar } from './components/Toolbar';
import { MapCanvas } from './components/MapCanvas';
import { KPIDashboard } from './components/KPIDashboard';
import { AnalysisPanel } from './components/AnalysisPanel';
import { City3D } from './components/City3D';
import { Maximize2, Download, Trash2, Cpu, Settings, Bell } from 'lucide-react';
import { MOCK_BUILDINGS, MOCK_UTILITIES, MOCK_AMENITIES, MOCK_INFRA } from './data/mockMapData';

// Initial Buildings Data (Realistic Urban Grid)
const INITIAL_BUILDINGS = [
  { id: 'r1', type: 'residential', name: 'Apartment Complex A', x: 150, y: 150, width: 100, height: 70 },
  { id: 'r2', type: 'residential', name: 'Apartment Complex B', x: 150, y: 240, width: 100, height: 70 },
  { id: 'r3', type: 'residential', name: 'Smart Villa 1', x: 270, y: 150, width: 60, height: 60 },
  { id: 'r4', type: 'residential', name: 'Smart Villa 2', x: 270, y: 220, width: 60, height: 60 },
  { id: 'c1', type: 'commercial', name: 'City Center Mall', x: 500, y: 180, width: 180, height: 120 },
  { id: 'c2', type: 'commercial', name: 'Global Tech Park', x: 500, y: 350, width: 180, height: 150 },
  { id: 'i1', type: 'industrial', name: 'Chemical Unit 7', x: 150, y: 550, width: 140, height: 100 },
];

const INITIAL_UTILITIES = [
  { id: 'u1', type: 'power', color: '#facc15', path: [{x: 0, y: 100}, {x: 350, y: 100}, {x: 350, y: 400}, {x: 800, y: 400}] },
  { id: 'u3', type: 'water', color: '#00f7ff', path: [{x: 0, y: 110}, {x: 800, y: 110}] },
  { id: 'u5', type: 'gas', color: '#ff0055', path: [{x: 100, y: 400}, {x: 400, y: 400}, {x: 400, y: 600}] },
];

const INITIAL_AMENITIES = [
  { id: 'a1', type: 'tree', x: 350, y: 300 },
  { id: 'a3', type: 'bus_stop', x: 420, y: 250 },
];

function App() {
  const [buildings, setBuildings] = useState(MOCK_BUILDINGS);
  const [amenities, setAmenities] = useState(MOCK_AMENITIES);
  const [infra] = useState(MOCK_INFRA);
  const [utilities] = useState(MOCK_UTILITIES);
  const [analyzing, setAnalyzing] = useState(false);
  const [analysis, setAnalysis] = useState<any>(null);
  const [showUtilities, setShowUtilities] = useState(true);
  const [visibleLayers, setVisibleLayers] = useState<Set<string>>(new Set(['electricity', 'water', 'gas', 'telecom', 'sewage', 'stormwater']));
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<'blueprint' | '3d'>('blueprint');
  const [pendingIntervention, setPendingIntervention] = useState<any>(null);

  const removeBuilding = (id: string) => {
    setBuildings(buildings.filter(b => b.id !== id));
    setSelectedId(null);
  };

  const toggleLayer = (layer: string) => {
    const next = new Set(visibleLayers);
    if (next.has(layer)) next.delete(layer);
    else next.add(layer);
    setVisibleLayers(next);
  };

  const updateBuilding = (id: string, updates: any) => {
    setBuildings(buildings.map(b => b.id === id ? { ...b, ...updates } : b));
  };

  const handleApprove = () => {
    if (!pendingIntervention) return;
    
    const { type, x, y } = pendingIntervention;
    const id = `new-${Date.now()}`;
    
    if (['residential', 'commercial', 'industrial', 'smart_home'].includes(type)) {
      setBuildings([...buildings, { 
        id, type, x, y, 
        name: `New ${type.charAt(0).toUpperCase() + type.slice(1)}`, 
        width: 60, height: 60, storeys: 10 
      }]);
    } else {
      setAmenities([...amenities, { id, type, x, y }]);
    }
    
    setAnalysis(null);
    setPendingIntervention(null);
  };

  const performAIAnalysis = async (type: string, x: number, y: number) => {
    setPendingIntervention({ type, x, y });
    setAnalyzing(true);
    await new Promise(resolve => setTimeout(resolve, 1500));

    const isHazardous = type === 'industrial' || type === 'factory';
    const nearResidential = buildings.some(b => b.type === 'residential' && Math.sqrt(Math.pow(b.x - x, 2) + Math.pow(b.y - y, 2)) < 300);

    if (isHazardous && nearResidential) {
      setAnalysis({
        score: Math.floor(Math.random() * 15) + 12, // Critical score: 12-27
        conflicts: [
          "HAZMAT_VIOLATION: Industrial unit within 300m of Residential Zone",
          "TOXIC_PLUME_RISK: Prevailing winds will carry emissions to Sector A",
          "SAFETY_BUFFER_BREACH: 0m clearance from primary water main",
          "INFRASTRUCTURE_STRESS: Local grid not rated for industrial load"
        ],
        cost: `₹${(Math.random() * 50 + 45).toFixed(1)}L`,
        time: `${Math.floor(Math.random() * 100) + 180} Days`,
        impact: {
          pollution: "CRITICAL (+82%)",
          greenSpace: "DEGRADED"
        },
        recommendations: [
          "IMMEDIATE RELOCATION: Move unit to designated Industrial Zone B.",
          "AIR FILTRATION: High-capacity scrubbers mandatory for approval.",
          "ZONING REJECTION: Intervention likely to fail municipal review."
        ]
      });
    } else {
      setAnalysis({
        score: Math.floor(Math.random() * 30) + 60,
        conflicts: [
          "Power cable (11kV) passes through proposed foundation",
          "Water main (High Pressure) requires 3m clearance",
          "Fiber optic spine (Sector C) alignment conflict"
        ],
        cost: `₹${(Math.random() * 15 + 5).toFixed(1)}L`,
        time: `${Math.floor(Math.random() * 30) + 45} Days`,
        impact: {
          pollution: "Minimal (+2%)",
          greenSpace: "-140 sqm"
        },
        recommendations: [
          "Shift structure 15m North to clear the gas main.",
          "Consider vertical building profile to save footprint.",
          "Use prefabricated foundation for faster deployment."
        ]
      });
    }
    setAnalyzing(false);
  };

  const handleDrop = (type: string, x: number, y: number) => {
    const isAmenity = ['tree', 'bus_stop', 'bike_parking'].includes(type);
    if (isAmenity) {
      setAmenities([...amenities, { id: Math.random().toString(), type, x, y }]);
    } else {
      const newB = { id: Math.random().toString(), type, name: `New ${type}`, x, y, width: 100, height: 80 };
      setBuildings([...buildings, newB]);
      setSelectedId(newB.id);
    }
    performAIAnalysis(type, x, y);
  };

  return (
    <div className="flex h-screen w-screen bg-[#0a0a1a] text-white font-technical select-none overflow-hidden">
      {/* Left Sidebar */}
      <Toolbar onDragStart={(type) => {
        const event = window.event as any;
        if (event.dataTransfer) event.dataTransfer.setData('application/x-urban-type', type);
      }} />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Header */}
        <header className="h-16 border-b border-blueprint-grid flex items-center justify-between px-8 bg-slate-950/50 backdrop-blur-md">
          <div className="flex items-center gap-4">
            <div className="p-2 bg-blueprint-cyan/10 rounded-lg">
              <Cpu className="text-blueprint-cyan w-5 h-5 shadow-[0_0_10px_#00f7ff]" />
            </div>
            <div>
              <h1 className="uppercase font-black tracking-[0.3em] text-sm leading-none mb-1">
                Celestia <span className="text-blueprint-cyan">Urban Planner</span>
              </h1>
              <div className="text-[9px] text-slate-500 font-bold flex gap-4 uppercase tracking-widest">
                <span>Core_Engine_v4.2</span>
                <span className="text-blueprint-green">● Connected</span>
                <span>Latency: 24ms</span>
              </div>
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            <div className="flex gap-1 p-1 bg-slate-900 rounded-lg border border-blueprint-grid">
               <button 
                onClick={() => setViewMode('blueprint')}
                className={`px-4 py-1.5 text-[10px] font-bold uppercase rounded-md border transition-all ${
                  viewMode === 'blueprint' 
                    ? 'bg-blueprint-cyan/10 text-blueprint-cyan border-blueprint-cyan/20' 
                    : 'text-slate-500 border-transparent hover:text-white'
                }`}
               >
                 Blueprint
               </button>
               <button 
                onClick={() => setViewMode('3d')}
                className={`px-4 py-1.5 text-[10px] font-bold uppercase rounded-md border transition-all ${
                  viewMode === '3d' 
                    ? 'bg-blueprint-cyan/10 text-blueprint-cyan border-blueprint-cyan/20' 
                    : 'text-slate-500 border-transparent hover:text-white'
                }`}
               >
                 3D View
               </button>
            </div>
            <div className="h-8 w-px bg-blueprint-grid mx-2" />
            <button className="p-2 text-slate-400 hover:text-white"><Bell className="w-4 h-4" /></button>
            <button className="p-2 text-slate-400 hover:text-white"><Settings className="w-4 h-4" /></button>
          </div>
        </header>

        {/* Map Canvas / 3D View */}
        <div className="flex-1 relative w-full h-full bg-[#0a0a1a]">
          {viewMode === 'blueprint' ? (
             <MapCanvas 
              buildings={buildings}
              amenities={amenities}
              infra={infra}
              utilities={utilities}
              showUtilities={showUtilities}
              visibleLayers={visibleLayers}
              onDrop={handleDrop}
              selectedId={selectedId}
              onSelect={setSelectedId}
            />
          ) : (
            <City3D 
              buildings={buildings} 
              amenities={amenities} 
              utilities={utilities.filter(u => visibleLayers.has(u.type))}
              showUtilities={showUtilities}
              visibleLayers={visibleLayers}
              onToggleLayer={toggleLayer}
              selectedId={selectedId}
              onSelect={setSelectedId}
              onRemove={removeBuilding}
              onUpdate={updateBuilding}
            />
          )}
          
          {/* Analysis Pop-up */}
          <AnalysisPanel 
            data={analysis} 
            loading={analyzing} 
            onClose={() => { setAnalysis(null); setPendingIntervention(null); }} 
            onApprove={handleApprove}
          />
        </div>
      </div>

      {/* Right Sidebar */}
      <KPIDashboard />
    </div>
  );
}

export default App;
