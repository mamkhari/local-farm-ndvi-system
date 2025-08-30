# Local Farm NDVI Monitoring

A simple full-stack application to calculate and visualize NDVI (Normalized Difference Vegetation Index) from Sentinel-2 imagery over a user-defined farm area.  
The frontend uses **React + Vite + Leaflet**, and the backend uses **FastAPI**.

---

## Features

- **Farm Boundary Input:**  
  Draw your farm directly on the map or upload a GeoJSON/KML file.

- **Greenness Monitoring:**  
  Computes NDVI (Normalized Difference Vegetation Index) to show plant health.

- **Summary Statistics:**  
  Displays mean NDVI and standard deviation for selected fields.

- **Interactive Dashboard:**  
  Pick any date to view NDVI data for that week.

- **Runs Locally:**  
  No API keys or account signups required. You can use real Sentinel-2 COG imagery or simulated data.

---


## Requirements

- Python 3.8+  
- Node.js 18+  
- npm

## Tech Stack

- **Frontend**: React 18, Vite, Leaflet, Leaflet Draw  
- **Backend**: FastAPI, Python 3, rasterio, numpy  
- **Data Source**: Sentinel-2 Level 2A imagery (via local Cloud Optimized GeoTIFFs (COGs) or public Sentinel-2 links)

---

## Screenshots / Example Result

![NDVI Map Example](./map.png)  
**Green areas represent healthy vegetation (high NDVI), red/brown areas represent low vegetation or bare soil.**

---

## Setup Instructions

### 1. Clone the repository

```
git clone <your-repo-url>
cd local-farm-ndvi-system

```


### 2. Install and Run Backend

`cd backend`

### Optional: create a virtual environment

```
python3 -m venv venv
source venv/bin/activate 
pip install -r requirements.txt # Install dependencies
uvicorn main:app --reload # Run the FastAPI backend
```

**The backend will be available at:** [http://127.0.0.1:8000](http://127.0.0.1:8000)

### 3. Install and Run Frontend

`cd ../frontend`

# Install dependencies
`npm install`

# Start the development server
`npm run dev`

**The frontend will be available at:** http://localhost:5173

### 4. Using the Application

- Open the frontend URL in your browser.
- Draw your farm boundary using the interactive map tools, or upload a GeoJSON file.
- Select the date for Sentinel-2 imagery.
- Click **Calculate NDVI**.
- View the NDVI raster overlay with color-coded vegetation health.
- Optionally, export NDVI results for further analysis.


## File Structure

```

local-farm-ndvi-system/
├── backend/
│ ├── main.py # FastAPI backend server
│ └── requirements.txt # Backend Python dependencies
├── frontend/
│ ├── index.html # Vite frontend entry
│ ├── package.json # Frontend dependencies
│ └── src/ # React source code (components, pages, styles)
├── ndvi-example.png # Example NDVI result image
└── README.md # Project documentation

```

## Notes

- Ensure the backend server is running before using the frontend.
- The system uses local or publicly available Sentinel-2 COGs for NDVI computation.
- The map supports zoom, pan, and drawing multiple polygons.
- Designed for easy setup without requiring API keys or complex external services.


