# PROJECT CELESTIA: Urban Infrastructure Digital Twin
### Case Study: JP Nagar Sector, Bangalore

## 1. Executive Summary
Project Celestia is an advanced Urban Planning and Digital Twin platform designed to simulate, analyze, and approve municipal interventions in high-density urban environments. By integrating a Blender-quality 3D engine with a real-time Subsurface Infrastructure Engine, Celestia allows planners to "see through the ground" and detect conflicts with buried utilities before construction begins.

---

## 2. The Solution Architecture

### A. The 3D Visualization Engine (Blender Mode)
*   **Aesthetic**: "Architectural Clay Render" (Matte white/grey silhouettes).
*   **Lighting**: Studio-grade lighting using `ContactShadows` and `Environment` presets.
*   **Scale**: High-density modeling of over 150+ building units, infrastructure towers, and environmental assets (trees/amenities).

### B. The Subsurface Infrastructure Engine (Holographic X-Ray)
Celestia visualizes 6 critical engineering layers that are traditionally "invisible" during the planning phase:
1.  ⚡ **Electricity (Yellow)**: High-voltage conduits at -10m.
2.  💎 **Water Mains (Cyan)**: High-pressure distribution at -15m.
3.  🔴 **Gas Supply (Red)**: Specialized industrial piping at -20m.
4.  🟢 **Fiber / Telecom (Green)**: Communication backbone at -5m.
5.  🟣 **Sewage Lines (Purple)**: Deep-level waste management at -30m.
6.  🔘 **Stormwater (Grey)**: Massive flood-prevention pipelines at -45m.

### C. AI Conflict & Feasibility Engine
*   **Spatial Analysis**: Real-time detection of foundation collisions with subsurface utilities.
*   **Intelligence Report**: A central modal providing a "Feasibility Score" (0-100), estimated cost (₹L), and strategic AI recommendations to fix detected errors.
*   **Command workflow**: A "Review-and-Commit" system where interventions are only implemented after formal approval.

---

## 3. Technology Stack (The "How It Was Built")

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Framework** | React (Vite) | Core application architecture and component logic. |
| **3D Rendering** | Three.js / React Three Fiber | High-performance WebGL rendering of the urban model. |
| **3D Tools** | React Three Drei | Essential helpers for Perspective Cameras, Orbit Controls, and Text Labels. |
| **Animations** | Framer Motion | Smooth, cinematic UI transitions and modal entry effects. |
| **Styling** | Tailwind CSS / Vanilla CSS | Professional "Blueprint-style" HUD and technical dashboard. |
| **Logic** | TypeScript | Type-safe handling of complex utility paths and building state. |

---

## 4. Operational Workflow
1.  **Survey (Blueprint Mode)**: Planners use the 2D CAD interface to assess the overall urban layout and grid spacing.
2.  **Simulate (3D Mode)**: Switch to the Blender-style view for spatial depth perception and architectural impact review.
3.  **X-Ray Analysis**: Toggle the Utility Layer to reveal the complex web of buried infrastructure.
4.  **Intervention**: Drag and drop new buildings or amenities (e.g., Network Towers) onto the map.
5.  **Intelligence Review**: Use the AI-generated report to identify "ERR" codes (e.g., Foundation hitting 11kV Power Cable).
6.  **Approval**: Click "APPROVE_FOR_IMPLEMENTATION" to finalize the change in the city's master state.

---

## 5. Future Roadmap
*   **OSM Integration**: Live ingestion of OpenStreetMap GeoJSON data for real-world Bangalore coordinates.
*   **Traffic Simulation**: Real-time pedestrian and vehicle flow modeling in the 3D view.
*   **Sustainability KPIs**: Solar potential mapping for every building roof in the sector.
