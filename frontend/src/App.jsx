import React, { useEffect, useRef, useState } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import 'leaflet-draw'
import 'leaflet-draw/dist/leaflet.draw.css'

export default function App(){
  const mapRef = useRef(null)
  const drawLayerRef = useRef(null)
  const [selectedGeoJSON, setSelectedGeoJSON] = useState(null)
  const [date, setDate] = useState(new Date().toISOString().slice(0,10))
  const [stats, setStats] = useState(null)
  const [overlayUrl, setOverlayUrl] = useState(null)

  useEffect(()=>{
    if(mapRef.current) return
    const map = L.map('map').setView([ -25.7, 28.2 ], 13)
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19}).addTo(map)
    mapRef.current = map

    const drawLayer = new L.FeatureGroup()
    drawLayer.addTo(map)
    drawLayerRef.current = drawLayer

    const drawControl = new L.Control.Draw({
      edit: { featureGroup: drawLayer },
      draw: { polygon: true, polyline: false, rectangle: true, circle: false, marker: false }
    })
    map.addControl(drawControl)

    map.on(L.Draw.Event.CREATED, (e)=>{
      const layer = e.layer
      drawLayer.clearLayers()
      drawLayer.addLayer(layer)
      const gj = layer.toGeoJSON().geometry
      setSelectedGeoJSON(gj)
    })

  }, [])

  function handleUpload(e){
    const f = e.target.files[0]
    if(!f) return
    const reader = new FileReader()
    reader.onload = () => {
      try{
        const obj = JSON.parse(reader.result)
        let geom = null
        if(obj.type === 'FeatureCollection') geom = obj.features[0].geometry
        else if(obj.type === 'Feature') geom = obj.geometry
        else geom = obj
        setSelectedGeoJSON(geom)
        const layer = L.geoJSON(obj).getLayers()[0]
        const drawLayer = drawLayerRef.current
        drawLayer.clearLayers()
        drawLayer.addLayer(layer)
        mapRef.current.fitBounds(layer.getBounds())
      }catch(err){
        alert('Invalid GeoJSON')
      }
    }
    reader.readAsText(f)
  }

  async function getNDVI(){
    if(!selectedGeoJSON){ alert('Please draw or upload a polygon'); return }
    const payload = { geojson: selectedGeoJSON, date: date, mode: 'simulate' }
    setStats(null)
    setOverlayUrl(null)
    try{
      const resp = await fetch('http://localhost:8000/api/ndvi', {
        method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)
      })
      const data = await resp.json()
      if(!resp.ok) throw new Error(data.detail || 'server error')
      setStats({ mean: data.mean, std: data.std })
      const url = 'data:image/png;base64,' + data.overlay_png_base64
      setOverlayUrl(url)
      if(window._ndviOverlay){ mapRef.current.removeLayer(window._ndviOverlay); window._ndviOverlay = null }
      const poly = selectedGeoJSON
      const coords = poly.coordinates[0]
      const lats = coords.map(c => c[1])
      const lons = coords.map(c => c[0])
      const minLat = Math.min(...lats), maxLat = Math.max(...lats)
      const minLon = Math.min(...lons), maxLon = Math.max(...lons)
      const bounds = [[minLat, minLon],[maxLat, maxLon]]
      window._ndviOverlay = L.imageOverlay(url, bounds, {opacity:0.7}).addTo(mapRef.current)
      mapRef.current.fitBounds(bounds)
    }catch(err){
      alert('Error: ' + err)
    }
  }

  return (
    <div style={{display:'flex', height:'100vh'}}>
      <div id="map" style={{flex:1}}></div>
      <div style={{width:320, padding:12, boxShadow:'-2px 0 6px rgba(0,0,0,0.1)'}}>
        <h3>Local NDVI Demo</h3>
        <div>
          <label>Date: </label>
          <input type="date" value={date} onChange={(e)=>setDate(e.target.value)} />
        </div>
        <div style={{marginTop:8}}>
          <label>Upload GeoJSON: </label>
          <input type="file" accept=".json,.geojson" onChange={handleUpload} />
        </div>
        <div style={{marginTop:8}}>
          <button onClick={getNDVI}>Get NDVI</button>
        </div>
        <div style={{marginTop:12}}>
          <strong>Stats</strong>
          <div>Mean: {stats ? stats.mean.toFixed(3) : '—'}</div>
          <div>Std: {stats ? stats.std.toFixed(3) : '—'}</div>
        </div>
        <div style={{marginTop:12, fontSize:12,color:'#666'}}>
          Draw a polygon using the map draw tools, or upload a GeoJSON. The demo runs locally and by default uses a simulated NDVI image so no accounts or API keys are required.
        </div>
      </div>
    </div>
  )
}
