"""
interventions — Pure functions that mutate road edge attributes.

Public API:
    add_trees(edges, edge_index, n, canopy_type, conflict_multiplier)
    remove_lane(edges, edge_index, conflict_multiplier)
    add_bus_stop(edges, edge_index, conflict_multiplier)
    add_bike_lane(edges, edge_index, conflict_multiplier)
    upgrade_led_lighting(edges, edge_index, conflict_multiplier)
    INTERVENTION_REGISTRY: dict mapping name → function
"""

from .actions import (
    add_trees,
    remove_lane,
    add_bus_stop,
    add_bike_lane,
    upgrade_led_lighting,
    INTERVENTION_REGISTRY,
)

__all__ = [
    "add_trees",
    "remove_lane",
    "add_bus_stop",
    "add_bike_lane",
    "upgrade_led_lighting",
    "INTERVENTION_REGISTRY",
]
