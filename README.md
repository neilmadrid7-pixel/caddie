# Caddie

A personal golf caddie web app: hole maps with aerial photos, GPS distances to the green, one-tap shot logging, a scorecard, per-club shot patterns and a suggested club and aim point for each shot.

Course: Golf Santander (Boadilla del Monte, Madrid).

Shot data stays in the phone's browser storage; nothing is sent anywhere.

## Data credits

- Course layout: © OpenStreetMap contributors, ODbL 1.0
- Aerial photos: PNOA, © Instituto Geográfico Nacional de España, CC BY 4.0

`tools/` holds the source page and the build script that produced `index.html`.

Terrain heights: MDT05, Instituto Geográfico Nacional (IGN Spain), CC BY 4.0. Wind: Open-Meteo forecast API (CC BY 4.0), fetched on the phone.
Green surfaces: MDT50cm (PNOA LiDAR, 3rd coverage, 2024), Instituto Geográfico Nacional (IGN Spain), CC BY 4.0.
