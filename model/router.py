# RoadPulse: Routing Engine & Hotspot Bottleneck Analyzer
"""
Implements dynamic congestion-aware shortest path routing using NetworkX
and calculates junction stress / bottleneck hotspot analytics for Amritsar.
"""

import networkx as nx
from data.amritsar_network import JUNCTIONS, ROAD_SEGMENTS

class AmritsarTrafficRouter:
    """
    Traffic-aware routing and junction stress analytics engine for Amritsar.
    """
    def __init__(self):
        self.base_graph = nx.DiGraph()
        self._init_network()

    def _init_network(self):
        for j_id, j_data in JUNCTIONS.items():
            self.base_graph.add_node(
                j_id,
                name=j_data["name"],
                lat=j_data["lat"],
                lon=j_data["lon"],
                type=j_data["type"],
                zone=j_data["zone"]
            )
            
        # Add edges in both directions (Amritsar arterials are bi-directional)
        for seg in ROAD_SEGMENTS:
            u = seg["from"]
            v = seg["to"]
            dist = seg["distance_km"]
            ff_speed = seg["free_flow_speed"]
            base_time = (dist / ff_speed) * 60.0  # in minutes
            
            # Forward
            self.base_graph.add_edge(
                u, v,
                id=seg["id"],
                distance_km=dist,
                free_flow_speed=ff_speed,
                base_time=base_time,
                weight=base_time,
                coordinates=seg["coordinates"]
            )
            # Reverse
            rev_coords = list(reversed(seg["coordinates"]))
            self.base_graph.add_edge(
                v, u,
                id=seg["id"] + "_rev",
                distance_km=dist,
                free_flow_speed=ff_speed,
                base_time=base_time,
                weight=base_time,
                coordinates=rev_coords
            )

    def find_route(self, origin_id: str, destination_id: str, predicted_segments: dict):
        """
        Finds optimal route comparing:
        1. Base free-flow route
        2. Dynamic congestion-avoidance ML route
        """
        if origin_id not in self.base_graph or destination_id not in self.base_graph:
            return None

        # Build dynamic weighted graph
        dynamic_graph = self.base_graph.copy()
        for u, v, data in dynamic_graph.edges(data=True):
            seg_id = data["id"].replace("_rev", "")
            if seg_id in predicted_segments:
                seg_pred = predicted_segments[seg_id]
                pred_time = seg_pred["travel_time_minutes"]
                # Add congestion penalty to heavily jammed roads to encourage smart detour
                cong_idx = seg_pred["congestion_index"]
                dynamic_weight = pred_time * (1.0 + (cong_idx ** 2) * 1.5)
                dynamic_graph[u][v]["weight"] = dynamic_weight
                dynamic_graph[u][v]["actual_time"] = pred_time
            else:
                dynamic_graph[u][v]["weight"] = data["base_time"]
                dynamic_graph[u][v]["actual_time"] = data["base_time"]

        try:
            # Optimal route with ML traffic weighting
            opt_path = nx.shortest_path(dynamic_graph, source=origin_id, target=destination_id, weight="weight")
            
            # Free flow baseline route (shortest physical / free-flow time)
            base_path = nx.shortest_path(self.base_graph, source=origin_id, target=destination_id, weight="base_time")
        except nx.NetworkXNoPath:
            return None

        def extract_route_details(path, graph_to_use):
            coords = []
            total_dist = 0.0
            total_time = 0.0
            base_free_flow_time = 0.0
            max_cong = 0.0
            segments_traversed = []

            for i in range(len(path) - 1):
                u = path[i]
                v = path[i+1]
                edge_data = graph_to_use[u][v]
                seg_id = edge_data["id"].replace("_rev", "")
                
                # Append coordinates
                edge_coords = edge_data["coordinates"]
                if i > 0 and coords:
                    coords.extend(edge_coords[1:])
                else:
                    coords.extend(edge_coords)
                    
                dist = edge_data["distance_km"]
                total_dist += dist
                
                if seg_id in predicted_segments:
                    p = predicted_segments[seg_id]
                    total_time += p["travel_time_minutes"]
                    base_free_flow_time += (dist / p["free_flow_speed"]) * 60.0
                    if p["congestion_index"] > max_cong:
                        max_cong = p["congestion_index"]
                    segments_traversed.append(p)
                else:
                    total_time += edge_data["base_time"]
                    base_free_flow_time += edge_data["base_time"]

            delay = max(0.0, total_time - base_free_flow_time)
            return {
                "path_nodes": path,
                "node_names": [JUNCTIONS[n]["name"] for n in path],
                "coordinates": coords,
                "distance_km": round(total_dist, 2),
                "predicted_time_mins": round(total_time, 1),
                "free_flow_time_mins": round(base_free_flow_time, 1),
                "delay_mins": round(delay, 1),
                "max_congestion_index": round(max_cong, 2),
                "segments": segments_traversed
            }

        optimal_details = extract_route_details(opt_path, dynamic_graph)
        
        # Check if detour exists
        alternative_details = None
        if base_path != opt_path:
            alternative_details = extract_route_details(base_path, dynamic_graph)

        return {
            "origin": JUNCTIONS[origin_id],
            "destination": JUNCTIONS[destination_id],
            "recommended_route": optimal_details,
            "standard_route": alternative_details,
            "has_traffic_detour": base_path != opt_path
        }

    def analyze_junction_hotspots(self, predicted_segments: dict):
        """
        Calculates stress scores and rankings for Amritsar junctions
        based on converging segment congestion levels and delays.
        """
        junction_stats = {}
        for j_id, j_info in JUNCTIONS.items():
            junction_stats[j_id] = {
                "id": j_id,
                "name": j_info["name"],
                "lat": j_info["lat"],
                "lon": j_info["lon"],
                "type": j_info["type"],
                "zone": j_info["zone"],
                "description": j_info["description"],
                "connected_segments": [],
                "congestion_indices": [],
                "total_delays": 0.0,
                "average_speed": 0.0,
                "critical_level": "Normal"
            }

        for seg_id, seg_pred in predicted_segments.items():
            u = seg_pred["from_junction"]
            v = seg_pred["to_junction"]
            cong = seg_pred["congestion_index"]
            delay = seg_pred["delay_minutes"]
            spd = seg_pred["predicted_speed_kmh"]

            for j in [u, v]:
                if j in junction_stats:
                    junction_stats[j]["connected_segments"].append(seg_pred["name"])
                    junction_stats[j]["congestion_indices"].append(cong)
                    junction_stats[j]["total_delays"] += delay

        hotspot_list = []
        for j_id, stat in junction_stats.items():
            indices = stat["congestion_indices"]
            if indices:
                avg_cong = round(sum(indices) / len(indices), 3)
                max_cong = max(indices)
                # Stress score blends average and max peak pressure
                stress_score = round(0.55 * avg_cong + 0.45 * max_cong, 3)
            else:
                avg_cong = 0.0
                stress_score = 0.0

            if stress_score > 0.72:
                level = "Severe Bottleneck"
                badge_class = "danger"
            elif stress_score > 0.50:
                level = "Heavy Congestion"
                badge_class = "warning"
            elif stress_score > 0.30:
                level = "Moderate Flow"
                badge_class = "info"
            else:
                level = "Free Flow"
                badge_class = "success"

            stat["stress_score"] = stress_score
            stat["avg_congestion"] = avg_cong
            stat["status_level"] = level
            stat["badge_class"] = badge_class
            stat["total_delay_mins"] = round(stat["total_delays"], 1)
            hotspot_list.append(stat)

        # Sort by stress score descending
        hotspot_list.sort(key=lambda x: x["stress_score"], reverse=True)
        return hotspot_list
