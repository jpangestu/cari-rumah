import React from 'react';
import PropertyCard from './PropertyCard';
import { Home } from 'lucide-react';

export default function PropertyList({ 
  properties, 
  recommendedIds, 
  selectedProperty, 
  onPropertyClick,
  isCollapsed 
}) {
  if (isCollapsed) return null;

  return (
    <div className="property-list">
      <div className="property-list-header">
        <h3>Properties</h3>
        <span className="property-count">{properties.length}</span>
      </div>
      
      <div className="property-list-content">
        {properties.length === 0 ? (
          <div className="property-list-empty">
            <Home size={48} />
            <p>No properties found</p>
            <span>Try searching for properties using the chat</span>
          </div>
        ) : (
          properties.map(property => (
            <PropertyCard
              key={property.id}
              property={property}
              isRecommended={recommendedIds.includes(property.id)}
              isSelected={selectedProperty?.id === property.id}
              onClick={onPropertyClick}
            />
          ))
        )}
      </div>
    </div>
  );
}
