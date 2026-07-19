import React from 'react';
import { X } from 'lucide-react';
import PropertyHeader from '../drawer/PropertyHeader';
import PropertySpecs from '../drawer/PropertySpecs';
import ScoreCard from '../drawer/ScoreCard';
import LegalCard from '../drawer/LegalCard';
import FloodCard from '../drawer/FloodCard';

export default function PropertyDetailPanel({ property, onClose, isOpen }) {
  if (!property) return null;

  return (
    <div className={`right-detail-panel ${isOpen ? 'open' : ''}`}>
      <div className="right-panel-header">
        <h2 className="right-panel-title">Property Details</h2>
        <button className="right-panel-close-btn" onClick={onClose}>
          <X size={20} />
        </button>
      </div>

      <div className="right-panel-content">
        <PropertyHeader property={property} />
        <PropertySpecs property={property} />
        
        {property.scores && (
          <>
            <ScoreCard scores={property.scores} />
            <LegalCard scores={property.scores} certificate={property.certificate} />
            <FloodCard scores={property.scores} />
            
            <div className="verdict-box">
              <div className="verdict-title">Kesimpulan Analisis Agen</div>
              <div className="verdict-text">{property.scores.verdict}</div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
