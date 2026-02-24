# Map Satellite View Enhancement

## ✅ What's New

The map now includes **multiple satellite imagery options** for better area selection!

## Available Map Layers

### 1. **Satellite View** (Default) ⭐
- High-resolution satellite imagery from Esri
- Best for identifying buildings and structures
- Max zoom: Level 19
- **Recommended for area selection**

### 2. **Google Satellite**
- Alternative satellite imagery from Google
- Very high resolution
- Max zoom: Level 20
- Great for detailed views

### 3. **Google Hybrid**
- Satellite imagery + road labels and names
- Best of both worlds
- Shows building outlines with street names
- **Best for identifying specific locations**

### 4. **Satellite + Labels**
- Esri satellite + CARTO labels
- Clean overlay of place names
- Good for context

### 5. **Street Map**
- Traditional OpenStreetMap view
- Shows roads, buildings, and landmarks
- Good for general navigation

## How to Use

### Switching Layers
1. Look for the **layer control** icon in the top-right corner of the map
2. Click on it to see all available layers
3. Select your preferred view (Satellite View is selected by default)

### Drawing Areas
1. **Polygon Tool**: Click the polygon icon in the top-left
2. Click on the map to create points
3. Double-click to finish the polygon
4. The area will be automatically selected

### Rectangle Tool
1. Click the rectangle icon in the top-left
2. Click and drag to create a rectangular area
3. Release to finish

## Tips for Best Results

### For Urban Areas
- Use **Google Hybrid** or **Satellite + Labels**
- Helps identify street names and building numbers
- Easier to correlate with cadastral records

### For Rural/Undeveloped Areas
- Use **Satellite View** or **Google Satellite**
- Pure satellite imagery without labels
- Better for identifying structures

### For Precise Selection
- Zoom in to level 18-20
- Use **Google Satellite** for maximum detail
- Draw tight polygons around specific buildings

### Recommended Workflow
1. Start with **Google Hybrid** to identify the general area
2. Switch to **Google Satellite** for detailed view
3. Zoom in to level 18+
4. Draw your polygon around the target area
5. Keep areas small (few km²) for faster processing

## Map Features

### Zoom Levels
- **Level 12-14**: City/district view
- **Level 15-16**: Neighborhood view
- **Level 17-18**: Street/block view
- **Level 19-20**: Individual building view ⭐ **Recommended**

### Controls
- **Zoom**: Use mouse wheel or +/- buttons
- **Pan**: Click and drag
- **Layer Switch**: Top-right control
- **Drawing Tools**: Top-left control

## Technical Details

### Satellite Imagery Sources
- **Esri World Imagery**: Free, high-quality satellite imagery
- **Google Tiles**: Very high resolution, updated frequently
- **CARTO Labels**: Clean, minimal label overlay

### Why Multiple Options?
- Different sources have different update frequencies
- Some areas have better coverage in one source vs another
- Labels help with location identification
- Pure satellite is better for structure detection

## Troubleshooting

### Map Not Loading?
- Check your internet connection
- Try switching to a different layer
- Refresh the page

### Blurry Images?
- Zoom in further (level 18-20)
- Try Google Satellite for better resolution
- Some rural areas may have lower resolution imagery

### Can't See Buildings Clearly?
- Switch to **Google Satellite** or **Google Hybrid**
- Zoom to level 19-20
- Ensure you're looking at a recent imagery date

## Future Enhancements

Coming soon:
- [ ] Google Earth Engine integration for historical imagery
- [ ] Date selector to see changes over time
- [ ] Measurement tools (area, distance)
- [ ] Export selected area as image
- [ ] Custom overlay of cadastral boundaries

---

**Note**: The satellite imagery is provided by third-party services (Esri, Google, CARTO). Image quality and update frequency depend on these providers.
