"""
cost_model.py — Centralized cost model for all street interventions.

Base costs (INR):
    Tree:        ₹5,000 / tree
    Bike lane:   ₹15,00,000 / km  (₹15 lakh/km)
    Bus stop:    ₹10,00,000 / stop (₹10 lakh)
    Lane removal:₹5,00,000 / km   (₹5 lakh/km)
    LED upgrade: ₹2,00,000 / km   (₹2 lakh/km)

Excavation surcharge:
    ₹2,000 / metre of road affected (per excavation-requiring intervention)

Conflict severity multiplier (applied to excavation cost only):
    none:   1.0×
    low:    1.2×
    medium: 2.0×
    high:   3.5×

Formula:
    Total = intervention_cost + (excavation_cost × severity_multiplier)
"""

# ---------------------------------------------------------------------------
# Base unit costs (INR)
# ---------------------------------------------------------------------------
COST_PER_TREE_INR        = 5_000        # per tree
COST_BIKE_LANE_PER_KM    = 15_00_000    # ₹15 lakh / km
COST_BUS_STOP_INR        = 10_00_000    # ₹10 lakh each
COST_LANE_REMOVAL_PER_KM = 5_00_000     # ₹5 lakh / km
COST_LED_PER_KM          = 2_00_000     # ₹2 lakh / km

# Excavation: applies to interventions that require digging (bike lane, bus stop, lane removal)
EXCAVATION_COST_PER_M    = 2_000        # ₹2,000 / metre

# Severity → cost multiplier (applied to excavation surcharge only)
SEVERITY_MULTIPLIERS = {
    "none":   1.0,
    "low":    1.2,
    "medium": 2.0,
    "high":   3.5,
}


def _severity_label(n_conflicts: int) -> str:
    """Map conflict count to severity label."""
    if n_conflicts == 0:
        return "none"
    elif n_conflicts == 1:
        return "low"
    elif n_conflicts <= 3:
        return "medium"
    else:
        return "high"


def compute_cost_breakdown(
    length_m: float,
    n_conflicts: int = 0,
    n_trees: int = 0,
    has_bike_lane: bool = False,
    has_bus_stop: bool = False,
    has_lane_removal: bool = False,
    has_led: bool = False,
) -> dict:
    """
    Compute a fully detailed, structured cost breakdown for all applied
    interventions on a single road edge.

    Args:
        length_m:         Length of the affected road edge in metres.
        n_conflicts:      Number of utility conflicts detected on this edge.
        n_trees:          Number of trees to plant (0 = no tree intervention).
        has_bike_lane:    Whether a bike lane intervention is applied.
        has_bus_stop:     Whether a bus stop is added.
        has_lane_removal: Whether a lane is being removed.
        has_led:          Whether LED lighting is being upgraded.

    Returns:
        {
          "trees_cost"         : float,   # ₹5,000 × n_trees
          "bike_lane_cost"     : float,   # ₹15L/km × length
          "bus_stop_cost"      : float,   # ₹10L flat
          "lane_removal_cost"  : float,   # ₹5L/km × length
          "led_cost"           : float,   # ₹2L/km × length
          "intervention_cost"  : float,   # sum of above
          "excavation_cost_base": float,  # ₹2,000 × length_m (only if dig required)
          "severity"           : str,     # "none" | "low" | "medium" | "high"
          "multiplier"         : float,   # severity multiplier
          "excavation_cost"    : float,   # base × multiplier
          "final_cost"         : float,   # intervention_cost + excavation_cost
        }
    """
    length_km = length_m / 1000.0

    # --- Individual intervention costs ---
    trees_cost        = n_trees * COST_PER_TREE_INR
    bike_lane_cost    = COST_BIKE_LANE_PER_KM    * length_km if has_bike_lane    else 0.0
    bus_stop_cost     = COST_BUS_STOP_INR                    if has_bus_stop     else 0.0
    lane_removal_cost = COST_LANE_REMOVAL_PER_KM * length_km if has_lane_removal else 0.0
    led_cost          = COST_LED_PER_KM          * length_km if has_led          else 0.0

    intervention_cost = (trees_cost + bike_lane_cost + bus_stop_cost
                         + lane_removal_cost + led_cost)

    # --- Excavation surcharge (only for interventions that require digging) ---
    requires_excavation = has_bike_lane or has_bus_stop or has_lane_removal
    excavation_cost_base = EXCAVATION_COST_PER_M * length_m if requires_excavation else 0.0

    # --- Severity multiplier ---
    severity  = _severity_label(n_conflicts)
    multiplier = SEVERITY_MULTIPLIERS[severity]
    excavation_cost = excavation_cost_base * multiplier

    final_cost = intervention_cost + excavation_cost

    return {
        "trees_cost":           round(trees_cost,          2),
        "bike_lane_cost":       round(bike_lane_cost,      2),
        "bus_stop_cost":        round(bus_stop_cost,       2),
        "lane_removal_cost":    round(lane_removal_cost,   2),
        "led_cost":             round(led_cost,            2),
        "intervention_cost":    round(intervention_cost,   2),
        "excavation_cost_base": round(excavation_cost_base,2),
        "severity":             severity,
        "multiplier":           multiplier,
        "excavation_cost":      round(excavation_cost,     2),
        "final_cost":           round(final_cost,          2),
    }


def aggregate_cost_breakdown(breakdowns: list[dict]) -> dict:
    """
    Sum a list of per-edge cost breakdowns into a single project total.

    Args:
        breakdowns: List of dicts returned by compute_cost_breakdown().

    Returns:
        Single dict with all cost keys summed; severity is the worst across edges.
    """
    if not breakdowns:
        return compute_cost_breakdown(length_m=0)

    SEVERITY_ORDER = ["none", "low", "medium", "high"]
    worst_severity = "none"
    totals = {k: 0.0 for k in breakdowns[0] if k not in ("severity", "multiplier")}

    for bd in breakdowns:
        for k in totals:
            totals[k] += bd.get(k, 0.0)
        if SEVERITY_ORDER.index(bd["severity"]) > SEVERITY_ORDER.index(worst_severity):
            worst_severity = bd["severity"]

    totals["severity"]   = worst_severity
    totals["multiplier"] = SEVERITY_MULTIPLIERS[worst_severity]
    totals["final_cost"] = round(totals["final_cost"], 2)
    return totals
