# blender/m3b: vertical dioramas (milestone M3b)

Headless Blender 5.3 scripts for the Stay, Eat and Shop renders the app ships under `assets/render/`.
All scenes are built from primitives in code, so any of them can be recoloured or rearranged and re-rendered.
Lighting is the One Sun (a warm key from the upper left in front) plus a soft neutral world and one dim fill;
the Standard colour transform keeps brand colours as authored. These are scene dioramas, so they use their own
sun rather than the single-object studio rig in `blender/common` (which is for sprites relit in the app).

| Script | Output | Notes |
|---|---|---|
| `stay_room.py --variant single\|twin\|double\|suite` | 12 sway frames (`room_<variant>_NN`) | camera swings azimuth 18 to 72 degrees |
| `stay_facade.py` | `facade` | cut-out; the app paints the sky behind it |
| `eat_dining_room.py` | `dining_room` | prints `AZ_SLOTS`: image position of each table kind (t2a, t2b, t4a, t4b, t6, t8) |
| `eat_dishes.py` | `dish_<kind>` | rice, grill, soup, burger, pizza, drink, dessert, breakfast, bowl |
| `shop_storefront.py` | `store`, `goods_<kind>` | goods sprites share the store's camera and scale; prints `AZ_SLOTS`, `AZ_SIGN`, `AZ_PXM` |
| `test_goods.py` | `goods_tshirt`, `notebook`, `bottle`, `headphones`, `mug`, `lamp`, `tote`, `candle` | for the testing shops; `tools/testing_pictures.py` sets them on their grounds |

Run (example): `blender -b --factory-startup -P blender/m3b/stay_room.py -- --variant double --frames 12 --size 400 --out out/m3b/stay`,
then `python tools/m3b_to_webp.py out/m3b/stay` (needs ffmpeg with libwebp). Printed slot positions are copied into the app
(`kEatTableSlots`, `kShopSlots`). Every shape is original; no outside models, textures or code (see ORIGINS.md).
