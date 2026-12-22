# RoadPulse: Amritsar Traffic Data Generator
"""
Generates realistic spatio-temporal traffic observations for Amritsar's road network.
Simulates real-world traffic physics, diurnal commuting, pilgrim rush to Golden Temple,
bottleneck choke points (Bhandari Bridge), transit surges, and weather impacts.
"""

import math
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from data.amritsar_network import ROAD_SEGMENTS, JUNCTIONS

def get_pilgrim_multiplier(hour: int, is_weekend: bool, festival_factor: float = 1.0) -> float:
    """Calculates pilgrim traffic intensity for Golden Temple corridors."""
    # Morning Amrit Vela rush: 4:00 - 6:00 AM
    # Evening Aarti / Rehras rush: 18:00 - 21:30 PM
    if 4 <= hour <= 6:
        base = 1.55
    elif 18 <= hour <= 21:
        base = 1.70
    elif 11 <= hour <= 17:
        base = 1.25
    elif 7 <= hour <= 10:
        base = 1.15
    elif hour >= 22 or hour <= 3:
        base = 0.50
    else:
        base = 0.80

    if is_weekend:
        base *= 1.45  # Heavy weekend tourist inflow to Amritsar
    
    return base * festival_factor

def get_commute_multiplier(hour: int, is_weekend: bool) -> float:
    """Calculates office, school, and commercial commute intensity."""
    if is_weekend:
        # Weekend commute is lower, but evening retail is higher
        if 18 <= hour <= 21:
            return 1.40
        elif 12 <= hour <= 17:
            return 1.10
        elif 8 <= hour <= 11:
            return 0.85
        else:
            return 0.40
    else:
        # Weekday: strong morning (8:30-10:30) and evening (17:30-20:30) peaks
        if 8 <= hour <= 10:
            return 1.85
        elif 17 <= hour <= 20:
            return 1.95
        elif 11 <= hour <= 16:
            return 1.20
        elif 21 <= hour <= 23:
            return 0.70
        else:
            return 0.30

def generate_traffic_dataset(days: int = 45, start_date: str = "2026-08-01 00:00:00") -> pd.DataFrame:
    """
    Generates hourly spatio-temporal traffic records for all road segments.
    """
    np.random.seed(42)
    random.seed(42)

    start_dt = datetime.strptime(start_date, "%Y-%m-%d %H:%M:%S")
    total_hours = days * 24

    records = []

    # Pre-determine festival days (e.g., 2 festival surges across 45 days)
    festival_days = {12, 33}

    for step in range(total_hours):
        current_time = start_dt + timedelta(hours=step)
        hour = current_time.hour
        day_of_week = current_time.weekday()  # 0=Monday, 6=Sunday
        is_weekend = day_of_week in [5, 6]
        day_index = step // 24
        is_festival = day_index in festival_days
        festival_factor = 1.8 if is_festival else 1.0

        # Weather simulation: sporadic rain event or winter fog
        # 4% chance of rainstorm in afternoon/evening
        is_rain = (day_index % 9 == 0) and (14 <= hour <= 19)
        # 10% chance of dense morning fog (early hours)
        is_fog = (day_index % 11 == 0) and (4 <= hour <= 8)

        commute_mult = get_commute_multiplier(hour, is_weekend)
        pilgrim_mult = get_pilgrim_multiplier(hour, is_weekend, festival_factor)

        # Segment-specific calculations
        for seg in ROAD_SEGMENTS:
            seg_id = seg["id"]
            free_flow = seg["free_flow_speed"]
            cap_score = seg["capacity_score"]
            road_type = seg["type"]
            dist_km = seg["distance_km"]

            # Base demand determination by road category
            if "historic" in road_type or "walled_city" in road_type:
                # Dominated by Golden Temple / Old City pilgrimage & market rush
                demand_factor = pilgrim_mult * 0.75 + commute_mult * 0.25
            elif "bottleneck" in road_type:
                # Bhandari bridge receives cross-traffic from both Old City and Civil Lines
                demand_factor = (commute_mult * 0.65 + pilgrim_mult * 0.50) / cap_score
            elif "express" in road_type:
                # Airport expressway has smoother flow, flight peaks at 11am-2pm and 7pm-10pm
                airport_surge = 1.25 if (10 <= hour <= 14 or 19 <= hour <= 22) else 0.8
                demand_factor = commute_mult * 0.5 + airport_surge * 0.5
            elif "commercial" in road_type:
                # Lawrence Road, Novelty Chowk, Crystal Chowk
                demand_factor = commute_mult * 0.6 + (1.3 if (18 <= hour <= 21) else 0.8) * 0.4
            elif "transit" in road_type:
                # Railway station / Bus stand
                transit_surge = 1.4 if (7 <= hour <= 11 or 17 <= hour <= 21) else 0.9
                demand_factor = commute_mult * 0.5 + transit_surge * 0.5
            else:
                demand_factor = commute_mult

            # Environmental penalty
            weather_speed_penalty = 0.0
            weather_desc = "Clear"
            if is_rain:
                weather_speed_penalty += 0.25  # 25% drop in speed
                weather_desc = "Monsoon Rain"
            if is_fog:
                weather_speed_penalty += 0.15
                weather_desc = "Dense Fog"

            # Noise and stochastic shock
            noise = np.random.normal(0.0, 0.08)

            # Capacity-constrained traffic speed calculation (Greenshields/BPR inspired)
            # High demand & low capacity score leads to non-linear congestion collapse
            congestion_pressure = (demand_factor / (cap_score + 0.15)) * 0.45 + noise
            congestion_pressure = max(0.05, min(1.25, congestion_pressure))

            # Calculated speed
            speed = free_flow * (1.0 - (congestion_pressure * 0.75)) * (1.0 - weather_speed_penalty)
            # Keep realistic bounds: minimum crawling speed 4.0 km/h, max free_flow
            speed = max(4.0, min(free_flow, speed))

            # Derived congestion index [0.0 = completely free, 1.0 = total gridlock]
            congestion_index = 1.0 - (speed / free_flow)
            congestion_index = round(float(np.clip(congestion_index, 0.0, 1.0)), 3)

            # Categorize Congestion Level
            if congestion_index < 0.28:
                congestion_level = "Normal"
            elif congestion_index < 0.55:
                congestion_level = "Moderate"
            elif congestion_index < 0.78:
                congestion_level = "Heavy"
            else:
                congestion_level = "Severe"

            # Travel delay relative to free flow (minutes)
            free_flow_time_mins = (dist_km / free_flow) * 60.0
            actual_time_mins = (dist_km / speed) * 60.0
            delay_mins = round(max(0.0, actual_time_mins - free_flow_time_mins), 2)

            # Vehicle count proxy
            vehicle_volume = int(round(demand_factor * 850 * cap_score + random.randint(20, 120)))

            records.append({
                "timestamp": current_time.strftime("%Y-%m-%d %H:%M:%S"),
                "step": step,
                "segment_id": seg_id,
                "hour": hour,
                "day_of_week": day_of_week,
                "is_weekend": int(is_weekend),
                "is_festival": int(is_festival),
                "weather": weather_desc,
                "weather_penalty": round(weather_speed_penalty, 2),
                "free_flow_speed": free_flow,
                "capacity_score": cap_score,
                "speed_kmh": round(speed, 2),
                "congestion_index": congestion_index,
                "congestion_level": congestion_level,
                "delay_minutes": delay_mins,
                "travel_time_minutes": round(actual_time_mins, 2),
                "vehicle_volume": vehicle_volume
            })

    df = pd.DataFrame(records)
    return df

if __name__ == "__main__":
    print("Generating Amritsar traffic dataset for 45 days...")
    df = generate_traffic_dataset(days=45)
    output_path = "data/amritsar_traffic_history.csv"
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df)} records saved to {output_path}")
    print(df.head())
