import React, { useRef, useState, useMemo } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, PerspectiveCamera, Environment, ContactShadows, Float, RoundedBox, TransformControls, Text } from '@react-three/drei';
import * as THREE from 'three';
import { MOCK_INFRA } from '../data/mockMapData';
import { Trash2, X, Move } from 'lucide-react';

interface Building {
  id: string;
  type: string;
  x: number;
  y: number;
  width: number;
  height: number;
  name: string;
  storeys?: number;
}

interface City3DProps {
  buildings: Building[];
  amenities: any[];
  utilities: any[];
  showUtilities: boolean;
  visibleLayers: Set<string>;
  onToggleLayer: (layer: string) => void;
  selectedId: string | null;
  onSelect: (id: string | null) => void;
  onRemove: (id: string) => void;
  onUpdate: (id: string, updates: any) => void;
}

const Tree3D = ({ x, y }: { x: number; y: number }) => {
  return (
    <group position={[x - 500, 0, y - 400]}>
      {/* Trunk - Thicker and taller */}
      <mesh position={[0, 8, 0]}>
        <cylinderGeometry args={[1.5, 2, 16, 8]} />
        <meshStandardMaterial color="#451a03" />
      </mesh>
      {/* Leaves - 3 tiers for a lush look */}
      <mesh position={[0, 20, 0]}>
        <coneGeometry args={[12, 20, 8]} />
        <meshStandardMaterial color="#166534" />
      </mesh>
      <mesh position={[0, 32, 0]}>
        <coneGeometry args={[9, 15, 8]} />
        <meshStandardMaterial color="#15803d" />
      </mesh>
      <mesh position={[0, 42, 0]}>
        <coneGeometry args={[6, 12, 8]} />
        <meshStandardMaterial color="#22c55e" />
      </mesh>
    </group>
  );
};

const StreetLight3D = ({ x, y }: { x: number; y: number }) => {
  return (
    <group position={[x - 500, 0, y - 400]}>
      {/* Pole - Much taller for urban scale */}
      <mesh position={[0, 25, 0]}>
        <cylinderGeometry args={[0.8, 1.2, 50, 8]} />
        <meshStandardMaterial color="#64748b" metalness={0.9} roughness={0.1} />
      </mesh>
      {/* Professional Lamp Head */}
      <mesh position={[4, 50, 0]} rotation={[0, 0, Math.PI / 2]}>
        <boxGeometry args={[2, 8, 3]} />
        <meshStandardMaterial color="#475569" />
      </mesh>
      {/* High-Visibility Light Source */}
      <mesh position={[7, 49, 0]}>
        <sphereGeometry args={[2, 16, 16]} />
        <meshStandardMaterial color="#fef08a" emissive="#fef08a" emissiveIntensity={5} />
      </mesh>
    </group>
  );
};

const Utility3D = ({ util }: { util: any }) => {
  const depth = util.depth || -15;
  const radius = util.radius || 3;
  const points = useMemo(() => util.path?.map((p: any) => new THREE.Vector3(p.x - 500, depth, p.y - 400)) || [], [util.path, depth]);
  
  if (points.length < 2) return null;
  const curve = new THREE.CatmullRomCurve3(points);
  const meshRef = useRef<any>();

  return (
    <group>
      <mesh ref={meshRef}>
        <tubeGeometry args={[curve, 50, radius, 8, false]} />
        <meshPhysicalMaterial 
          color={util.color} 
          emissive={util.color} 
          emissiveIntensity={1} 
          transparent 
          opacity={0.8} 
          roughness={0.2}
          metalness={0.8}
        />
      </mesh>
      <Text
        position={[util.path[0].x - 480, depth + (Math.random() * 15), util.path[0].y - 400]}
        fontSize={8}
        color={util.color}
        anchorX="left"
        anchorY="middle"
      >
        {util.type.toUpperCase()}
      </Text>
    </group>
  );
};

const Building3D = ({ b, isSelected, showUtilities, onSelect }: any) => {
  const buildingHeight = (b.storeys || 5) * 12;
  const color = isSelected ? '#3b82f6' : b.type === 'commercial' ? '#ffffff' : '#cbd5e1';
  
  return (
    <group position={[b.x - 500, buildingHeight / 2, b.y - 400]}>
      <RoundedBox 
        args={[b.width, buildingHeight, b.height]} 
        radius={1} 
        smoothness={4} 
        castShadow={!showUtilities} 
        receiveShadow={!showUtilities}
        onClick={(e) => {
          e.stopPropagation();
          onSelect(b.id);
        }}
      >
        <meshPhysicalMaterial 
          color={color} 
          roughness={0.1} 
          metalness={0.0}
          clearcoat={1}
          transparent={showUtilities}
          opacity={showUtilities ? 0.25 : 1}
          emissive={isSelected ? '#3b82f6' : '#000000'}
          emissiveIntensity={isSelected ? 0.5 : 0}
          wireframe={showUtilities}
        />
      </RoundedBox>
    </group>
  );
};

export const City3D: React.FC<City3DProps> = ({ 
  buildings, amenities, utilities, showUtilities, 
  visibleLayers, onToggleLayer,
  selectedId, onSelect, onRemove, onUpdate 
}) => {
  const [orbitEnabled, setOrbitEnabled] = useState(true);
  const selectedBuilding = buildings.find(b => b.id === selectedId);

  return (
    <div className="w-full h-full bg-[#f1f5f9] relative">
      <Canvas shadows dpr={[1, 2]} onClick={() => onSelect(null)}>
        <PerspectiveCamera makeDefault position={[800, 600, 800]} fov={30} />
        {orbitEnabled && (
          <OrbitControls 
            enableDamping 
            dampingFactor={0.05} 
            minPolarAngle={0.1} 
            maxPolarAngle={Math.PI / 2.2}
            makeDefault 
          />
        )}
        
        <color attach="background" args={[showUtilities ? '#1e293b' : '#e2e8f0']} />
        <fog attach="fog" args={[showUtilities ? '#1e293b' : '#e2e8f0', 800, 2500]} />

        <ambientLight intensity={showUtilities ? 0.2 : 0.5} />
        <directionalLight position={[500, 1000, 500]} intensity={1.2} castShadow />
        
        <Environment preset="city" />

        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.1, 0]} receiveShadow>
          <planeGeometry args={[3000, 3000]} />
          <meshStandardMaterial 
            color={showUtilities ? "#00f7ff" : "#cbd5e1"} 
            roughness={1} 
            transparent 
            opacity={showUtilities ? 0.15 : 1} 
          />
        </mesh>

        <gridHelper 
          args={[2000, 50, showUtilities ? '#00f7ff' : '#64748b', showUtilities ? '#00f7ff33' : '#cbd5e1']} 
          position={[0, 0, 0]} 
          opacity={showUtilities ? 0.5 : 0.2}
          transparent
        />

        {/* Trees - Always visible as requested */}
        {amenities.filter(a => a.type === 'tree').map(a => (
          <Tree3D key={a.id} x={a.x} y={a.y} />
        ))}

        {/* Street Lights - Always visible as requested */}
        {[300, 700].map(roadX => (
          Array.from({ length: 10 }).map((_, i) => (
            <StreetLight3D key={`light-${roadX}-${i}`} x={roadX} y={i * 100} />
          ))
        ))}

        {/* Utilities - Filtered by visibleLayers from App.tsx */}
        {utilities.map((util) => (
          <Utility3D key={util.id} util={util} />
        ))}

        {buildings.map((b) => (
          <Building3D 
            key={b.id} 
            b={b} 
            isSelected={selectedId === b.id}
            showUtilities={showUtilities}
            onSelect={onSelect}
          />
        ))}

        {selectedId && selectedBuilding && (
          <TransformControls 
            position={[selectedBuilding.x - 500, (selectedBuilding.storeys || 5) * 6, selectedBuilding.y - 400]}
            mode="translate"
            onMouseDown={() => setOrbitEnabled(false)}
            onMouseUp={() => setOrbitEnabled(true)}
            onObjectChange={(e: any) => {
              const { position } = e.target.object;
              onUpdate(selectedId, {
                x: position.x + 500,
                y: position.z + 400
              });
            }}
          />
        )}

        <ContactShadows position={[0, 0, 0]} opacity={0.4} scale={100} blur={2.5} far={10} />
      </Canvas>
      
      <div className="absolute top-6 left-6 flex flex-col gap-4 pointer-events-none">
        <div className="bg-white/90 border border-slate-200 px-6 py-3 rounded-xl backdrop-blur-xl shadow-xl pointer-events-auto">
          <div className="text-[10px] text-slate-500 font-bold uppercase tracking-[0.3em] mb-1">Mode: Interactive_Blender</div>
          <div className="text-xl font-black text-slate-900 tracking-tighter">JP_NAGAR // LIVE_EDIT</div>
        </div>

        {selectedId && selectedBuilding && (
          <div className="bg-white border border-blue-200 p-4 rounded-xl shadow-2xl pointer-events-auto flex flex-col gap-3 min-w-[200px]">
            <div className="flex justify-between items-start">
              <div>
                <div className="text-[10px] font-bold text-blue-600 uppercase tracking-widest mb-1">Selected Building</div>
                <div className="text-sm font-bold text-slate-900">{selectedBuilding.name}</div>
              </div>
              <button onClick={() => onSelect(null)} className="p-1 hover:bg-slate-100 rounded text-slate-400"><X size={16}/></button>
            </div>
            
            <button 
              onClick={() => onRemove(selectedId)}
              className="w-full flex items-center justify-center gap-2 bg-red-50 text-red-600 py-2.5 rounded-lg text-xs font-bold hover:bg-red-100 transition-colors border border-red-100"
            >
              <Trash2 size={16} /> REMOVE BUILDING
            </button>
          </div>
        )}
      </div>

      <div className="absolute bottom-6 left-1/2 -translate-x-1/2 flex gap-4 pointer-events-auto">
        <div className="bg-slate-950/80 border border-slate-700 px-6 py-2 rounded-full text-[10px] font-bold text-slate-400 uppercase tracking-[0.2em] backdrop-blur-md">
          {selectedId ? "DRAG ARROWS TO MOVE // CLICK GROUND TO DESELECT" : "CLICK BUILDING TO EDIT // SCROLL TO ZOOM"}
        </div>
      </div>

      {showUtilities && (
        <div className="absolute bottom-6 right-6 bg-slate-950/90 border border-slate-700 p-5 rounded-2xl backdrop-blur-xl animate-in fade-in slide-in-from-right-4 duration-500 shadow-2xl min-w-[200px]">
          <div className="text-[10px] font-bold text-slate-500 uppercase tracking-[0.2em] mb-4 border-b border-slate-800 pb-2">Utility_Control_Center</div>
          <div className="space-y-2">
            {[
              { id: 'electricity', color: '#facc15', label: 'Electricity' },
              { id: 'water', color: '#00f7ff', label: 'Water Mains' },
              { id: 'gas', color: '#ef4444', label: 'Gas Supply' },
              { id: 'telecom', color: '#22c55e', label: 'Fiber / Telecom' },
              { id: 'sewage', color: '#a855f7', label: 'Sewage Lines' },
              { id: 'stormwater', color: '#94a3b8', label: 'Stormwater' },
            ].map((item) => (
              <button 
                key={item.id} 
                onClick={() => onToggleLayer(item.id)}
                className={`flex items-center justify-between w-full p-2 rounded-lg transition-all ${visibleLayers.has(item.id) ? 'bg-white/5 border-white/10' : 'opacity-40 grayscale'}`}
              >
                <div className="flex items-center gap-3">
                  <div className="w-2.5 h-2.5 rounded-full shadow-[0_0_8px_currentColor]" style={{ backgroundColor: item.color, color: item.color }} />
                  <span className="text-[10px] font-bold text-white uppercase tracking-widest">{item.label}</span>
                </div>
                <div className={`w-3 h-3 rounded border ${visibleLayers.has(item.id) ? 'bg-blueprint-cyan border-blueprint-cyan' : 'border-slate-600'}`} />
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
