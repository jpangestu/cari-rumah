import React from 'react';
import { MapPin, ExternalLink, Building } from 'lucide-react';

export default function PropertyHeader({ property }) {
  return (
    <div className="property-header">
      {property.image_url ? (
        <img 
          src={property.image_url} 
          alt={property.title} 
          className="detail-image"
          onError={(e) => { e.target.style.display = 'none'; }}
        />
      ) : (
        <div className="detail-image" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', backgroundColor: 'var(--bg-deep)' }}>
          <Building size={32} style={{ color: 'var(--border-color)' }} />
        </div>
      )}

      <div className="property-header-info">
        <div className="drawer-title">{property.title}</div>
        <div className="price-tag">{property.price_formatted}</div>
        <div className="location-text">
          <MapPin size={14} className="transit-color" />
          {property.location}
        </div>
      </div>

      <div className="property-meta">
        <div>🔑 Sertifikat: <strong>{property.certificate || 'Tidak Disebutkan'}</strong></div>
        {Boolean(property.electricity_watts) && property.electricity_watts > 0 && <div>⚡ Listrik: <strong>{property.electricity_watts} Watt</strong></div>}
        {property.furnishing && <div>🛋️ Furnitur: <strong>{property.furnishing}</strong></div>}
        {property.agent_name && <div>👤 Agen: <strong>{property.agent_name} {property.agency_name ? `(${property.agency_name})` : ''}</strong></div>}
        <div style={{ marginTop: '8px' }}>
          <a 
            href={property.url} 
            target="_blank" 
            rel="noreferrer"
            style={{ color: 'var(--accent-blue)', display: 'inline-flex', alignItems: 'center', gap: '4px', textDecoration: 'none' }}
          >
            Buka Halaman Utama 99.co <ExternalLink size={12} />
          </a>
        </div>
      </div>
    </div>
  );
}
