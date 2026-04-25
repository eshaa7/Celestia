"""
actions.py — Unified API for all five intervention functions.

Each function follows the same contract:
    f(edges: GeoDataFrame, edge_index, ..., conflict_multiplier=1.0)
    → (updated_edges: GeoDataFrame, metadata: dict)

Import from here rather than the individual modules for convenience.
"""

from .trees       import add_trees
from .lane_removal import remove_lane
from .bus_stop    import add_bus_stop
from .bike_lane   import add_bike_lane
from .led_lighting import upgrade_led_lighting

INTERVENTION_REGISTRY = {
    "add_trees":            add_trees,
    "remove_lane":          remove_lane,
    "add_bus_stop":         add_bus_stop,
    "add_bike_lane":        add_bike_lane,
    "upgrade_led_lighting": upgrade_led_lighting,
}

__all__ = [
    "add_trees",
    "remove_lane",
    "add_bus_stop",
    "add_bike_lane",
    "upgrade_led_lighting",
    "INTERVENTION_REGISTRY",
]
