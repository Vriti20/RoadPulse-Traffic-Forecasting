# RoadPulse: Amritsar Road Network & Geographic Topology
"""
Defines real-world junctions, arterial corridors, and road segments
for the city of Amritsar, Punjab, India.
Includes accurate GPS coordinates, segment connections, and road classifications.
"""

# Amritsar Center Point: Lat: 31.6340, Lon: 74.8723

JUNCTIONS = {
    "golden_temple": {
        "id": "golden_temple",
        "name": "Golden Temple (Harmandir Sahib)",
        "lat": 31.6200,
        "lon": 74.8765,
        "type": "pilgrimage_hub",
        "zone": "Walled City",
        "description": "Primary spiritual & tourist landmark, heavy pedestrian & e-rickshaw density"
    },
    "hall_gate": {
        "id": "hall_gate",
        "name": "Hall Gate",
        "lat": 31.6288,
        "lon": 74.8752,
        "type": "historic_gate",
        "zone": "Walled City Entrance",
        "description": "Historic gateway connecting the walled city to modern commercial zones"
    },
    "bhandari_bridge": {
        "id": "bhandari_bridge",
        "name": "Bhandari Bridge (Over Railway)",
        "lat": 31.6315,
        "lon": 74.8728,
        "type": "critical_bottleneck",
        "zone": "Railway Overbridge",
        "description": "Amritsar's most critical bottleneck connecting Old City to Civil Lines"
    },
    "railway_station": {
        "id": "railway_station",
        "name": "Amritsar Junction Railway Station",
        "lat": 31.6339,
        "lon": 74.8655,
        "type": "transit_hub",
        "zone": "Gol Bagh",
        "description": "Major northern railway terminal with continuous passenger flow"
    },
    "crystal_chowk": {
        "id": "crystal_chowk",
        "name": "Crystal Chowk",
        "lat": 31.6358,
        "lon": 74.8790,
        "type": "commercial_hub",
        "zone": "Civil Lines",
        "description": "Busiest shopping and dining intersection in modern Amritsar"
    },
    "novelty_chowk": {
        "id": "novelty_chowk",
        "name": "Novelty Chowk (Lawrence Road)",
        "lat": 31.6415,
        "lon": 74.8768,
        "type": "commercial_junction",
        "zone": "Civil Lines",
        "description": "Prime retail and food corridor crossing"
    },
    "mall_road": {
        "id": "mall_road",
        "name": "Mall Road / Kachehri Chowk",
        "lat": 31.6450,
        "lon": 74.8720,
        "type": "administrative_hub",
        "zone": "Civil Lines",
        "description": "District courts, government offices, and upscale hotel corridor"
    },
    "ranjit_avenue": {
        "id": "ranjit_avenue",
        "name": "Ranjit Avenue (Gumtala Bypass)",
        "lat": 31.6582,
        "lon": 74.8580,
        "type": "modern_district",
        "zone": "North-West Extension",
        "description": "Modern commercial, corporate office complexes and restaurant strip"
    },
    "airport_road_chowk": {
        "id": "airport_road_chowk",
        "name": "Raja Sansi Airport Road Junction",
        "lat": 31.6780,
        "lon": 74.8250,
        "type": "express_corridor",
        "zone": "Airport Expressway",
        "description": "Gateway corridor to Sri Guru Ram Dass Jee International Airport"
    },
    "bus_stand": {
        "id": "bus_stand",
        "name": "Shaheed Madan Lal Dhingra ISBT (Bus Stand)",
        "lat": 31.6245,
        "lon": 74.8870,
        "type": "transit_hub",
        "zone": "GT Road East",
        "description": "Interstate bus terminal with dense bus and auto-rickshaw traffic"
    },
    "durgiana_mandir": {
        "id": "durgiana_mandir",
        "name": "Durgiana Temple / Hathi Gate",
        "lat": 31.6300,
        "lon": 74.8620,
        "type": "pilgrimage_hub",
        "zone": "Old City West",
        "description": "Historic religious complex with surrounding market lanes"
    },
    "putligarh_chowk": {
        "id": "putligarh_chowk",
        "name": "Putligarh Chowk (GT Road West)",
        "lat": 31.6280,
        "lon": 74.8450,
        "type": "industrial_junction",
        "zone": "West Suburb",
        "description": "Dense shopping bazaar and gateway to Chheharta industrial area"
    },
    "majitha_road": {
        "id": "majitha_road",
        "name": "Majitha Road / Guru Nanak Dev Hospital",
        "lat": 31.6550,
        "lon": 74.8850,
        "type": "institutional_corridor",
        "zone": "North Suburb",
        "description": "Medical colleges, hospitals, and northern suburban commuter artery"
    },
    "batala_road": {
        "id": "batala_road",
        "name": "Batala Road / Celebration Mall",
        "lat": 31.6490,
        "lon": 74.9010,
        "type": "arterial_junction",
        "zone": "North-East Outskirts",
        "description": "Heavy suburban commuter traffic heading towards Batala and Gurdaspur"
    },
    "sultanwind_gate": {
        "id": "sultanwind_gate",
        "name": "Sultanwind Gate & Chowk",
        "lat": 31.6140,
        "lon": 74.8890,
        "type": "suburban_hub",
        "zone": "South-East Radial",
        "description": "South-eastern exit connecting to Tarn Taran and bypass"
    },
    "tara_wala_pul": {
        "id": "tara_wala_pul",
        "name": "Tara Wala Pul (Circular Road)",
        "lat": 31.6190,
        "lon": 74.8960,
        "type": "circular_corridor",
        "zone": "East Bypass",
        "description": "Bridge over canal connecting GT road to south-eastern sectors"
    }
}

# Road Segments connecting Junctions with geometry polylines, length (km), speed limit (km/h)
# and road category capacity.
ROAD_SEGMENTS = [
    {
        "id": "seg_01",
        "name": "Heritage Street (Hall Gate to Golden Temple)",
        "from": "hall_gate",
        "to": "golden_temple",
        "distance_km": 1.1,
        "free_flow_speed": 22.0,  # Narrow historic pedestrianized & slow vehicle street
        "capacity_score": 0.55,
        "type": "historic_pedestrian",
        "coordinates": [
            [31.6288, 74.8752],
            [31.6255, 74.8760],
            [31.6225, 74.8762],
            [31.6200, 74.8765]
        ]
    },
    {
        "id": "seg_02",
        "name": "Hall Bazaar - Bhandari Bridge Connector",
        "from": "hall_gate",
        "to": "bhandari_bridge",
        "distance_km": 0.8,
        "free_flow_speed": 30.0,
        "capacity_score": 0.65,
        "type": "arterial",
        "coordinates": [
            [31.6288, 74.8752],
            [31.6300, 74.8740],
            [31.6315, 74.8728]
        ]
    },
    {
        "id": "seg_03",
        "name": "Bhandari Bridge Bottleneck Overbridge",
        "from": "bhandari_bridge",
        "to": "crystal_chowk",
        "distance_km": 0.9,
        "free_flow_speed": 35.0,
        "capacity_score": 0.45,  # High congestion vulnerability
        "type": "bottleneck_bridge",
        "coordinates": [
            [31.6315, 74.8728],
            [31.6335, 74.8755],
            [31.6358, 74.8790]
        ]
    },
    {
        "id": "seg_04",
        "name": "Station Link (Railway Station to Bhandari Bridge)",
        "from": "railway_station",
        "to": "bhandari_bridge",
        "distance_km": 1.0,
        "free_flow_speed": 30.0,
        "capacity_score": 0.60,
        "type": "transit_connector",
        "coordinates": [
            [31.6339, 74.8655],
            [31.6325, 74.8690],
            [31.6315, 74.8728]
        ]
    },
    {
        "id": "seg_05",
        "name": "Cooper Road (Crystal Chowk to Novelty Chowk)",
        "from": "crystal_chowk",
        "to": "novelty_chowk",
        "distance_km": 0.7,
        "free_flow_speed": 32.0,
        "capacity_score": 0.70,
        "type": "commercial_arterial",
        "coordinates": [
            [31.6358, 74.8790],
            [31.6385, 74.8780],
            [31.6415, 74.8768]
        ]
    },
    {
        "id": "seg_06",
        "name": "Lawrence Road Prime Retail Corridor",
        "from": "novelty_chowk",
        "to": "mall_road",
        "distance_km": 0.9,
        "free_flow_speed": 35.0,
        "capacity_score": 0.75,
        "type": "commercial_arterial",
        "coordinates": [
            [31.6415, 74.8768],
            [31.6432, 74.8745],
            [31.6450, 74.8720]
        ]
    },
    {
        "id": "seg_07",
        "name": "Kachehri - Ranjit Avenue Express Link",
        "from": "mall_road",
        "to": "ranjit_avenue",
        "distance_km": 2.2,
        "free_flow_speed": 45.0,
        "capacity_score": 0.85,
        "type": "wide_arterial",
        "coordinates": [
            [31.6450, 74.8720],
            [31.6510, 74.8660],
            [31.6582, 74.8580]
        ]
    },
    {
        "id": "seg_08",
        "name": "Airport Expressway Corridor",
        "from": "ranjit_avenue",
        "to": "airport_road_chowk",
        "distance_km": 4.1,
        "free_flow_speed": 60.0,
        "capacity_score": 0.95,
        "type": "expressway",
        "coordinates": [
            [31.6582, 74.8580],
            [31.6660, 74.8420],
            [31.6780, 74.8250]
        ]
    },
    {
        "id": "seg_09",
        "name": "GT Road East (Bus Stand to Crystal Chowk)",
        "from": "bus_stand",
        "to": "crystal_chowk",
        "distance_km": 1.6,
        "free_flow_speed": 38.0,
        "capacity_score": 0.70,
        "type": "arterial",
        "coordinates": [
            [31.6245, 74.8870],
            [31.6295, 74.8840],
            [31.6358, 74.8790]
        ]
    },
    {
        "id": "seg_10",
        "name": "Circular Road South (Golden Temple to Bus Stand)",
        "from": "golden_temple",
        "to": "bus_stand",
        "distance_km": 1.4,
        "free_flow_speed": 26.0,
        "capacity_score": 0.50,
        "type": "walled_city_perimeter",
        "coordinates": [
            [31.6200, 74.8765],
            [31.6210, 74.8820],
            [31.6245, 74.8870]
        ]
    },
    {
        "id": "seg_11",
        "name": "Gol Bagh link (Railway Station to Durgiana Mandir)",
        "from": "railway_station",
        "to": "durgiana_mandir",
        "distance_km": 0.6,
        "free_flow_speed": 28.0,
        "capacity_score": 0.65,
        "type": "collector",
        "coordinates": [
            [31.6339, 74.8655],
            [31.6320, 74.8635],
            [31.6300, 74.8620]
        ]
    },
    {
        "id": "seg_12",
        "name": "Hathi Gate - Hall Gate Perimeter Link",
        "from": "durgiana_mandir",
        "to": "hall_gate",
        "distance_km": 1.3,
        "free_flow_speed": 25.0,
        "capacity_score": 0.55,
        "type": "walled_city_perimeter",
        "coordinates": [
            [31.6300, 74.8620],
            [31.6285, 74.8685],
            [31.6288, 74.8752]
        ]
    },
    {
        "id": "seg_13",
        "name": "GT Road West (Station to Putligarh Chowk)",
        "from": "railway_station",
        "to": "putligarh_chowk",
        "distance_km": 2.1,
        "free_flow_speed": 36.0,
        "capacity_score": 0.68,
        "type": "arterial",
        "coordinates": [
            [31.6339, 74.8655],
            [31.6310, 74.8550],
            [31.6280, 74.8450]
        ]
    },
    {
        "id": "seg_14",
        "name": "Majitha Road Corridor (Novelty Chowk to GNDH)",
        "from": "novelty_chowk",
        "to": "majitha_road",
        "distance_km": 1.7,
        "free_flow_speed": 40.0,
        "capacity_score": 0.75,
        "type": "radial_arterial",
        "coordinates": [
            [31.6415, 74.8768],
            [31.6480, 74.8810],
            [31.6550, 74.8850]
        ]
    },
    {
        "id": "seg_15",
        "name": "Mall Road to Majitha Road Link",
        "from": "mall_road",
        "to": "majitha_road",
        "distance_km": 1.6,
        "free_flow_speed": 42.0,
        "capacity_score": 0.80,
        "type": "connecting_corridor",
        "coordinates": [
            [31.6450, 74.8720],
            [31.6500, 74.8780],
            [31.6550, 74.8850]
        ]
    },
    {
        "id": "seg_16",
        "name": "Batala Road Link (Crystal Chowk to Celebration Mall)",
        "from": "crystal_chowk",
        "to": "batala_road",
        "distance_km": 2.5,
        "free_flow_speed": 38.0,
        "capacity_score": 0.68,
        "type": "suburban_arterial",
        "coordinates": [
            [31.6358, 74.8790],
            [31.6420, 74.8900],
            [31.6490, 74.9010]
        ]
    },
    {
        "id": "seg_17",
        "name": "Sultanwind Road (Bus Stand to Sultanwind Gate)",
        "from": "bus_stand",
        "to": "sultanwind_gate",
        "distance_km": 1.2,
        "free_flow_speed": 30.0,
        "capacity_score": 0.60,
        "type": "radial_collector",
        "coordinates": [
            [31.6245, 74.8870],
            [31.6190, 74.8880],
            [31.6140, 74.8890]
        ]
    },
    {
        "id": "seg_18",
        "name": "Canal Bypass (Sultanwind Gate to Tara Wala Pul)",
        "from": "sultanwind_gate",
        "to": "tara_wala_pul",
        "distance_km": 0.9,
        "free_flow_speed": 40.0,
        "capacity_score": 0.75,
        "type": "bypass_link",
        "coordinates": [
            [31.6140, 74.8890],
            [31.6165, 74.8930],
            [31.6190, 74.8960]
        ]
    },
    {
        "id": "seg_19",
        "name": "GT Outer Ring (Tara Wala Pul to Bus Stand)",
        "from": "tara_wala_pul",
        "to": "bus_stand",
        "distance_km": 1.1,
        "free_flow_speed": 42.0,
        "capacity_score": 0.78,
        "type": "arterial",
        "coordinates": [
            [31.6190, 74.8960],
            [31.6220, 74.8910],
            [31.6245, 74.8870]
        ]
    },
    {
        "id": "seg_20",
        "name": "Mall Road Northern Ring to Airport Junction",
        "from": "mall_road",
        "to": "airport_road_chowk",
        "distance_km": 5.2,
        "free_flow_speed": 55.0,
        "capacity_score": 0.90,
        "type": "arterial_expressway",
        "coordinates": [
            [31.6450, 74.8720],
            [31.6620, 74.8500],
            [31.6780, 74.8250]
        ]
    }
]

# Amritsar Geographic Zones & Infrastructure Features (Instant Offline Cartography)
AMRITSAR_GEOGRAPHY = [
    # 1. Old Walled City Historic Zone
    {
        "type": "district",
        "name": "Historic Walled City",
        "color": "#1e293b",
        "fill_color": "#182030",
        "fill_opacity": 0.6,
        "coordinates": [
            [31.6295, 74.8690],
            [31.6288, 74.8752],
            [31.6265, 74.8820],
            [31.6210, 74.8850],
            [31.6150, 74.8860],
            [31.6140, 74.8780],
            [31.6170, 74.8680],
            [31.6230, 74.8640],
            [31.6295, 74.8690]
        ]
    },
    # 2. Company Bagh (Ram Bagh Historic Gardens)
    {
        "type": "park",
        "name": "Ram Bagh / Company Bagh",
        "color": "#065f46",
        "fill_color": "#047857",
        "fill_opacity": 0.45,
        "coordinates": [
            [31.6420, 74.8770],
            [31.6470, 74.8750],
            [31.6490, 74.8830],
            [31.6440, 74.8850],
            [31.6420, 74.8770]
        ]
    },
    # 3. Gol Bagh Historic Park
    {
        "type": "park",
        "name": "Gol Bagh",
        "color": "#065f46",
        "fill_color": "#059669",
        "fill_opacity": 0.4,
        "coordinates": [
            [31.6310, 74.8640],
            [31.6335, 74.8635],
            [31.6330, 74.8680],
            [31.6305, 74.8670],
            [31.6310, 74.8640]
        ]
    },
    # 4. Ranjit Avenue Commercial District
    {
        "type": "district",
        "name": "Ranjit Avenue Commercial Sector",
        "color": "#334155",
        "fill_color": "#1e293b",
        "fill_opacity": 0.5,
        "coordinates": [
            [31.6520, 74.8520],
            [31.6620, 74.8480],
            [31.6650, 74.8620],
            [31.6550, 74.8660],
            [31.6520, 74.8520]
        ]
    },
    # 5. Upper Bari Doab Canal (Water Body)
    {
        "type": "water",
        "name": "Upper Bari Doab Canal",
        "color": "#0284c7",
        "weight": 4.5,
        "coordinates": [
            [31.6100, 74.9020],
            [31.6160, 74.8980],
            [31.6250, 74.8950],
            [31.6380, 74.8970],
            [31.6520, 74.9080],
            [31.6650, 74.9200]
        ]
    },
    # 6. Northern Railway Main Track Corridor
    {
        "type": "railway",
        "name": "Northern Railway Track",
        "color": "#475569",
        "weight": 3,
        "dash_array": "6, 6",
        "coordinates": [
            [31.6260, 74.8350],
            [31.6300, 74.8500],
            [31.6339, 74.8655],
            [31.6320, 74.8730],
            [31.6300, 74.8850],
            [31.6280, 74.9000],
            [31.6260, 74.9200]
        ]
    },
    # 7. Amritsar Outer Ring Expressway Corridor
    {
        "type": "ring_road",
        "name": "Outer Ring Bypass",
        "color": "#334155",
        "weight": 3.5,
        "coordinates": [
            [31.6100, 74.8700],
            [31.6080, 74.8850],
            [31.6140, 74.9050],
            [31.6300, 74.9180],
            [31.6500, 74.9120],
            [31.6700, 74.8800],
            [31.6850, 74.8400],
            [31.6780, 74.8250]
        ]
    }
]

def get_network_geojson():
    """Generates standard GeoJSON format for Leaflet mapping."""
    features = []
    
    # 1. Add background geographic features (parks, districts, canal, railway)
    for geo in AMRITSAR_GEOGRAPHY:
        if "fill_color" in geo:
            # Polygon
            coords_geojson = [[[pt[1], pt[0]] for pt in geo["coordinates"]]]
            geom_type = "Polygon"
        else:
            # LineString
            coords_geojson = [[pt[1], pt[0]] for pt in geo["coordinates"]]
            geom_type = "LineString"

        features.append({
            "type": "Feature",
            "geometry": {
                "type": geom_type,
                "coordinates": coords_geojson
            },
            "properties": {
                "is_geography": True,
                "geo_type": geo["type"],
                "name": geo["name"],
                "color": geo.get("color", "#334155"),
                "fill_color": geo.get("fill_color", "#1e293b"),
                "fill_opacity": geo.get("fill_opacity", 0.3),
                "weight": geo.get("weight", 2),
                "dash_array": geo.get("dash_array", None)
            }
        })

    # 2. Add road segments as LineStrings
    for seg in ROAD_SEGMENTS:
        coords_geojson = [[pt[1], pt[0]] for pt in seg["coordinates"]]
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "LineString",
                "coordinates": coords_geojson
            },
            "properties": {
                "id": seg["id"],
                "name": seg["name"],
                "from_junction": seg["from"],
                "to_junction": seg["to"],
                "distance_km": seg["distance_km"],
                "free_flow_speed": seg["free_flow_speed"],
                "capacity_score": seg["capacity_score"],
                "road_type": seg["type"]
            }
        })
        
    # 3. Add junctions as Points
    for j_id, j_data in JUNCTIONS.items():
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [j_data["lon"], j_data["lat"]]
            },
            "properties": {
                "id": j_data["id"],
                "name": j_data["name"],
                "type": j_data["type"],
                "zone": j_data["zone"],
                "description": j_data["description"],
                "is_junction": True
            }
        })
        
    return {
        "type": "FeatureCollection",
        "features": features
    }
