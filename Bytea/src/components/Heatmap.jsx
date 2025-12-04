import { useEffect, useRef } from 'react'
import { useQuery } from 'react-query'
import { analyticsAPI } from '../services/api'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

export default function Heatmap() {
  const mapRef = useRef(null)
  const mapInstanceRef = useRef(null)

  const { data, isLoading } = useQuery(
    ['heatmap'],
    () => analyticsAPI.heatmap().then((r) => r.data),
  )

  useEffect(() => {
    if (!mapRef.current || mapInstanceRef.current) return

    mapInstanceRef.current = L.map(mapRef.current).setView([25.3169, 82.9789], 12)

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap',
    }).addTo(mapInstanceRef.current)
  }, [])

  useEffect(() => {
    if (!mapInstanceRef.current || !data?.heatmap_points) return

    const map = mapInstanceRef.current

    // Clear existing layers except base tile
    map.eachLayer((layer) => {
      if (!layer._url) {
        map.removeLayer(layer)
      }
    })

    data.heatmap_points.forEach((p) => {
      const intensity = p.intensity || 0.2
      const color =
        intensity > 0.7 ? '#ef4444' : intensity > 0.4 ? '#f97316' : '#22c55e'

      L.circleMarker([p.lat, p.lon], {
        radius: 6 + p.count,
        color,
        fillColor: color,
        fillOpacity: 0.6,
        weight: 1,
      })
        .addTo(map)
        .bindPopup(`Issues: ${p.count}`)
    })
  }, [data])

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-white" />
      </div>
    )
  }

  if (!data?.heatmap_points) {
    return <p className="text-white/80 text-sm">No heatmap data available.</p>
  }

  return (
    <div className="space-y-3">
      <div
        ref={mapRef}
        className="w-full h-72 rounded-2xl overflow-hidden border border-white/20"
      />
      <p className="text-xs text-white/70">
        Showing hotspots of reported community issues. Larger and redder circles
        indicate more issues in that area.
      </p>
    </div>
  )
}
