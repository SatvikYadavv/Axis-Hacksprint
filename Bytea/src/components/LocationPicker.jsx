import { useEffect, useRef } from 'react'
import L from 'leaflet'

export default function LocationPicker({ lat, lon, onChange }) {
  const mapRef = useRef(null)
  const mapInstanceRef = useRef(null)
  const markerRef = useRef(null)

  useEffect(() => {
    if (!mapRef.current || mapInstanceRef.current) return

    const defaultLat = lat || 20.5937  // India center
    const defaultLon = lon || 78.9629

    const map = L.map(mapRef.current).setView([defaultLat, defaultLon], 5)
    mapInstanceRef.current = map

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap',
    }).addTo(map)

    const marker = L.marker([defaultLat, defaultLon], { draggable: true }).addTo(map)
    markerRef.current = marker

    const updatePos = (e) => {
      const { lat, lng } = e.target.getLatLng()
      onChange({ latitude: lat, longitude: lng })
    }

    marker.on('dragend', updatePos)

    map.on('click', (e) => {
      const { lat, lng } = e.latlng
      marker.setLatLng([lat, lng])
      onChange({ latitude: lat, longitude: lng })
    })

    return () => {
      map.off()
      map.remove()
    }
  }, [])

  return (
    <div>
      <label className="block text-sm mb-1">Location on map</label>
      <div
        ref={mapRef}
        className="w-full h-64 rounded-xl overflow-hidden border border-white/30"
      />
      <p className="text-xs text-white/60 mt-1">
        Click on the map or drag the marker to set the exact location.
      </p>
    </div>
  )
}
