from flask import Flask, jsonify, request
import requests, math, os

app = Flask(__name__)

MEDICINES = [
    {"name": "Panadol", "category": "Pain Relief", "search_terms": ["paracetamol", "fever", "headache", "dard", "bukhar"]},
    {"name": "Risek", "category": "Stomach", "search_terms": ["omeprazole", "acidity", "gas", "meeda", "pait"]},
    {"name": "Gaviscon", "category": "Stomach", "search_terms": ["acidity", "meeda", "gas", "heartburn"]},
    {"name": "Eno", "category": "Stomach", "search_terms": ["acidity", "gas", "meeda"]},
    {"name": "Glucophage", "category": "Diabetes", "search_terms": ["metformin", "sugar", "shugar"]},
    {"name": "Brufen", "category": "Pain Relief", "search_terms": ["ibuprofen", "dard", "pain", "fever"]},
    {"name": "Cetrizine", "category": "Allergy", "search_terms": ["allergy", "khansi", "kharish", "sneezing"]},
    {"name": "Augmentin", "category": "Antibiotic", "search_terms": ["amoxicillin", "infection", "bukhar"]},
    {"name": "Ventolin Inhaler", "category": "Asthma", "search_terms": ["asthma", "dama", "saans"]},
    {"name": "ORS", "category": "Stomach", "search_terms": ["dast", "dehydration", "pani"]},
    {"name": "Disprin", "category": "Pain Relief", "search_terms": ["aspirin", "dard", "fever", "headache"]},
    {"name": "Flagyl", "category": "Stomach", "search_terms": ["metronidazole", "dast", "pait", "infection"]},
    {"name": "Arinac", "category": "Allergy", "search_terms": ["cold", "zukam", "flu", "khansi"]},
    {"name": "Calpol", "category": "Pain Relief", "search_terms": ["paracetamol", "fever", "bukhar", "bacha"]},
    {"name": "Surbex Z", "category": "Vitamins", "search_terms": ["vitamin", "kamzori", "multivitamin"]},
]

# ===== TUMHARA HTML YAHAN SE SHURU =====
HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Pakistan Medicine Finder</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Arial, sans-serif; }
  body { background: #f0f4f8; }
  header { background: #0d7a5f; color: white; padding: 16px 20px; text-align: center; position: sticky; top: 0; z-index: 1000; }
  header h1 { font-size: 22px; }
  header p { font-size: 13px; opacity: .9; margin-top: 4px; }
  .container { max-width: 1100px; margin: 0 auto; padding: 16px; }
  .card { background: white; border-radius: 12px; padding: 16px; box-shadow: 0 2px 10px rgba(0,0,0,.08); margin-bottom: 16px; }
  .card h2 { font-size: 17px; margin-bottom: 12px; color: #0d7a5f; }
  .row { display: flex; gap: 10px; flex-wrap: wrap; }
  .row input, .row select { flex: 1; min-width: 160px; padding: 12px; border: 1px solid #ddd; border-radius: 8px; font-size: 15px; outline: none; }
  .row input:focus { border-color: #0d7a5f; }
  button { background: #0d7a5f; color: white; border: none; padding: 12px 18px; border-radius: 8px; font-size: 15px; cursor: pointer; }
  button:hover { background: #0a624c; }
  button.secondary { background: #eef2f5; color: #333; }
  #map { height: 380px; border-radius: 12px; width: 100%; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; margin-top: 12px; }
  .item { border: 1px solid #eee; border-radius: 10px; padding: 12px; background: #fbfdfc; }
  .item h3 { font-size: 16px; margin-bottom: 4px; }
  .badge { display: inline-block; background: #e6f4ef; color: #0d7a5f; padding: 3px 8px; border-radius: 20px; font-size: 12px; font-weight: 600; margin-bottom: 6px; }
  .item p { font-size: 13px; color: #555; line-height: 1.5; }
  .item b { color: #111; }
  .empty { text-align: center; color: #888; padding: 18px; font-size: 14px; }
  .error { background: #ffecec; color: #b42318; padding: 10px; border-radius: 8px; font-size: 14px; margin-top: 10px; display: none; }
  .loading { font-size: 13px; color: #666; margin-top: 8px; }
  footer { text-align: center; color: #888; font-size: 12px; padding: 16px; }
  @media (max-width: 600px) { header h1 { font-size: 19px; } #map { height: 300px; } }
</style>
</head>
<body>
<header>
  <h1>💊 Pakistan Medicine Finder</h1>
  <p>Find medicines & nearest pharmacies in Peshawar, Lahore, Karachi & all Pakistan</p>
</header>
<div class="container">
  <div class="card">
    <h2>1. Search Medicine</h2>
    <div class="row">
      <input id="medicineInput" placeholder="e.g. Panadol, meeda, shugar, bukhar, khansi..." />
      <button onclick="searchMedicine()">Search Medicine</button>
      <button class="secondary" onclick="loadAllMedicines()">Show All</button>
    </div>
    <div id="medicineError" class="error"></div>
    <div id="medicineLoading" class="loading" style="display:none">Searching...</div>
    <div id="medicineResults" class="grid"></div>
    <div id="medicineEmpty" class="empty">Type a medicine name to search. Try: <b>panadol</b> , <b>meeda</b> , <b>shugar</b></div>
  </div>
  <div class="card">
    <h2>2. Find Nearest Pharmacy</h2>
    <div class="row" style="margin-bottom:10px">
      <input id="locationInput" placeholder="Enter city / area e.g. Peshawar, Saddar, University Road" value="Peshawar" />
      <select id="radiusSelect">
        <option value="2000">Within 2 km</option>
        <option value="5000" selected>Within 5 km</option>
        <option value="10000">Within 10 km</option>
        <option value="20000">Within 20 km</option>
      </select>
      <button onclick="searchLocation()">Find Pharmacies</button>
    </div>
    <div class="row" style="margin-bottom:10px">
      <button class="secondary" onclick="useMyLocation()">📍 Use My Current Location</button>
      <span id="locationLabel" style="font-size:13px; color:#555; align-self:center"></span>
    </div>
    <div id="pharmacyError" class="error"></div>
    <div id="pharmacyLoading" class="loading" style="display:none">Finding pharmacies...</div>
    <div id="map"></div>
    <div id="pharmacyResults" class="grid"></div>
    <div id="pharmacyEmpty" class="empty">Search a location to see pharmacies on map.</div>
  </div>
</div>
<footer>Data: OpenStreetMap © Contributors | For demo / educational use only. Please consult a pharmacist.</footer>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
let map = L.map('map').setView([34.0151, 71.5249], 13);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© OpenStreetMap contributors' }).addTo(map);
let markers = L.layerGroup().addTo(map);
let userMarker = null;
async function searchMedicine() {
  const q = document.getElementById('medicineInput').value.trim();
  const box = document.getElementById('medicineResults');
  const empty = document.getElementById('medicineEmpty');
  const loading = document.getElementById('medicineLoading');
  const err = document.getElementById('medicineError');
  err.style.display = 'none'; box.innerHTML = ''; empty.style.display = 'none'; loading.style.display = 'block';
  try {
    const res = await fetch(`/api/medicines?q=${encodeURIComponent(q)}`);
    const data = await res.json(); loading.style.display = 'none';
    if (!data.medicines || data.medicines.length === 0) { empty.style.display = 'block'; empty.innerText = 'No medicine found for "' + q + '". Try another name like Panadol, Risek, etc.'; return; }
    data.medicines.forEach(m => {
      const div = document.createElement('div'); div.className = 'item';
      div.innerHTML = `<span class="badge">${m.category || 'Medicine'}</span><h3>${m.name}</h3><p><b>Also search:</b> ${(m.search_terms || []).join(', ')}</p><p style="margin-top:6px">✅ Available - Check nearest pharmacy below</p>`;
      box.appendChild(div);
    });
  } catch(e) { loading.style.display = 'none'; err.innerText = 'Medicine search failed. Please refresh.'; err.style.display = 'block'; }
}
async function loadAllMedicines() { document.getElementById('medicineInput').value = ''; await searchMedicine(); }
document.getElementById('medicineInput').addEventListener('keydown', e => { if(e.key === 'Enter') searchMedicine(); });
document.getElementById('locationInput').addEventListener('keydown', e => { if(e.key === 'Enter') searchLocation(); });
async function searchLocation() {
  const q = document.getElementById('locationInput').value.trim();
  const err = document.getElementById('pharmacyError'); err.style.display = 'none';
  if (!q) { err.innerText = 'Enter a city or area in Pakistan.'; err.style.display = 'block'; return; }
  document.getElementById('pharmacyLoading').style.display = 'block';
  try {
    const res = await fetch(`/api/geocode?q=${encodeURIComponent(q)}`);
    const data = await res.json(); if (!res.ok) throw new Error(data.error || 'Location not found');
    document.getElementById('locationLabel').innerText = '📍 ' + data.name;
    await loadPharmacies(data.lat, data.lon);
  } catch(e) { document.getElementById('pharmacyLoading').style.display = 'none'; err.innerText = e.message; err.style.display = 'block'; }
}
async function loadPharmacies(lat, lon) {
  const radius = document.getElementById('radiusSelect').value;
  const box = document.getElementById('pharmacyResults');
  const empty = document.getElementById('pharmacyEmpty');
  const loading = document.getElementById('pharmacyLoading');
  const err = document.getElementById('pharmacyError');
  box.innerHTML = ''; empty.style.display = 'none'; markers.clearLayers();
  if (userMarker) map.removeLayer(userMarker);
  userMarker = L.marker([lat, lon]).addTo(map).bindPopup('You are here').openPopup();
  map.setView([lat, lon], 14);
  try {
    const res = await fetch(`/api/pharmacies?lat=${lat}&lon=${lon}&radius=${radius}`);
    const data = await res.json(); loading.style.display = 'none';
    if (!res.ok) throw new Error(data.error || 'Failed to load pharmacies');
    if (!data.pharmacies || data.pharmacies.length === 0) { empty.style.display = 'block'; empty.innerText = 'No pharmacy found in OpenStreetMap within ' + (radius/1000) + ' km. Try bigger radius or another area.'; return; }
    data.pharmacies.forEach(p => {
      L.marker([p.lat, p.lon]).addTo(markers).bindPopup(`<b>${p.name}</b><br>${p.address || ''}<br>${p.phone || ''}<br>${p.distance_km} km away`);
      const div = document.createElement('div'); div.className = 'item';
      div.innerHTML = `<span class="badge">📍 ${p.distance_km} km away</span><h3>${p.name}</h3><p><b>Address:</b> ${p.address || 'Not available'}<br><b>Phone:</b> ${p.phone || 'Not available'}<br><b>Hours:</b> ${p.opening_hours || 'Not available'}</p><a href="https://www.google.com/maps/dir/?api=1&destination=${p.lat},${p.lon}" target="_blank" style="display:inline-block;margin-top:8px;color:#0d7a5f;font-weight:600;font-size:13px">Get Directions →</a>`;
      box.appendChild(div);
    });
  } catch(e) { loading.style.display = 'none'; err.innerText = e.message; err.style.display = 'block'; }
}
function useMyLocation() {
  if (!navigator.geolocation) { alert('Geolocation not supported'); return; }
  document.getElementById('pharmacyLoading').style.display = 'block';
  navigator.geolocation.getCurrentPosition(async pos => {
    document.getElementById('locationLabel').innerText = '📍 Your current location';
    await loadPharmacies(pos.coords.latitude, pos.coords.longitude);
  }, () => { document.getElementById('pharmacyLoading').style.display = 'none'; alert('Please allow location permission or search by city name.'); });
}
loadAllMedicines();
searchLocation();
</script>
</body>
</html>
"""
# ===== HTML KHATAM =====

@app.route("/")
def home():
    return HTML_PAGE

@app.route("/api/medicines")
def api_medicines():
    q = request.args.get("q", "").strip().lower()
    if not q:
        return jsonify({"medicines": MEDICINES})
    results = [m for m in MEDICINES if q in (m["name"] + " " + m["category"] + " " + " ".join(m["search_terms"])).lower()]
    return jsonify({"medicines": results})

@app.route("/api/geocode")
def api_geocode():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"error": "Enter a city"}), 400
    try:
        res = requests.get("https://nominatim.openstreetmap.org/search", params={"q": q + ", Pakistan", "format": "json", "limit": 1}, headers={"User-Agent": "Pakistan-Medicine-Finder/1.0"}, timeout=10)
        data = res.json()
        if not data:
            return jsonify({"error": "Location not found"}), 404
        return jsonify({"lat": float(data[0]["lat"]), "lon": float(data[0]["lon"]), "name": data[0]["display_name"], "display_name": data[0]["display_name"]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def distance_km(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1); dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return round(R * (2 * math.asin(math.sqrt(a))), 1)

@app.route("/api/pharmacies")
def api_pharmacies():
    try:
        lat = float(request.args.get("lat", 0)); lon = float(request.args.get("lon", 0)); radius = int(request.args.get("radius", 5000))
    except:
        return jsonify({"error": "Invalid lat/lon"}), 400
    query = f"""[out:json][timeout:25];(node["amenity"="pharmacy"](around:{radius},{lat},{lon});way["amenity"="pharmacy"](around:{radius},{lat},{lon});node["shop"="pharmacy"](around:{radius},{lat},{lon});way["shop"="pharmacy"](around:{radius},{lat},{lon}););out center;"""
    try:
        res = requests.post("https://overpass-api.de/api/interpreter", data={"data": query}, timeout=30)
        data = res.json(); pharmacies = []
        for e in data.get("elements", []):
            c = e.get("center", e); t = e.get("tags", {})
            if not c.get("lat"): continue
            pharmacies.append({"name": t.get("name", "Pharmacy"), "lat": c.get("lat"), "lon": c.get("lon"), "address": (t.get("addr:street", "") + " " + t.get("addr:city", "")).strip(), "phone": t.get("phone", ""), "opening_hours": t.get("opening_hours", ""), "distance_km": distance_km(lat, lon, c.get("lat"), c.get("lon"))})
        pharmacies.sort(key=lambda x: x["distance_km"])
        return jsonify({"pharmacies": pharmacies})
    except Exception as e:
        return jsonify({"error": str(e), "pharmacies": []}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
