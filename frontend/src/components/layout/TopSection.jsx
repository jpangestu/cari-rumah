import React from 'react';
import MapView from '../map/MapView';
import PropertyList from '../properties/PropertyList';
import PropertyListToggle from '../properties/PropertyListToggle';

export default function TopSection({ 
  properties, 
  selectedProperty, 
  recommendedIds, 
  onMarkerClick,
  onPropertyClick,
  isListCollapsed,
  onToggleList
}) {
  return (
    <div className="top-section">
      <div className="map-container">
        <MapView 
          properties={properties}
          selectedProperty={selectedProperty}
          recommendedIds={recommendedIds}
          onMarkerClick={onMarkerClick}
        />
        <PropertyListToggle 
          isCollapsed={isListCollapsed}
          onToggle={onToggleList}
        />
      </div>
      
      <PropertyList 
        properties={properties}
        recommendedIds={recommendedIds}
        selectedProperty={selectedProperty}
        onPropertyClick={onPropertyClick}
        isCollapsed={isListCollapsed}
      />
    </div>
  );
}
