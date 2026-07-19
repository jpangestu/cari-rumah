import React from 'react';
import { useMap } from '../../hooks/useMap';

export default function MapView({ properties, selectedProperty, recommendedIds, onMarkerClick }) {
  const { mapContainerRef } = useMap({ 
    properties, 
    selectedProperty, 
    recommendedIds, 
    onMarkerClick 
  });

  return <div ref={mapContainerRef} className="map-element" />;
}
