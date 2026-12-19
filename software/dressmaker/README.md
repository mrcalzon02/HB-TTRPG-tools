# Dressmaker commission generator v1.0

Run `python dressmaker.py` with Python 3. No external dependencies.

Roll two independent D6. Style counts: 1,2,2,3,3,4. Ancillary counts: 0,1,1,2,2,3. Select distinct styles and roll 1D31+49 for each minimum score (50–80 inclusive).

Ancillary D10 categories: primary fabric, secondary fabric, primary colour, secondary colour, lace or trim, gemstones, tassels or fringe, embroidery, garment component, prohibited component. Select a specific available item. Reroll duplicates and contradictions. All required scores and components must be satisfied; prohibited components must be absent. Unspecified details remain at the dressmaker's discretion. Regenerate impossible commissions.

The current Python implementation samples eligible category/item pairs, not uniform categories. Inventories are illustrative, not canonical. Actual construction feasibility must be checked manually.

Android APK: not compiled or signed; no installable package is available.
