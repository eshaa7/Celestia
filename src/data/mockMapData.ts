export const MOCK_BUILDINGS = [
  ...Array.from({ length: 40 }).map((_, i) => ({
    id: `res-a-${i}`, type: 'residential', name: `Block A${i}`,
    x: (i % 8) * 120 + 20, y: Math.floor(i / 8) * 100 + 20, 
    width: 60 + Math.random() * 20, height: 50 + Math.random() * 20,
    storeys: 4 + Math.floor(Math.random() * 6)
  })),
  ...Array.from({ length: 30 }).map((_, i) => ({
    id: `comm-b-${i}`, type: 'commercial', name: `Business Unit ${i}`,
    x: (i % 6) * 160 + 20, y: 500 + Math.floor(i / 6) * 120, 
    width: 80 + Math.random() * 40, height: 70 + Math.random() * 30,
    storeys: 10 + Math.floor(Math.random() * 15)
  })),
  ...Array.from({ length: 15 }).map((_, i) => ({
    id: `tech-c-${i}`, type: 'commercial', name: `Tech HQ ${i}`,
    x: 850, y: i * 80 + 50, 
    width: 120, height: 60,
    storeys: 20 + Math.floor(Math.random() * 10)
  })),
];

export const MOCK_INFRA = [
  { id: 'tower-1', type: 'network_tower', x: 850, y: 150, height: 150 },
  { id: 'tower-2', type: 'network_tower', x: 850, y: 450, height: 180 },
  { id: 'tower-3', type: 'network_tower', x: 100, y: 100, height: 120 },
];

const generateComplexUtility = (type: string, color: string, depth: number, radius: number, count: number) => {
  const utils = [];
  for (let i = 0; i < count; i++) {
    const isVertical = Math.random() > 0.5;
    const pos = Math.random() * 1000;
    const offset = (Math.random() - 0.5) * 50;
    
    // Main Spine
    utils.push({
      id: `${type}-spine-${i}`,
      type, color, depth, radius,
      path: isVertical 
        ? [{x: pos + offset, y: 0}, {x: pos + offset, y: 1000}] 
        : [{x: 0, y: pos + offset}, {x: 1000, y: pos + offset}]
    });

    // Add Service Laterals (connections to buildings)
    for (let j = 0; j < 5; j++) {
      const startPos = Math.random() * 1000;
      utils.push({
        id: `${type}-lat-${i}-${j}`,
        type, color, depth: depth + 2, radius: radius * 0.6,
        path: isVertical
          ? [{x: pos + offset, y: startPos}, {x: pos + offset + (Math.random() > 0.5 ? 100 : -100), y: startPos}]
          : [{x: startPos, y: pos + offset}, {x: startPos, y: pos + offset + (Math.random() > 0.5 ? 100 : -100)}]
      });
    }
  }
  return utils;
};

export const MOCK_UTILITIES = [
  ...generateComplexUtility('water', '#00f7ff', -15, 4, 8),
  ...generateComplexUtility('sewage', '#a855f7', -30, 8, 6),
  ...generateComplexUtility('stormwater', '#94a3b8', -45, 12, 4),
  ...generateComplexUtility('electricity', '#facc15', -10, 2, 12),
  ...generateComplexUtility('gas', '#ef4444', -20, 5, 5),
  ...generateComplexUtility('telecom', '#22c55e', -5, 1.5, 15),
  
  // High-Density Fiber Bundles (Cluster)
  ...Array.from({ length: 8 }).map((_, i) => ({
    id: `fiber-bundle-${i}`, type: 'telecom', color: '#22c55e', depth: -6, radius: 1,
    path: [{x: 540 + (i * 2), y: 0}, {x: 540 + (i * 2), y: 1000}]
  }))
];

export const MOCK_AMENITIES = [
  ...Array.from({ length: 120 }).map((_, i) => ({
    id: `tree-${i}`, type: 'tree',
    x: Math.random() * 1000, y: Math.random() * 1000
  })),
];
