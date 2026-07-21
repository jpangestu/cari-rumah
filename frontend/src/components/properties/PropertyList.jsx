import React from "react";
import PropertyCard from "./PropertyCard";
import { Home } from "lucide-react";

export default function PropertyList({
  properties,
  recommendedIds,
  selectedProperty,
  onPropertyClick,
  isCollapsed,
  loading,
  error,
}) {
  if (isCollapsed) return null;

  // Sort properties so recommended ones appear first, maintaining backend relevance order for the rest
  const sortedProperties = [...properties].sort((a, b) => {
    const aRecommended = recommendedIds?.includes(a.id);
    const bRecommended = recommendedIds?.includes(b.id);
    if (aRecommended && !bRecommended) return -1;
    if (!aRecommended && bRecommended) return 1;
    return 0;
  });

  return (
    <div className="property-list">
      <div className="property-list-content">
        {loading ? (
          [1, 2, 3, 4, 5, 6].map((i) => (
            <div key={i} className="property-skeleton-card">
              <div className="skeleton-image"></div>
              <div className="skeleton-content">
                <div className="skeleton-text title"></div>
                <div className="skeleton-text location"></div>
                <div className="skeleton-text specs"></div>
              </div>
            </div>
          ))
        ) : error ? (
          <div className="property-list-empty" style={{ color: "#ff4d4f" }}>
            <Home size={48} />
            <p>Koneksi Backend Gagal</p>
          </div>
        ) : sortedProperties.length === 0 ? (
          <div className="property-list-empty">
            <Home size={48} />
            <p>No properties found</p>
            <span>Try searching for properties using the chat</span>
          </div>
        ) : (
          sortedProperties.map((property) => (
            <PropertyCard
              key={property.id}
              property={property}
              isRecommended={recommendedIds?.includes(property.id)}
              isSelected={selectedProperty?.id === property.id}
              onClick={onPropertyClick}
            />
          ))
        )}
      </div>
    </div>
  );
}
