import React from 'react';

export default function PropertySpecs({ property }) {
  return (
    <div className="specs-grid">
      <div className="spec-item">
        <div className="spec-value">{property.bedrooms || '-'}</div>
        <div className="spec-label">Bedrooms</div>
      </div>
      <div className="spec-item">
        <div className="spec-value">{property.bathrooms || '-'}</div>
        <div className="spec-label">Bathrooms</div>
      </div>
      <div className="spec-item">
        <div className="spec-value">{property.land_size_m2 ? `${property.land_size_m2}m²` : '-'}</div>
        <div className="spec-label">Land Size</div>
      </div>
    </div>
  );
}
