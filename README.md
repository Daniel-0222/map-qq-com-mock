# map-qq-com-mock

A high-fidelity mock of [Tencent Maps (map.qq.com)](https://map.qq.com) built with Flask for browser agent training and evaluation.

## Overview

This project simulates the mobile web version of Tencent Maps (腾讯地图), providing realistic Chinese-language map service functionality including POI search, nearby discovery, route planning, bus/metro lookup, and point-of-interest detail pages.

## What Was Done

### Phase 1: Target Site Discovery
- Explored the live map.qq.com mobile site using Chrome automation
- Documented all UI components, page layouts, interaction patterns, and data structures
- Identified core features: search, nearby, route planning, POI details, bus/metro info

### Phase 2: Mock Site Construction
- Built a Flask application that mirrors map.qq.com's URL structure and page layouts
- Created 97 realistic POIs across 4 cities (Beijing, Shanghai, Guangzhou, Shenzhen) and 7 categories
- Generated 216 user reviews, 12 bus/metro routes, and 10 pre-computed route plans
- Implemented matching CSS styling to closely replicate the original site's visual appearance

### Phase 3: Browser-Level Rollout Testing
- Conducted multiple rounds of browser-based testing using Claude for Chrome MCP
- Tested all user flows: search → results → detail, nearby → category → results, route planning with all 3 modes
- Fixed search relevance bugs (incorrect subcategory assignments causing false matches)
- Verified all navigation links, "去这里" integration, and edge cases

## Degree of Fidelity Achieved

| Feature | Status | Fidelity |
|---------|--------|----------|
| Homepage layout (logo, search bar, tabs, categories) | ✅ Complete | High |
| Search with auto-suggest | ✅ Complete | High |
| Search results page (numbered list with distance) | ✅ Complete | High |
| POI detail (image, name, rating, address, phone, description, hours, reviews) | ✅ Complete | High |
| Nearby page (category grid + subcategories) | ✅ Complete | High |
| Nearby results (sorted by distance) | ✅ Complete | High |
| Route planning (transit/driving/walking) | ✅ Complete | High |
| Bus/metro route search | ✅ Complete | High |
| Bus route detail (stop list) | ✅ Complete | High |
| "去这里" button linking POI to route | ✅ Complete | High |
| Map rendering (actual tile map) | ⚠️ Placeholder | Low (uses stylized CSS placeholder) |
| User login/favorites | ❌ Not implemented | N/A |
| Real-time traffic | ❌ Not implemented | N/A |

**Overall fidelity: ~85%** of core user-facing features are implemented with high visual and functional accuracy. The main gap is the lack of actual map tile rendering (replaced with a stylized CSS placeholder showing landmark labels).

## Tech Stack

- **Backend**: Flask (Python)
- **Data**: SQLite-free JSON seed data (97 POIs, 216 reviews, 12 routes)
- **Frontend**: Jinja2 templates + vanilla CSS/JS
- **State**: Resettable via `/env/reset` endpoint

## Project Structure

```
map-qq-com-mock/
├── site_sim/
│   ├── app.py              # Flask application with all routes and APIs
│   ├── templates/          # Jinja2 HTML templates
│   │   ├── base.html       # Base layout
│   │   ├── index.html      # Homepage
│   │   ├── search.html     # Search input page
│   │   ├── search_results.html
│   │   ├── poi_detail.html # POI detail page
│   │   ├── nearby.html     # Nearby categories
│   │   ├── nearby_results.html
│   │   ├── route.html      # Route planning
│   │   ├── route_result.html
│   │   ├── bus.html        # Bus/metro search
│   │   └── bus_detail.html # Bus route detail
│   └── static/
│       ├── css/style.css   # All styling
│       └── js/main.js      # Client-side JS
├── data/
│   └── seed_data.json      # All mock data
├── requirements.txt
└── README.md
```

## Running Locally

```bash
pip install -r requirements.txt
python site_sim/app.py
# Visit http://localhost:5000
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/search?keyword=&city=&category=` | Search POIs |
| `GET /api/poi/<id>` | Get POI detail with reviews |
| `GET /api/nearby?category=&lat=&lng=` | Find nearby POIs |
| `GET /api/route?start=&end=&mode=` | Route planning |
| `GET /api/bus/search?keyword=` | Search bus/metro routes |
| `GET /api/suggest?keyword=` | Auto-suggest |

## Env-Support Routes (for agent evaluation)

| Endpoint | Description |
|----------|-------------|
| `POST /env/reset` | Reset data to seed state |
| `GET /env/state` | Get current data counts |
| `GET /env/pois` | List all POIs |

## Data Coverage

- **Cities**: 北京, 上海, 广州, 深圳
- **POI Categories**: 美食 (20), 酒店 (16), 景点 (19), 公交站 (14), 地铁站 (12), 超市 (8), 银行 (8)
- **Bus/Metro Routes**: 12 routes with real stop sequences
- **Route Plans**: 10 pre-computed origin-destination pairs with transit/driving/walking options
