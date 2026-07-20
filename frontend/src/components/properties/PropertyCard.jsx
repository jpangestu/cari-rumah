import React from 'react';
import { MapPin, Home, Bed, Bath, Sparkles, ShieldCheck } from 'lucide-react';

export default function PropertyCard({ property, isRecommended, isSelected, onClick }) {
  const getCertColorClass = (cert) => {
    if (!cert) return '';
    const upper = cert.toUpperCase();
    if (upper.includes('SHM')) return 'cert-shm';
    if (upper.includes('HGB')) return 'cert-hgb';
    return 'cert-other';
  };

  const safeOverallScore = property?.scores?.overall_score;

  return (
    <div 
      id={`property-card-${property.id}`}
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
            <Home size={28} />
          </div>
        )}
        
        {isRecommended && (
          <div className="card-badge-recommended">
            <Sparkles size={10} /> Rekomendasi
          </div>
        )}


      </div>
      
      <div className="property-card-content">
        <div className="property-card-header-row">
          <div className="property-card-price">{property.price_formatted}</div>
          {typeof safeOverallScore === 'number' && !isNaN(safeOverallScore) && (
            <div className="property-card-score-pill">
              {safeOverallScore.toFixed(1)}/10
            </div>
          )}
        </div>

        <div className="property-card-title" title={property.title}>
          {property.title}
        </div>

        <div className="property-card-location">
          <MapPin size={12} />
          {(property.location || '').split(',')[0] || 'Jabodetabek'}
        </div>

        <div className="property-card-specs">
          {property.bedrooms && (
            <span className="spec-item">
              <Bed size={13} /> {property.bedrooms} KT
            </span>
          )}
          {property.bathrooms && (
            <span className="spec-item">
              <Bath size={13} /> {property.bathrooms} KM
            </span>
          )}
          {property.building_size_m2 && (
            <span className="spec-item">
              LB: {property.building_size_m2}m²
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
