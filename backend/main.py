from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any, Optional
import numpy as np
import io
import base64
from shapely.geometry import shape, mapping
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from fastapi.middleware.cors import CORSMiddleware
import datetime

try:
    import rasterio
    from rasterio.mask import mask as rio_mask
    RASTERIO_AVAILABLE = True
except Exception:
    RASTERIO_AVAILABLE = False

app = FastAPI(title="Local NDVI Demo")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class NDVIRequest(BaseModel):
    geojson: Any
    date: str
    mode: Optional[str] = "simulate"
    cog_url: Optional[str] = None
    red_band: Optional[int] = 4
    nir_band: Optional[int] = 8

def generate_synthetic_red_nir(shape_px=(512,512), seed=0):
    rng = np.random.RandomState(seed)
    base = rng.normal(loc=0.4, scale=0.08, size=shape_px)
    yy, xx = np.indices(shape_px)
    cy, cx = shape_px[0]//2, shape_px[1]//2
    r = min(shape_px)//3
    mask = ((xx-cx)**2 + (yy-cy)**2) < (r**2)
    nir = np.clip(base + 0.25*mask + rng.normal(0, 0.02, shape_px), 0, 1)
    red = np.clip(base - 0.05*mask + rng.normal(0, 0.02, shape_px), 0, 1)
    return red, nir

def compute_ndvi_from_arrays(red, nir, nodata_mask=None):
    denom = (nir + red).astype('float32')
    denom_zero = denom == 0
    denom[denom_zero] = np.nan
    ndvi = (nir - red) / denom
    if nodata_mask is not None:
        ndvi = np.where(nodata_mask, np.nan, ndvi)
    return ndvi

def ndvi_to_png_base64(ndvi_arr, cmap_name='RdYlGn'):
    vmin, vmax = -1.0, 1.0
    cmap = plt.get_cmap(cmap_name)
    norm = plt.Normalize(vmin=vmin, vmax=vmax)
    mapped = cmap(norm(ndvi_arr))
    alpha = np.where(np.isfinite(ndvi_arr), 1.0, 0.0)
    mapped[...,3] = alpha
    img = (mapped * 255).astype(np.uint8)
    pil = Image.fromarray(img)
    buf = io.BytesIO()
    pil.save(buf, format='PNG')
    b64 = base64.b64encode(buf.getvalue()).decode('ascii')
    return b64

@app.get("/")
async def root():
    return {"message": "NDVI API Backend running. Use POST /api/ndvi endpoint."}

@app.post('/api/ndvi')
async def ndvi_endpoint(req: NDVIRequest):
    try:
        _ = datetime.datetime.fromisoformat(req.date)
    except Exception:
        try:
            datetime.datetime.strptime(req.date, '%Y-%m-%d')
        except Exception:
            raise HTTPException(status_code=400, detail='date must be ISO format or YYYY-MM-DD')

    try:
        poly = shape(req.geojson)
    except Exception:
        raise HTTPException(status_code=400, detail='invalid geojson')

    if req.mode == 'simulate' or not RASTERIO_AVAILABLE:
        red, nir = generate_synthetic_red_nir(shape_px=(512,512), seed=42)
        ndvi = compute_ndvi_from_arrays(red, nir)
        minx, miny, maxx, maxy = poly.bounds
        h,w = ndvi.shape
        xs = np.linspace(minx, maxx, w)
        ys = np.linspace(maxy, miny, h)
        xv, yv = np.meshgrid(xs, ys)
        from shapely.vectorized import contains
        mask = contains(poly, xv, yv)
        ndvi_masked = np.where(mask, ndvi, np.nan)
        mean = float(np.nanmean(ndvi_masked))
        std = float(np.nanstd(ndvi_masked))
        png_b64 = ndvi_to_png_base64(ndvi_masked)
        return {"mean": mean, "std": std, "overlay_png_base64": png_b64}

    if req.mode == 'cog_url':
        if not RASTERIO_AVAILABLE:
            raise HTTPException(status_code=500, detail='rasterio not available')
        if not req.cog_url:
            raise HTTPException(status_code=400, detail='cog_url required')
        try:
            with rasterio.open(req.cog_url) as src:
                red = src.read(req.red_band).astype('float32') / 10000.0
                nir = src.read(req.nir_band).astype('float32') / 10000.0
                ndvi = compute_ndvi_from_arrays(red, nir)
                mean = float(np.nanmean(ndvi))
                std = float(np.nanstd(ndvi))
                png_b64 = ndvi_to_png_base64(ndvi)
                return {"mean": mean, "std": std, "overlay_png_base64": png_b64}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f'error processing COG: {e}')

    raise HTTPException(status_code=400, detail='unknown mode')
