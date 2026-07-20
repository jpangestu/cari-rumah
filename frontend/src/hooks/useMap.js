import { useEffect, useRef } from 'react';
import L from 'leaflet';

export function useMap({ properties, selectedProperty, recommendedIds, onMarkerClick }) {
  const mapContainerRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const markersRef = useRef({});

  // Initialize map
  useEffect(() => {
    if (!mapContainerRef.current || mapInstanceRef.current) return;
    
    const map = L.map(mapContainerRef.current, {
      center: [-6.40, 106.82],
      zoom: 11,
      zoomControl: true
    });

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      attribution: '&copy; OpenStreetMap contributors'
    }).addTo(map);

    mapInstanceRef.current = map;

    // Force map to recalculate its bounds inside the mini container
    setTimeout(() => {
      map.invalidateSize();
    }, 200);

    return () => {
      map.remove();
      mapInstanceRef.current = null;
    };
  }, []);

  // Update markers
  useEffect(() => {
    const map = mapInstanceRef.current;
    if (!map) return;

    // Re-invalidate size to keep strictly within top 35vh pane
    map.invalidateSize();

    // Clear old markers
    Object.values(markersRef.current).forEach(marker => marker.remove());
    markersRef.current = {};

    // Render new markers
    properties.forEach(prop => {
      if (prop.latitude && prop.longitude) {
        const isRec = recommendedIds.includes(prop.id);
        const isSel = selectedProperty?.id === prop.id;
        
        const customIcon = L.divIcon({
          className: 'custom-div-icon',
          html: `<div class="map-marker-pin ${isRec ? 'recommended' : ''} ${isSel ? 'selected' : ''}"></div>`,
          iconSize: [24, 24],
          iconAnchor: [12, 24]
        });

        const marker = L.marker([prop.latitude, prop.longitude], { icon: customIcon })
          .addTo(map)
          .on('click', () => {
            if (onMarkerClick) onMarkerClick(prop);
          });

        markersRef.current[prop.id] = marker;
      }
    });

    // Fit bounds to recommended properties
    const recPropsWithCoords = properties.filter(p => recommendedIds.includes(p.id) && p.latitude && p.longitude);
    if (recPropsWithCoords.length > 0) {
      const group = L.featureGroup(recPropsWithCoords.map(p => L.marker([p.latitude, p.longitude])));
      map.fitBounds(group.getBounds().pad(0.3));
    }
  }, [properties, recommendedIds, selectedProperty, onMarkerClick]);

  // Fly to selected property
  useEffect(() => {
    if (selectedProperty && selectedProperty.latitude && selectedProperty.longitude && mapInstanceRef.current) {
      mapInstanceRef.current.invalidateSize();
      mapInstanceRef.current.flyTo([selectedProperty.latitude, selectedProperty.longitude], 14, {
        duration: 1.2
      });
    }
  }, [selectedProperty]);

  return { mapContainerRef, mapInstanceRef };
}
