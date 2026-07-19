import React from 'react';
import { MapPin, Home, Bed, Bath } from 'lucide-react';

export default function PropertyCard({ property, isRecommended, isSelected, onClick }) {
  return (
    <div 
      className={`property-card ${isRecommended ? 'recommended' : ''} ${isSelected ? 'selected' : ''}`}
      onClick={() => onClick(property)}
    >
      <div className="property-card-image">
        {property.image_url ? (
          <img 
            src={property.image_url} 
            alt={property.title}
            onError={(e) => { e.target.style.display = 'none'; }}
          />
        ) : (
          <div className="property-card-image-placeholder">
            <Home size={24} />
          </div>
        )}
      </div>
      
      <div className="property-card-content">
        <div className="property-card-price">{property.price_formatted}</div>
        <div className="property-card-title">{property.title}</div>
        <div className="property-card-location">
          <MapPin size={12} />
          {property.location.split(',')[0]}
        </div>
        <div className="property-card-specs">
          {property.bedrooms && (
            <span className="spec-item">
              <Bed size={14} /> {property.bedrooms}
            </span>
          )}
          {property.bathrooms && (
            <span className="spec-item">
              <Bath size={14} /> {property.bathrooms}
            </span>
          )}
        </div>
        {property.scores && (
          <div className="property-card-score">
            <span className="score-label">Score:</span>
            <span className="score-value">{property.scores.overall_score.toFixed(1)}/10</span>
          </div>
        )}
      </div>
    </div>
  );
}
