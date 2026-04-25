import React, { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface Point {
  x: number;
  y: number;
}

interface Building {
  id: string;
  type: string;
  x: number;
  y: number;
  width: number;
  height: number;
  name: string;
}

interface Utility {
  id: string;
  type: string;
  path: Point[];
  color: string;
}

interface Amenity {
  id: string;
  type: string;
  x: number;
  y: number;
}

interface Infra {
  id: string;
  type: string;
  x: number;
  y: number;
  height?: number;
}

interface MapCanvasProps {
  buildings: Building[];
  amenities: Amenity[];
  infra: Infra[];
  utilities: Utility[];
  showUtilities: boolean;
  visibleLayers: Set<string>;
  onDrop: (type: string, x: number, y: number) => void;
  selectedId: string | null;
  onSelect: (id: string) => void;
}

export const MapCanvas: React.FC<MapCanvasProps> = ({
  buildings,
  amenities,
  infra,
  utilities,
  showUtilities,
  visibleLayers,
  onDrop,
  selectedId,
  onSelect,
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const [dragPreview, setDragPreview] = useState<{ type: string; x: number; y: number } | null>(null);
  
  // Pan and Zoom State
  const [viewBox, setViewBox] = useState({ x: 0, y: 0, w: 1000, h: 800 });
  const [isPanning, setIsPanning] = useState(false);
  const [lastMousePos, setLastMousePos] = useState({ x: 0, y: 0 });

  const handleWheel = (e: React.WheelEvent) => {
    const zoomFactor = e.deltaY > 0 ? 1.1 : 0.9;
    const newW = viewBox.w * zoomFactor;
    const newH = viewBox.h * zoomFactor;
    
    // Constraint zoom
    if (newW < 200 || newW > 3000) return;

    setViewBox({
      ...viewBox,
      w: newW,
      h: newH,
      // Adjust x and y to zoom towards mouse center (simplified)
      x: viewBox.x - (newW - viewBox.w) / 2,
      y: viewBox.y - (newH - viewBox.h) / 2
    });
  };

  const handleMouseDown = (e: React.MouseEvent) => {
    if (e.button === 0) { // Left click to pan if not dragging
      setIsPanning(true);
      setLastMousePos({ x: e.clientX, y: e.clientY });
    }
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (isPanning) {
      const dx = (e.clientX - lastMousePos.x) * (viewBox.w / 1000);
      const dy = (e.clientY - lastMousePos.y) * (viewBox.h / 800);
      setViewBox({
        ...viewBox,
        x: viewBox.x - dx,
        y: viewBox.y - dy
      });
      setLastMousePos({ x: e.clientX, y: e.clientY });
    }
  };

  const handleMouseUp = () => {
    setIsPanning(false);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    if (!containerRef.current) return;
    
    const rect = containerRef.current.getBoundingClientRect();
    // Convert screen coord to SVG viewBox coord
    const x = viewBox.x + (e.clientX - rect.left) * (viewBox.w / rect.width);
    const y = viewBox.y + (e.clientY - rect.top) * (viewBox.h / rect.height);
    
    const snappedX = Math.round(x / 10) * 10;
    const snappedY = Math.round(y / 10) * 10;
    
    const type = e.dataTransfer.types.includes('application/x-urban-type') 
      ? e.dataTransfer.getData('application/x-urban-type') 
      : 'residential';
      
    setDragPreview({ type, x: snappedX, y: snappedY });
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragPreview(null);
    if (!containerRef.current) return;
    
    const rect = containerRef.current.getBoundingClientRect();
    const x = viewBox.x + (e.clientX - rect.left) * (viewBox.w / rect.width);
    const y = viewBox.y + (e.clientY - rect.top) * (viewBox.h / rect.height);
    
    const snappedX = Math.round(x / 10) * 10;
    const snappedY = Math.round(y / 10) * 10;
    
    const type = e.dataTransfer.getData('application/x-urban-type');
    if (type) {
      onDrop(type, snappedX, snappedY);
    }
  };

  const getBuildingColor = (type: string) => {
    switch(type) {
      case 'residential': return 'rgba(0, 255, 255, 0.2)';
      case 'smart_home': return 'rgba(34, 197, 94, 0.2)';
      case 'commercial': return 'rgba(250, 204, 21, 0.2)';
      case 'factory': return 'rgba(239, 68, 68, 0.2)';
      default: return 'rgba(255, 255, 255, 0.1)';
    }
  };

  const getBuildingBorder = (type: string) => {
    switch(type) {
      case 'residential': return '#00ffff';
      case 'smart_home': return '#22c55e';
      case 'commercial': return '#facc15';
      case 'factory': return '#ef4444';
      default: return '#ffffff';
    }
  };

  return (
    <div 
      ref={containerRef}
      className={`absolute inset-0 overflow-hidden blueprint-grid ${isPanning ? 'cursor-grabbing' : 'cursor-crosshair'}`}
      onDragOver={handleDragOver}
      onDragLeave={() => setDragPreview(null)}
      onDrop={handleDrop}
      onWheel={handleWheel}
      onMouseDown={handleMouseDown}
      onMouseMove={handleMouseMove}
      onMouseUp={handleMouseUp}
      onMouseLeave={handleMouseUp}
    >
      {/* Background Grid Pattern (Fine) */}
      <div className="absolute inset-0 opacity-20 pointer-events-none" 
           style={{ 
             backgroundImage: 'linear-gradient(#00f7ff 1px, transparent 1px), linear-gradient(90deg, #00f7ff 1px, transparent 1px)',
             backgroundSize: '40px 40px' 
           }} 
      />
      
      {/* Background Grid Pattern (Coarse) */}
      <div className="absolute inset-0 opacity-40 pointer-events-none" 
           style={{ 
             backgroundImage: 'linear-gradient(#00f7ff 1px, transparent 1px), linear-gradient(90deg, #00f7ff 1px, transparent 1px)',
             backgroundSize: '200px 200px' 
           }} 
      />

      <svg 
        viewBox={`${viewBox.x} ${viewBox.y} ${viewBox.w} ${viewBox.h}`} 
        className="w-full h-full absolute inset-0 pointer-events-none"
        preserveAspectRatio="xMidYMid slice"
      >
        <defs>
          <filter id="glow">
            <feGaussianBlur stdDeviation="2.5" result="coloredBlur"/>
            <feMerge>
              <feMergeNode in="coloredBlur"/>
              <feMergeNode in="SourceGraphic"/>
            </feMerge>
          </filter>
        </defs>

        {/* Render Streets (Asphalt) */}
        <g opacity="0.3">
          {/* Main Vertical Roads */}
          <rect x="290" y="0" width="60" height="800" fill="#1e293b" />
          <rect x="670" y="0" width="100" height="800" fill="#1e293b" />
          
          {/* Side Streets */}
          <rect x="0" y="190" width="1000" height="40" fill="#1e293b" />
          <rect x="0" y="390" width="1000" height="40" fill="#1e293b" />
          <rect x="0" y="590" width="1000" height="40" fill="#1e293b" />

          {/* Lane Markings */}
          <line x1="320" y1="0" x2="320" y2="800" stroke="#475569" strokeWidth="1" strokeDasharray="10 10" />
          <line x1="720" y1="0" x2="720" y2="800" stroke="#475569" strokeWidth="2" strokeDasharray="15 15" />
          <line x1="0" y1="210" x2="1000" y2="210" stroke="#475569" strokeWidth="1" strokeDasharray="10 10" />
          <line x1="0" y1="410" x2="1000" y2="410" stroke="#475569" strokeWidth="1" strokeDasharray="10 10" />
          <line x1="0" y1="610" x2="1000" y2="610" stroke="#475569" strokeWidth="1" strokeDasharray="10 10" />
        </g>
        {/* Render Utilities */}
        <AnimatePresence>
          {showUtilities && utilities.filter(u => visibleLayers.has(u.type)).map((util) => (
            <motion.polyline
              key={util.id}
              initial={{ opacity: 0, pathLength: 0 }}
              animate={{ opacity: 0.6, pathLength: 1 }}
              exit={{ opacity: 0 }}
              points={util.path.map(p => `${p.x},${p.y}`).join(' ')}
              fill="none"
              stroke={util.color}
              strokeWidth="2"
              strokeDasharray="5,5"
              className="pointer-events-none"
            />
          ))}
        </AnimatePresence>

        {/* Render Buildings */}
        {buildings.map((b) => (
          <g 
            key={b.id} 
            onClick={() => onSelect(b.id)}
            className="cursor-pointer group pointer-events-auto"
          >
            <rect
              x={b.x - b.width/2}
              y={b.y - b.height/2}
              width={b.width}
              height={b.height}
              fill={getBuildingColor(b.type)}
              stroke={selectedId === b.id ? '#ffffff' : getBuildingBorder(b.type)}
              strokeWidth={selectedId === b.id ? '3' : '1.5'}
              className="transition-all"
            />
            <text
              x={b.x}
              y={b.y + b.height/2 + 15}
              fill="#94a3b8"
              fontSize="10"
              textAnchor="middle"
              className="uppercase tracking-tighter pointer-events-none font-bold"
            >
              {b.name} ({Math.round(b.x)}, {Math.round(b.y)})
            </text>
          </g>
        ))}

        {/* Render Infrastructure (Towers, Transmitters) */}
        {infra && infra.map((i) => (
          <g key={i.id} className="pointer-events-none">
            {i.type === 'network_tower' ? (
              <polygon points={`${i.x},${i.y-15} ${i.x-10},${i.y+10} ${i.x+10},${i.y+10}`} fill="none" stroke="#ff00ff" strokeWidth="2" />
            ) : (
              <rect x={i.x-8} y={i.y-8} width="16" height="16" transform={`rotate(45 ${i.x} ${i.y})`} fill="none" stroke="#facc15" strokeWidth="2" />
            )}
            <text x={i.x + 15} y={i.y + 5} className="fill-slate-500 text-[8px] font-bold uppercase">{i.type.replace('_', ' ')}</text>
          </g>
        ))}

        {/* Render Amenities */}
        {amenities.map((a) => (
          <g key={a.id} className="pointer-events-none">
            {a.type === 'tree' ? (
              <circle cx={a.x} cy={a.y} r="8" fill="#22c55e" fillOpacity="0.4" stroke="#22c55e" strokeWidth="1" />
            ) : (
              <rect x={a.x-6} y={a.y-6} width="12" height="12" fill={a.type === 'bus_stop' ? '#fb923c' : '#00ffff'} fillOpacity="0.4" stroke={a.type === 'bus_stop' ? '#fb923c' : '#00ffff'} strokeWidth="1" />
            )}
          </g>
        ))}

        {/* Drag Preview */}
        {dragPreview && (
          <g opacity="0.5" className="pointer-events-none">
            <rect
              x={dragPreview.x - 50}
              y={dragPreview.y - 40}
              width="100"
              height="80"
              fill="rgba(255, 255, 255, 0.1)"
              stroke="#ffffff"
              strokeDasharray="4,4"
            />
            <text
              x={dragPreview.x}
              y={dragPreview.y - 50}
              fill="#ffffff"
              fontSize="12"
              textAnchor="middle"
            >
              {Math.round(dragPreview.x)}, {Math.round(dragPreview.y)}
            </text>
          </g>
        )}
      </svg>
      
      {/* Coordinates Display at Bottom */}
      {/* North Indicator */}
      <div className="absolute top-6 right-6 flex flex-col items-center gap-1 opacity-40">
        <div className="text-[10px] font-bold text-blueprint-cyan">N</div>
        <div className="w-px h-8 bg-gradient-to-b from-blueprint-cyan to-transparent" />
      </div>

      {/* Map Status Info */}
      <div className="absolute top-6 left-6 text-[10px] font-bold text-slate-500 uppercase tracking-widest bg-slate-950/50 p-2 border border-blueprint-grid">
        Map_Sector: JP_NAGAR_BLR // Grid_Active: TRUE
      </div>

      <div className="absolute bottom-4 right-4 bg-slate-900/80 border border-blueprint-grid px-3 py-1 rounded text-[10px] text-slate-400 font-mono">
        SYSTEM_READY // 1:200 SCALE // X: {dragPreview?.x || 0} Y: {dragPreview?.y || 0}
      </div>
    </div>
  );
};
