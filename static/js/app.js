/**
 * RoadPulse — Amritsar Traffic AI Forecasting & Dynamic Map Client
 * High-Clarity Edition: Instant Vector Cartography, Multi-Basemap Tiles, Double-Stroke Arterials & Speed Pills
 */

// Amritsar Center Coordinates & Framing
const AMRITSAR_CENTER = [31.6360, 74.8720];
const DEFAULT_ZOOM = 13.4;

// State Management
const appState = {
    horizon: 1,
    weather: 'Clear',
    festival: false,
    isPlaying: false,
    playInterval: null,
    networkData: null,
    currentPredictions: null,
    activeRoutePolyline: null,
    activeRouteCasing: null,
    trendChart: null,
    currentTileStyle: 'vector', // Defaults to Instant Vector for 0ms lag
    showLandmarks: true,
    showSpeedBadges: true
};

// Map & Layer References
let map = null;
let currentTileLayer = null;
let segmentLayers = {};
let junctionMarkers = {};
let geographyGroup = null;
let casingGroup = null;
let trafficGroup = null;
let landmarkBadgeGroup = null;
let speedBadgeGroup = null;
let pulseGroup = null;

// Available Basemap Tile Providers (Ultra-Clear High-DPI Cartography)
const TILE_PROVIDERS = {
    vector: null, // Self-contained vector canvas
    voyager: {
        url: 'https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png',
        options: {
            attribution: '&copy; OpenStreetMap contributors &copy; CARTO',
            subdomains: 'abcd',
            maxZoom: 19
        }
    },
    osm: {
        url: 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
        options: {
            attribution: '&copy; OpenStreetMap contributors',
            maxZoom: 19
        }
    },
    dark: {
        url: 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
        options: {
            attribution: '&copy; OpenStreetMap contributors &copy; CARTO',
            subdomains: 'abcd',
            maxZoom: 19
        }
    },
    satellite: {
        url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        options: {
            attribution: '&copy; Esri, Maxar, Earthstar Geographics',
            maxZoom: 18
        }
    }
};

// Distinct Icons & Pill Colors for Amritsar Landmarks
const LANDMARK_ICONS = {
    golden_temple: { icon: '🛕', shortName: 'Golden Temple', style: 'gold' },
    bhandari_bridge: { icon: '🌉', shortName: 'Bhandari Bridge', style: 'danger' },
    railway_station: { icon: '🚂', shortName: 'Amritsar Station', style: 'transit' },
    bus_stand: { icon: '🚌', shortName: 'ISBT Bus Stand', style: 'transit' },
    airport_road_chowk: { icon: '✈️', shortName: 'Airport Chowk', style: 'express' },
    crystal_chowk: { icon: '🛍️', shortName: 'Crystal Chowk', style: 'default' },
    mall_road: { icon: '🌳', shortName: 'Mall Road', style: 'default' },
    novelty_chowk: { icon: '🍽️', shortName: 'Novelty Chowk', style: 'default' },
    hall_gate: { icon: '🏛️', shortName: 'Hall Gate', style: 'default' },
    ranjit_avenue: { icon: '🏢', shortName: 'Ranjit Avenue', style: 'default' },
    durgiana_mandir: { icon: '🕉️', shortName: 'Durgiana Mandir', style: 'gold' },
    putligarh_chowk: { icon: '🏭', shortName: 'Putligarh', style: 'default' },
    majitha_road: { icon: '🏥', shortName: 'Majitha Rd', style: 'default' },
    batala_road: { icon: '🏬', shortName: 'Batala Rd', style: 'default' },
    sultanwind_gate: { icon: '🚪', shortName: 'Sultanwind', style: 'default' },
    tara_wala_pul: { icon: '🌉', shortName: 'Tara Wala Pul', style: 'default' }
};

document.addEventListener('DOMContentLoaded', () => {
    initLucide();
    initClock();
    initMap();
    initControls();
    loadNetworkAndForecast();

    // Ensure Leaflet recalculates viewport
    setTimeout(() => {
        if (map) map.invalidateSize();
    }, 200);

    window.addEventListener('resize', () => {
        if (map) map.invalidateSize();
    });
});

function initLucide() {
    if (window.lucide) {
        window.lucide.createIcons();
    }
}

function initClock() {
    const updateTime = () => {
        const now = new Date();
        const timeStr = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        document.getElementById('currentTimeDisplay').textContent = timeStr;
        
        // Target forecast time
        const target = new Date(now.getTime() + appState.horizon * 3600 * 1000);
        const targetStr = target.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) + 
                          ' (' + target.toLocaleDateString([], { weekday: 'short' }) + ')';
        document.getElementById('forecastTimeDisplay').textContent = targetStr;
    };
    updateTime();
    setInterval(updateTime, 30000);
}

function initMap() {
    map = L.map('amritsarMap', {
        zoomControl: false,
        attributionControl: false
    }).setView(AMRITSAR_CENTER, DEFAULT_ZOOM);

    // Create Dedicated Feature Layers for Crisp Visual Separation
    geographyGroup = L.layerGroup().addTo(map);
    casingGroup = L.layerGroup().addTo(map);
    trafficGroup = L.layerGroup().addTo(map);
    speedBadgeGroup = L.layerGroup().addTo(map);
    landmarkBadgeGroup = L.layerGroup().addTo(map);
    pulseGroup = L.layerGroup().addTo(map);

    // Zoom control in top-right
    L.control.zoom({ position: 'topright' }).addTo(map);

    // Initialize Default View Mode (Instant Vector)
    switchTileLayer('vector');
}

function switchTileLayer(styleKey) {
    if (currentTileLayer) {
        map.removeLayer(currentTileLayer);
        currentTileLayer = null;
    }

    appState.currentTileStyle = styleKey;

    if (styleKey !== 'vector' && TILE_PROVIDERS[styleKey]) {
        const provider = TILE_PROVIDERS[styleKey];
        currentTileLayer = L.tileLayer(provider.url, provider.options).addTo(map);
        currentTileLayer.bringToBack();
    }

    // Update active pill button
    document.querySelectorAll('.map-style-pill').forEach(pill => {
        pill.classList.toggle('active', pill.getAttribute('data-style') === styleKey);
    });

    // Adjust casing color based on basemap style
    const isDark = (styleKey === 'dark' || styleKey === 'satellite' || styleKey === 'vector');
    const casingColor = isDark ? '#000000' : '#0f172a';
    Object.values(segmentLayers).forEach(item => {
        if (item.casing) {
            item.casing.setStyle({ color: casingColor });
        }
    });
}

function initControls() {
    const slider = document.getElementById('horizonSlider');
    const playBtn = document.getElementById('btnPlayPause');

    // Horizon Slider input
    slider.addEventListener('input', (e) => {
        const val = parseInt(e.target.value);
        setHorizon(val);
    });

    // Preset pills (+1h, +3h, etc.)
    document.querySelectorAll('.preset-pill').forEach(pill => {
        pill.addEventListener('click', () => {
            const h = parseInt(pill.getAttribute('data-hour'));
            setHorizon(h);
        });
    });

    // Map Basemap Style Switcher Pills
    document.querySelectorAll('.map-style-pill').forEach(pill => {
        pill.addEventListener('click', () => {
            const style = pill.getAttribute('data-style');
            switchTileLayer(style);
        });
    });

    // Landmark Name Badges Toggle
    const landmarkToggleBtn = document.getElementById('toggleLandmarks');
    landmarkToggleBtn.addEventListener('click', () => {
        appState.showLandmarks = !appState.showLandmarks;
        landmarkToggleBtn.classList.toggle('active', appState.showLandmarks);
        if (appState.showLandmarks) {
            map.addLayer(landmarkBadgeGroup);
        } else {
            map.removeLayer(landmarkBadgeGroup);
        }
    });

    // Speed Badges on Roads Toggle
    const speedToggleBtn = document.getElementById('toggleSpeedBadges');
    speedToggleBtn.addEventListener('click', () => {
        appState.showSpeedBadges = !appState.showSpeedBadges;
        speedToggleBtn.classList.toggle('active', appState.showSpeedBadges);
        if (appState.showSpeedBadges) {
            map.addLayer(speedBadgeGroup);
        } else {
            map.removeLayer(speedBadgeGroup);
        }
    });

    // Play/Pause Auto Simulation
    playBtn.addEventListener('click', () => {
        if (appState.isPlaying) {
            stopSimulation();
        } else {
            startSimulation();
        }
    });

    // Weather Scenarios
    document.querySelectorAll('.scenario-btn[data-weather]').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.scenario-btn[data-weather]').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            appState.weather = btn.getAttribute('data-weather');
            fetchPredictions();
        });
    });

    // Festival Rush Toggle
    const festivalBtn = document.getElementById('btnFestivalToggle');
    festivalBtn.addEventListener('click', () => {
        appState.festival = !appState.festival;
        festivalBtn.classList.toggle('rush-active', appState.festival);
        fetchPredictions();
    });

    // Reset View Button
    document.getElementById('btnResetView').addEventListener('click', () => {
        fitNetworkBounds();
    });

    // Tab switching
    document.querySelectorAll('.tab-btn').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.tab-btn').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            tab.classList.add('active');
            const targetId = tab.getAttribute('data-tab');
            document.getElementById(targetId).classList.add('active');
        });
    });

    // Route calculation
    document.getElementById('btnCalculateRoute').addEventListener('click', calculateRoute);

    // Inspector Close
    document.getElementById('btnCloseInspector').addEventListener('click', () => {
        document.getElementById('segmentInspector').style.display = 'none';
    });

    // Analytics Modal
    const modal = document.getElementById('analyticsModal');
    document.getElementById('btnOpenAnalytics').addEventListener('click', openAnalyticsModal);
    document.getElementById('btnCloseModal').addEventListener('click', () => {
        modal.style.display = 'none';
    });
    modal.addEventListener('click', (e) => {
        if (e.target === modal) modal.style.display = 'none';
    });
}

function setHorizon(val) {
    appState.horizon = val;
    document.getElementById('horizonSlider').value = val;
    document.getElementById('sliderValueText').textContent = `+${val} Hour${val > 1 ? 's' : ''} Ahead`;
    
    // Update preset pills
    document.querySelectorAll('.preset-pill').forEach(pill => {
        const h = parseInt(pill.getAttribute('data-hour'));
        pill.classList.toggle('active', h === val);
    });

    initClock();
    fetchPredictions();
}

function startSimulation() {
    appState.isPlaying = true;
    const playBtn = document.getElementById('btnPlayPause');
    playBtn.innerHTML = '<i data-lucide="pause"></i>';
    initLucide();

    appState.playInterval = setInterval(() => {
        let nextH = appState.horizon + 1;
        if (nextH > 24) nextH = 1;
        setHorizon(nextH);
    }, 2800);
}

function stopSimulation() {
    appState.isPlaying = false;
    clearInterval(appState.playInterval);
    const playBtn = document.getElementById('btnPlayPause');
    playBtn.innerHTML = '<i data-lucide="play"></i>';
    initLucide();
}

async function loadNetworkAndForecast() {
    try {
        const res = await fetch('/api/network');
        const json = await res.json();
        if (json.status === 'success') {
            appState.networkData = json;
            renderNetworkBase(json);
            fetchPredictions();
        }
    } catch (err) {
        console.error('Failed to load network geometry:', err);
    }
}

function fitNetworkBounds() {
    if (!appState.networkData || !appState.networkData.segments) {
        map.flyTo(AMRITSAR_CENTER, DEFAULT_ZOOM);
        return;
    }
    const coords = [];
    appState.networkData.segments.forEach(s => s.coordinates.forEach(c => coords.push(c)));
    if (coords.length > 0) {
        const bounds = L.latLngBounds(coords);
        map.fitBounds(bounds, { padding: [45, 45] });
    }
}

function renderNetworkBase(networkData) {
    geographyGroup.clearLayers();
    landmarkBadgeGroup.clearLayers();
    casingGroup.clearLayers();
    trafficGroup.clearLayers();

    // 1. Render Amritsar Geographic Background (Districts, Parks, Canal, Railway)
    if (networkData.data && networkData.data.features) {
        networkData.data.features.forEach(f => {
            if (f.properties && f.properties.is_geography) {
                const geom = f.geometry;
                const p = f.properties;

                if (geom.type === 'Polygon') {
                    // GeoJSON coordinates are [lon, lat]
                    const latLngs = geom.coordinates[0].map(pt => [pt[1], pt[0]]);
                    const poly = L.polygon(latLngs, {
                        color: p.color,
                        weight: p.weight || 1.5,
                        fillColor: p.fill_color,
                        fillOpacity: p.fill_opacity,
                        interactive: true
                    }).addTo(geographyGroup);

                    poly.bindTooltip(`<strong>${p.name}</strong><br><small style="color:#94a3b8;">${p.geo_type.toUpperCase()}</small>`, {
                        sticky: true,
                        className: 'custom-tooltip'
                    });
                } else if (geom.type === 'LineString') {
                    const latLngs = geom.coordinates.map(pt => [pt[1], pt[0]]);
                    const line = L.polyline(latLngs, {
                        color: p.color,
                        weight: p.weight || 3,
                        dashArray: p.dash_array || null,
                        opacity: 0.8,
                        interactive: true
                    }).addTo(geographyGroup);

                    line.bindTooltip(`<strong>${p.name}</strong>`, {
                        sticky: true,
                        className: 'custom-tooltip'
                    });
                }
            }
        });
    }

    // 2. Render Prominent Landmark Badges for Junctions
    Object.values(networkData.junctions).forEach(j => {
        const info = LANDMARK_ICONS[j.id] || { icon: '📍', shortName: j.name, style: 'default' };
        
        const pillHtml = `
            <div class="landmark-pill ${info.style}">
                <span>${info.icon}</span>
                <span>${info.shortName}</span>
            </div>
        `;

        const markerIcon = L.divIcon({
            className: 'landmark-badge-marker',
            html: pillHtml,
            iconSize: [120, 26],
            iconAnchor: [60, 13]
        });

        const marker = L.marker([j.lat, j.lon], { icon: markerIcon }).addTo(landmarkBadgeGroup);
        
        marker.bindPopup(`
            <div style="font-size: 0.82rem; line-height: 1.45; min-width: 200px;">
                <div style="display: flex; align-items: center; gap: 6px; margin-bottom: 4px;">
                    <span style="font-size: 1.1rem;">${info.icon}</span>
                    <strong style="color: #60a5fa; font-size: 0.92rem;">${j.name}</strong>
                </div>
                <div style="color: #94a3b8; font-size: 0.72rem; margin-bottom: 6px;">
                    📍 ${j.zone} &bull; <span style="text-transform: capitalize;">${j.type.replace(/_/g, ' ')}</span>
                </div>
                <p style="color: #e2e8f0; font-size: 0.76rem; border-top: 1px solid rgba(255,255,255,0.1); padding-top: 6px;">
                    ${j.description}
                </p>
            </div>
        `);

        junctionMarkers[j.id] = marker;
    });

    // 3. Render Double-Stroke Road Segments (Underlay Casing + Vibrant Traffic Line)
    const isDark = (appState.currentTileStyle === 'dark' || appState.currentTileStyle === 'satellite' || appState.currentTileStyle === 'vector');
    const casingColor = isDark ? '#000000' : '#0f172a';

    networkData.segments.forEach(seg => {
        // Underlay Casing (provides high-contrast border against any map background)
        const casing = L.polyline(seg.coordinates, {
            color: casingColor,
            weight: 9.5,
            opacity: 0.9,
            lineCap: 'round',
            lineJoin: 'round',
            interactive: false
        }).addTo(casingGroup);

        // Foreground Traffic Line
        const polyline = L.polyline(seg.coordinates, {
            color: '#10b981',
            weight: 6,
            opacity: 0.95,
            lineCap: 'round',
            lineJoin: 'round'
        }).addTo(trafficGroup);

        polyline.on('click', () => {
            openSegmentInspector(seg.id);
        });

        polyline.on('mouseover', () => {
            polyline.setStyle({ weight: 9, opacity: 1.0 });
            casing.setStyle({ weight: 13 });
        });

        polyline.on('mouseout', () => {
            polyline.setStyle({ weight: 6, opacity: 0.95 });
            casing.setStyle({ weight: 9.5 });
        });

        segmentLayers[seg.id] = { casing, polyline, seg };
    });

    // Auto-fit bounds
    fitNetworkBounds();
}

async function fetchPredictions() {
    try {
        const url = `/api/predict?horizon=${appState.horizon}&weather=${encodeURIComponent(appState.weather)}&festival=${appState.festival}`;
        const res = await fetch(url);
        const data = await res.json();

        if (data.status === 'success') {
            appState.currentPredictions = data.predictions;
            updateMapVisuals(data.predictions);
            updateKPIs(data.network_kpi);
            updateHotspots(data.hotspots);
        }
    } catch (err) {
        console.error('Prediction API Error:', err);
    }
}

function updateMapVisuals(predictions) {
    // Clear dynamic overlays
    pulseGroup.clearLayers();
    speedBadgeGroup.clearLayers();

    Object.values(predictions).forEach(pred => {
        const item = segmentLayers[pred.id];
        if (item) {
            const { casing, polyline, seg } = item;
            let strokeColor = pred.color;
            let weight = 6;
            let casingWeight = 9.5;

            // Highlight Severe and Heavy Corridors
            if (pred.congestion_level === 'Severe') {
                weight = 8;
                casingWeight = 13;
                
                // Add pulsing warning halo at segment midpoint
                const midCoords = pred.coordinates[Math.floor(pred.coordinates.length / 2)];
                const pulseCircle = L.circleMarker(midCoords, {
                    radius: 14,
                    color: '#ef4444',
                    fillColor: '#ef4444',
                    fillOpacity: 0.5,
                    weight: 2
                }).addTo(pulseGroup);
            } else if (pred.congestion_level === 'Heavy') {
                weight = 7;
                casingWeight = 11;
            }

            polyline.setStyle({
                color: strokeColor,
                weight: weight
            });
            casing.setStyle({
                weight: casingWeight
            });

            // High-Contrast Tooltip
            polyline.bindTooltip(`
                <div style="font-size: 0.8rem; line-height: 1.4;">
                    <div style="font-weight: 700; color: #fff; font-size: 0.84rem; margin-bottom: 2px;">${pred.name}</div>
                    <div style="display: flex; gap: 8px; margin-top: 4px;">
                        <span>Speed: <strong style="color: ${pred.color};">${pred.predicted_speed_kmh} km/h</strong></span>
                        <span>Delay: <strong style="color: #f87171;">+${pred.delay_minutes}m</strong></span>
                    </div>
                    <div style="color: #94a3b8; font-size: 0.7rem; margin-top: 2px;">
                        Congestion: ${(pred.congestion_index * 100).toFixed(0)}% &bull; Limit: ${pred.free_flow_speed} km/h
                    </div>
                </div>
            `, { sticky: true, className: 'custom-tooltip' });

            // Create Floating Speed Badge on the corridor
            const midIndex = Math.floor(seg.coordinates.length / 2);
            const midCoord = seg.coordinates[midIndex];
            const badgeClass = pred.congestion_level.toLowerCase();

            const speedBadgeIcon = L.divIcon({
                className: 'speed-badge-marker',
                html: `<div class="road-speed-badge ${badgeClass}">${pred.predicted_speed_kmh} <span style="font-size:0.58rem; opacity:0.8;">km/h</span></div>`,
                iconSize: [60, 20],
                iconAnchor: [30, 10]
            });

            L.marker(midCoord, { icon: speedBadgeIcon, interactive: false }).addTo(speedBadgeGroup);
        }
    });

    // Ensure landmark badges stay prominently on top
    if (appState.showLandmarks) {
        landmarkBadgeGroup.bringToFront();
    }
}

function updateKPIs(kpi) {
    document.getElementById('kpiAvgSpeed').textContent = kpi.avg_speed_kmh;
    document.getElementById('kpiAvgCongestion').textContent = (kpi.avg_congestion_index * 100).toFixed(0) + '%';
    document.getElementById('kpiBottlenecks').textContent = kpi.bottlenecks_count;
    document.getElementById('kpiTotalDelay').textContent = kpi.total_delay_minutes;
}

function updateHotspots(hotspots) {
    const container = document.getElementById('hotspotsListContainer');
    container.innerHTML = '';

    hotspots.forEach(h => {
        const card = document.createElement('div');
        card.className = 'hotspot-card';
        card.innerHTML = `
            <div class="hotspot-top">
                <div>
                    <div class="hotspot-name">${h.name}</div>
                    <div class="hotspot-zone">${h.zone}</div>
                </div>
                <span class="hotspot-badge ${h.badge_class}">${h.status_level}</span>
            </div>
            <div class="stress-meter-wrap">
                <span>Stress Index:</span>
                <div class="stress-progress-bar">
                    <div class="stress-progress-fill" style="
                        width: ${(h.stress_score * 100).toFixed(0)}%;
                        background: ${h.stress_score > 0.7 ? '#ef4444' : h.stress_score > 0.45 ? '#f59e0b' : '#10b981'};
                    "></div>
                </div>
                <strong>${(h.stress_score * 100).toFixed(0)}%</strong>
            </div>
            <div style="font-size: 0.7rem; color: #94a3b8; display: flex; justify-content: space-between;">
                <span>Total Delay: <strong>+${h.total_delay_mins}m</strong></span>
                <span>Corridors: <strong>${h.connected_segments.length}</strong></span>
            </div>
        `;

        card.addEventListener('click', () => {
            map.flyTo([h.lat, h.lon], 15.2, { duration: 1.0 });
            if (junctionMarkers[h.id]) {
                junctionMarkers[h.id].openPopup();
            }
        });

        container.appendChild(card);
    });
}

function openSegmentInspector(segId) {
    if (!appState.currentPredictions || !appState.currentPredictions[segId]) return;
    const p = appState.currentPredictions[segId];

    document.getElementById('inspCategory').textContent = p.name.includes('Heritage') ? 'Historic Pedestrian Street' : 'Arterial Corridor';
    document.getElementById('inspName').textContent = p.name;
    document.getElementById('inspSpeed').textContent = `${p.predicted_speed_kmh} km/h`;
    document.getElementById('inspFreeFlow').textContent = `${p.free_flow_speed} km/h`;
    document.getElementById('inspLevel').textContent = `${p.congestion_level} (${(p.congestion_index * 100).toFixed(0)}%)`;
    document.getElementById('inspDelay').textContent = `+${p.delay_minutes} mins`;

    document.getElementById('segmentInspector').style.display = 'flex';
}

async function calculateRoute() {
    const origin = document.getElementById('routeOriginSelect').value;
    const dest = document.getElementById('routeDestSelect').value;
    const container = document.getElementById('routeResultsContainer');

    if (origin === dest) {
        alert('Please choose distinct origin and destination junctions.');
        return;
    }

    container.innerHTML = `
        <div class="loading-state" style="padding: 20px; text-align: center;">
            <div class="spinner"></div>
            <span>Evaluating dynamic route paths & ML delay penalties...</span>
        </div>
    `;

    try {
        const res = await fetch('/api/route', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                origin: origin,
                destination: dest,
                horizon: appState.horizon,
                weather: appState.weather,
                festival: appState.festival
            })
        });

        const data = await res.json();
        if (data.status === 'success') {
            renderRouteResult(data.route);
        } else {
            container.innerHTML = `<div class="route-placeholder" style="color: #ef4444;">${data.message || 'No route found.'}</div>`;
        }
    } catch (err) {
        console.error('Route calculation error:', err);
    }
}

function renderRouteResult(routeData) {
    const rec = routeData.recommended_route;
    const container = document.getElementById('routeResultsContainer');

    // Remove old active route layers
    if (appState.activeRouteCasing) map.removeLayer(appState.activeRouteCasing);
    if (appState.activeRoutePolyline) map.removeLayer(appState.activeRoutePolyline);

    // Double-Stroke High-Visibility Route Line
    appState.activeRouteCasing = L.polyline(rec.coordinates, {
        color: '#000000',
        weight: 12,
        opacity: 0.9,
        lineCap: 'round',
        lineJoin: 'round'
    }).addTo(map);

    appState.activeRoutePolyline = L.polyline(rec.coordinates, {
        color: '#38bdf8',
        weight: 7,
        opacity: 1.0,
        dashArray: '10, 10',
        lineCap: 'round',
        lineJoin: 'round'
    }).addTo(map);

    map.fitBounds(appState.activeRoutePolyline.getBounds(), { padding: [60, 60] });

    let detourHtml = '';
    if (routeData.has_traffic_detour) {
        detourHtml = `
            <div class="route-detour-alert">
                <i data-lucide="shield-alert" class="w-4 h-4"></i>
                <span>Smart Detour: ML Model diverted route to bypass severe choke points!</span>
            </div>
        `;
    }

    let stepsHtml = '';
    rec.node_names.forEach((name, i) => {
        stepsHtml += `
            <div class="route-step-item">
                <strong style="color: #38bdf8;">${i + 1}.</strong> ${name}
            </div>
        `;
    });

    container.innerHTML = `
        <div class="route-summary-card">
            ${detourHtml}
            <div class="route-stats-row">
                <div class="route-stat-box">
                    <span class="title">PREDICTED TRAVEL TIME</span>
                    <span class="val">${rec.predicted_time_mins} min</span>
                </div>
                <div class="route-stat-box">
                    <span class="title">TRAFFIC DELAY</span>
                    <span class="val" style="color: ${rec.delay_mins > 5 ? '#ef4444' : '#10b981'};">+${rec.delay_mins} min</span>
                </div>
                <div class="route-stat-box">
                    <span class="title">DISTANCE</span>
                    <span class="val">${rec.distance_km} km</span>
                </div>
                <div class="route-stat-box">
                    <span class="title">FREE-FLOW BASELINE</span>
                    <span class="val" style="color: #94a3b8;">${rec.free_flow_time_mins} min</span>
                </div>
            </div>

            <div style="font-size: 0.72rem; font-weight: 700; color: #94a3b8; text-transform: uppercase; margin-top: 4px;">
                Route Waypoints (${rec.node_names.length}):
            </div>
            <div class="route-steps-list">
                ${stepsHtml}
            </div>
        </div>
    `;

    initLucide();
}

async function openAnalyticsModal() {
    const modal = document.getElementById('analyticsModal');
    modal.style.display = 'flex';

    try {
        const url = `/api/analytics/24h?weather=${encodeURIComponent(appState.weather)}&festival=${appState.festival}`;
        const res = await fetch(url);
        const data = await res.json();

        if (data.status === 'success') {
            if (data.model_metrics && data.model_metrics.speed_mae_kmh) {
                document.getElementById('metricSpeedMAE').textContent = `${data.model_metrics.speed_mae_kmh} km/h`;
                document.getElementById('metricR2').textContent = `${data.model_metrics.speed_r2}`;
                document.getElementById('metricAccuracy').textContent = `${data.model_metrics.congestion_level_accuracy_pct}%`;
            }

            renderAnalyticsChart(data.timeline);
        }
    } catch (err) {
        console.error('Analytics load error:', err);
    }
}

function renderAnalyticsChart(timeline) {
    const ctx = document.getElementById('trendChartCanvas').getContext('2d');
    
    const labels = timeline.map(t => t.time_label);
    const speeds = timeline.map(t => t.avg_speed);
    const congs = timeline.map(t => (t.avg_congestion * 100).toFixed(1));

    if (appState.trendChart) {
        appState.trendChart.destroy();
    }

    appState.trendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Avg Speed (km/h)',
                    data: speeds,
                    borderColor: '#38bdf8',
                    backgroundColor: 'rgba(56, 189, 248, 0.12)',
                    yAxisID: 'ySpeed',
                    tension: 0.35,
                    fill: true
                },
                {
                    label: 'Congestion Index (%)',
                    data: congs,
                    borderColor: '#f97316',
                    backgroundColor: 'rgba(249, 115, 22, 0.12)',
                    yAxisID: 'yCong',
                    tension: 0.35,
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            plugins: {
                legend: {
                    labels: { color: '#94a3b8', font: { family: 'Plus Jakarta Sans' } }
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(255, 255, 255, 0.06)' },
                    ticks: { color: '#64748b' }
                },
                ySpeed: {
                    type: 'linear',
                    position: 'left',
                    title: { display: true, text: 'Speed (km/h)', color: '#38bdf8' },
                    grid: { color: 'rgba(255, 255, 255, 0.06)' },
                    ticks: { color: '#38bdf8' }
                },
                yCong: {
                    type: 'linear',
                    position: 'right',
                    title: { display: true, text: 'Congestion (%)', color: '#f97316' },
                    grid: { drawOnChartArea: false },
                    ticks: { color: '#f97316' }
                }
            }
        }
    });
}
