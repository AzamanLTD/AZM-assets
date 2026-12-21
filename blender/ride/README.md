# blender/ride

Bodies for the Ride 3D seat picker that need more than `render_seat_turntable.py` gives.

| File | What it does |
|---|---|
| `build_urvan.py` | builds `van_urvan.blend`, an original Nissan Urvan model, from primitives |
| `render_ride_body.py` | cutaway turntable, `manifest.json` and `shell.json` for one body, with the deck height as an argument |
| `run_ride_bodies.sh <out>` | builds and renders `van_urvan` and `coach_intercity` to WebP |

The camera, light and car frame are those of `render_seat_turntable.py`, so the app needs no other code to draw them.

## Provenance

* `van_urvan`: made in-house from primitives. Size from Nissan's published figures for the Urvan wide, long, high-roof
  minibus (5320 x 1880 x 2285 mm, wheelbase 2940 mm, clearance 195 mm, 16 seats):
  https://nissan.co.ug/media/xyppjsxn/urvan_brochure_lhd_eng-fr.pdf. Shape judged by eye from the same brochure. No outside
  mesh, texture, picture or badge. First pass, to be refined against owner photos.
* `coach_intercity`: the existing in-house coach model, unchanged on disk. The render moves its door to the right-hand
  kerb side and puts the deck at 1.45 m, above the luggage bays.
