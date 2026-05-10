import json
import os
import math
from flask import Flask, render_template, request, jsonify, redirect, url_for

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "seed_data.json")

def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

DATA = None

def get_data():
    global DATA
    if DATA is None:
        DATA = load_data()
    return DATA

# ─── Helpers ───

def haversine(lat1, lng1, lat2, lng2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

def format_distance(km):
    if km < 1:
        return f"{int(km*1000)}米"
    return f"{km:.1f}公里"

def search_pois(keyword, city=None, category=None, limit=20):
    data = get_data()
    results = []
    for poi in data["pois"]:
        score = 0
        if keyword:
            kw = keyword.lower()
            name_lower = poi["name"].lower()
            if kw in name_lower:
                score += 10
            if kw == name_lower:
                score += 20
            if kw in poi.get("address", "").lower():
                score += 5
            if kw in poi.get("category", "").lower():
                score += 8
            if kw in poi.get("subcategory", "").lower():
                score += 6
            if any(kw in tag.lower() for tag in poi.get("tags", [])):
                score += 3
            if kw in poi.get("description", "").lower():
                score += 2
        if city and poi.get("city") != city:
            if keyword and city.replace("市", "") not in poi.get("city", ""):
                continue
        if category and poi.get("category") != category:
            continue
        if score > 0 or (not keyword and category):
            if not keyword and category:
                score = poi.get("rating", 0) * 10
            results.append((score, poi))
    results.sort(key=lambda x: -x[0])
    return [r[1] for r in results[:limit]]

# ─── Page Routes ───

@app.route("/")
@app.route("/m/")
def index():
    return render_template("index.html")

@app.route("/m/place/search/")
def search_page():
    return render_template("search.html")

@app.route("/m/place/result/")
def search_results():
    word = request.args.get("word", "")
    city = request.args.get("city", "")
    return render_template("search_results.html", keyword=word, city=city)

@app.route("/m/detail/poi/")
def poi_detail():
    poid = request.args.get("poid", "")
    data = get_data()
    poi = None
    for p in data["pois"]:
        if str(p["id"]) == poid:
            poi = p
            break
    if not poi and poid:
        try:
            idx = int(poid) % len(data["pois"])
            poi = data["pois"][idx]
        except (ValueError, IndexError):
            poi = data["pois"][0]
    if not poi:
        poi = data["pois"][0]
    reviews = [r for r in data["reviews"] if r["poi_id"] == poi["id"]]
    return render_template("poi_detail.html", poi=poi, reviews=reviews)

@app.route("/m/nearby/search")
def nearby_page():
    return render_template("nearby.html")

@app.route("/m/nearby/result/")
def nearby_results():
    category = request.args.get("category", "")
    subcategory = request.args.get("subcategory", "")
    city = request.args.get("city", "北京")
    return render_template("nearby_results.html", category=category, subcategory=subcategory, city=city)

@app.route("/m/index/nav/")
def route_page():
    return render_template("route.html")

@app.route("/m/route/result/")
def route_result():
    start = request.args.get("start", "")
    end = request.args.get("end", "")
    mode = request.args.get("mode", "transit")
    return render_template("route_result.html", start=start, end=end, mode=mode)

# ─── Bus/Metro Routes ───

@app.route("/m/bus/")
def bus_page():
    return render_template("bus.html")

@app.route("/m/bus/detail/")
def bus_detail():
    route_id = request.args.get("id", "")
    data = get_data()
    route = None
    for r in data.get("bus_routes", []):
        if str(r["id"]) == route_id:
            route = r
            break
    if not route and data.get("bus_routes"):
        route = data["bus_routes"][0]
    return render_template("bus_detail.html", route=route)

# ─── API Routes ───

@app.route("/api/search")
def api_search():
    keyword = request.args.get("keyword", "")
    city = request.args.get("city", "")
    category = request.args.get("category", "")
    limit = int(request.args.get("limit", "20"))
    results = search_pois(keyword, city=city, category=category, limit=limit)
    ref_lat = float(request.args.get("lat", "39.9042"))
    ref_lng = float(request.args.get("lng", "116.4074"))
    for r in results:
        dist = haversine(ref_lat, ref_lng, r["lat"], r["lng"])
        r["distance"] = format_distance(dist)
        r["distance_km"] = round(dist, 1)
    return jsonify({"status": 0, "count": len(results), "data": results})

@app.route("/api/poi/<int:poi_id>")
def api_poi_detail(poi_id):
    data = get_data()
    for p in data["pois"]:
        if p["id"] == poi_id:
            reviews = [r for r in data["reviews"] if r["poi_id"] == poi_id]
            return jsonify({"status": 0, "data": {**p, "reviews": reviews}})
    return jsonify({"status": 1, "message": "POI not found"}), 404

@app.route("/api/nearby")
def api_nearby():
    category = request.args.get("category", "")
    subcategory = request.args.get("subcategory", "")
    city = request.args.get("city", "北京")
    lat = float(request.args.get("lat", "39.9042"))
    lng = float(request.args.get("lng", "116.4074"))
    data = get_data()
    results = []
    for poi in data["pois"]:
        match = False
        if category and poi.get("category") == category:
            match = True
        if subcategory and poi.get("subcategory") == subcategory:
            match = True
        if match:
            dist = haversine(lat, lng, poi["lat"], poi["lng"])
            poi_copy = dict(poi)
            poi_copy["distance"] = format_distance(dist)
            poi_copy["distance_km"] = round(dist, 1)
            results.append(poi_copy)
    results.sort(key=lambda x: x["distance_km"])
    return jsonify({"status": 0, "count": len(results), "data": results[:20]})

@app.route("/api/route")
def api_route():
    start = request.args.get("start", "")
    end = request.args.get("end", "")
    mode = request.args.get("mode", "transit")
    data = get_data()
    for rp in data.get("route_plans", []):
        if (start and start in rp.get("from_name", "")) and (end and end in rp.get("to_name", "")):
            result = {"from": rp["from_name"], "to": rp["to_name"]}
            if mode == "driving":
                result["plan"] = rp.get("driving", {})
            elif mode == "walking":
                result["plan"] = rp.get("walking", {})
            else:
                result["plan"] = rp.get("transit", {})
            return jsonify({"status": 0, "data": result})
    if data.get("route_plans"):
        rp = data["route_plans"][0]
        result = {"from": start or rp["from_name"], "to": end or rp["to_name"]}
        if mode == "driving":
            result["plan"] = rp.get("driving", {})
        elif mode == "walking":
            result["plan"] = rp.get("walking", {})
        else:
            result["plan"] = rp.get("transit", {})
        return jsonify({"status": 0, "data": result})
    return jsonify({"status": 1, "message": "No route found"}), 404

@app.route("/api/bus/search")
def api_bus_search():
    keyword = request.args.get("keyword", "")
    data = get_data()
    results = []
    for route in data.get("bus_routes", []):
        if keyword.lower() in route["route_name"].lower():
            results.append(route)
        elif any(keyword in stop for stop in route.get("stops", [])):
            results.append(route)
    return jsonify({"status": 0, "count": len(results), "data": results[:20]})

@app.route("/api/suggest")
def api_suggest():
    keyword = request.args.get("keyword", "")
    if not keyword:
        return jsonify({"status": 0, "data": []})
    data = get_data()
    suggestions = []
    seen = set()
    for poi in data["pois"]:
        if keyword.lower() in poi["name"].lower() and poi["name"] not in seen:
            suggestions.append({
                "name": poi["name"],
                "address": poi["address"],
                "city": poi["city"],
                "id": poi["id"]
            })
            seen.add(poi["name"])
        if len(suggestions) >= 8:
            break
    return jsonify({"status": 0, "data": suggestions})

# ─── Env-Support Hidden Routes ───

@app.route("/env/reset", methods=["POST"])
def env_reset():
    global DATA
    DATA = load_data()
    return jsonify({"status": "ok", "message": "Data reset to seed state"})

@app.route("/env/state")
def env_state():
    data = get_data()
    return jsonify({
        "poi_count": len(data["pois"]),
        "review_count": len(data["reviews"]),
        "bus_route_count": len(data.get("bus_routes", [])),
        "route_plan_count": len(data.get("route_plans", []))
    })

@app.route("/env/pois")
def env_pois():
    data = get_data()
    return jsonify(data["pois"])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
