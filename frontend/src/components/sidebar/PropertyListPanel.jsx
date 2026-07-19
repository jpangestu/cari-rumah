import React, { useMemo } from 'react';
import PropertyCard from '../properties/PropertyCard';
import { Home } from 'lucide-react';

export default function PropertyListPanel({ 
  properties, 
  recommendedIds, 
  selectedProperty, 
  onPropertyClick 
}) {
  // Sort properties: recommended first, then others
  const sortedProperties = useMemo(() => {
    const recommended = properties.filter(p => recommendedIds.includes(p.id));
    const others = properties.filter(p => !recommendedIds.includes(p.id));
    return [...recommended, ...others];
  }, [properties, recommendedIds]);

  return (
    <div className="property-list-panel">
      <div className="property-list-panel-header">
        <h3>Properties</h3>
        <span className="property-count">{properties.length}</span>
      </div>
      
      <div className="property-list-panel-content">
        {sortedProperties.length === 0 ? (
          <div className="property-list-empty">
            <Home size={48} />
            <p>No properties found</p>
            <span>Try searching for properties using the chat</span>
          </div>
        ) : (
          <>
            {recommendedIds.length > 0 && (
              <div className="recommended-section-header">
                ⭐ Recommended Properties
              </div>
            )}
            {sortedProperties.map(property => (
              <PropertyCard
                key={property.id}
                property={property}
                isRecommended={recommendedIds.includes(property.id)}
                isSelected={selectedProperty?.id === property.id}
                onClick={onPropertyClick}
              />
            ))}
          </>
        )}
      </div>
    </div>
  );
}
