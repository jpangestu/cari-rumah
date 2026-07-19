import React from 'react';
import MapView from '../map/MapView';

export default function CenterMap({ 
  properties, 
  selectedProperty, 
  recommendedIds, 
  onMarkerClick 
}) {
  return (
    <div className="center-map-panel">
      <MapView 
        properties={properties}
        selectedProperty={selectedProperty}
        recommendedIds={recommendedIds}
        onMarkerClick={onMarkerClick}
      />
    </div>
  );
}
