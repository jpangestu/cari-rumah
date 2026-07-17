import React, { useState, useEffect, useRef } from 'react';
import L from 'leaflet';
import { 
  Send, 
  MapPin, 
  X, 
  Award, 
  TrendingUp, 
  CheckCircle, 
  AlertTriangle, 
  ShieldAlert, 
  ShieldCheck,
  FileText,
  Home, 
  Compass, 
  Layers, 
  UserCheck,
  Building,
  Activity,
  ChevronRight,
  ExternalLink
} from 'lucide-react';

export default function App() {
  const [properties, setProperties] = useState([]);
  const [messages, setMessages] = useState([
    {
      sender: 'agent',
      text: 'Halo! Saya adalah Asisten Lingkungan & Properti Anda. Tuliskan kriteria rumah yang Anda cari (misal: "Cari rumah di Bogor dekat stasiun di bawah 2 Miliar" atau "Cari rumah bebas banjir di Depok dekat sekolah"), dan saya akan mencarikannya untuk Anda!'
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [selectedProperty, setSelectedProperty] = useState(null);
  const [recommendedIds, setRecommendedIds] = useState([]);

  const mapContainerRef = useRef(null);
  const mapInstanceRef = useRef(null);
  const markersRef = useRef({});
  const messageEndRef = useRef(null);

  // 1. Fetch properties on mount
  useEffect(() => {
    fetchProperties();
  }, []);

  const fetchProperties = async () => {
    try {
      const res = await fetch('/api/properties');
      const data = await res.json();
      setProperties(data);
    } catch (err) {
      console.error("Failed to fetch properties:", err);
    }
  };

  // 2. Initialize Leaflet Map
  useEffect(() => {
    if (!mapContainerRef.current) return;
    
    // Create map instance
    const map = L.map(mapContainerRef.current, {
      center: [-6.40, 106.82], // Centered around Depok/Bogor area
      zoom: 11,
      zoomControl: true
    });

    // Add Dark-theme styled OpenStreetMap tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      attribution: '&copy; OpenStreetMap contributors'
    }).addTo(map);

    mapInstanceRef.current = map;

    return () => {
      map.remove();
      mapInstanceRef.current = null;
    };
  }, []);

  // 3. Sync property markers on map
  useEffect(() => {
    const map = mapInstanceRef.current;
    if (!map) return;

    // Clear old markers
    Object.values(markersRef.current).forEach(marker => marker.remove());
    markersRef.current = {};

    // Render pins for all properties with coordinates
    properties.forEach(prop => {
      if (prop.latitude && prop.longitude) {
        const isRec = recommendedIds.includes(prop.id);
        const isSel = selectedProperty?.id === prop.id;
        
        // Custom div-icon matching CSS definitions
        const customIcon = L.divIcon({
          className: 'custom-div-icon',
          html: `<div class="map-marker-pin ${isRec ? 'recommended' : ''} ${isSel ? 'selected' : ''}"></div>`,
          iconSize: [24, 24],
          iconAnchor: [12, 24]
        });

        const marker = L.marker([prop.latitude, prop.longitude], { icon: customIcon })
          .addTo(map)
          .on('click', () => {
            setSelectedProperty(prop);
          });

        markersRef.current[prop.id] = marker;
      }
    });

    // If there are recommended items, fit bounds to them
    const recPropsWithCoords = properties.filter(p => recommendedIds.includes(p.id) && p.latitude && p.longitude);
    if (recPropsWithCoords.length > 0) {
      const group = L.featureGroup(recPropsWithCoords.map(p => L.marker([p.latitude, p.longitude])));
      map.fitBounds(group.getBounds().pad(0.3));
    }
  }, [properties, recommendedIds]);

  // 4. Update marker classes dynamically when selection changes
  useEffect(() => {
    properties.forEach(prop => {
      const marker = markersRef.current[prop.id];
      if (marker) {
        const isRec = recommendedIds.includes(prop.id);
        const isSel = selectedProperty?.id === prop.id;
        
        const newIcon = L.divIcon({
          className: 'custom-div-icon',
          html: `<div class="map-marker-pin ${isRec ? 'recommended' : ''} ${isSel ? 'selected' : ''}"></div>`,
          iconSize: [24, 24],
          iconAnchor: [12, 24]
        });
        
        marker.setIcon(newIcon);
        if (isSel) {
          marker.setZIndexOffset(1000);
        } else {
          marker.setZIndexOffset(0);
        }
      }
    });

    // Fly to selected property pin
    if (selectedProperty && selectedProperty.latitude && selectedProperty.longitude && mapInstanceRef.current) {
      mapInstanceRef.current.flyTo([selectedProperty.latitude, selectedProperty.longitude], 14, {
        duration: 1.2
      });
    }
  }, [selectedProperty, recommendedIds]);

  // Scroll to bottom of chat
  useEffect(() => {
    messageEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  // Send message API call
  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userQuery = input.trim();
    setInput('');
    setMessages(prev => [...prev, { sender: 'user', text: userQuery }]);
    setLoading(true);

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userQuery })
      });
      const data = await res.json();

      setMessages(prev => [...prev, { 
        sender: 'agent', 
        text: data.response_text,
        matchingIds: data.matching_ids
      }]);

      // Refresh database records (e.g. in case of dynamic ingestion cache miss)
      await fetchProperties();

      if (data.matching_ids && data.matching_ids.length > 0) {
        setRecommendedIds(data.matching_ids);
        
        // Auto-select the first recommendation on the map
        // Wait briefly for properties state to update
        setTimeout(() => {
          setProperties(currentProps => {
            const firstMatch = currentProps.find(p => data.matching_ids.includes(p.id));
            if (firstMatch) {
              setSelectedProperty(firstMatch);
            }
            return currentProps;
          });
        }, 100);
      }
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, { 
        sender: 'agent', 
        text: 'Maaf, saya mengalami kegagalan teknis saat menghubungkan ke server agen. Pastikan backend server Anda aktif.'
      }]);
    } finally {
      setLoading(false);
    }
  };

  // Helper to parse basic markdown inside speech bubbles
  const renderMessageContent = (text) => {
    if (!text) return null;
    
    // Split into paragraphs/bullets
    const lines = text.split('\n');
    return lines.map((line, idx) => {
      let trimmed = line.trim();
      
      // Headers: ### Text
      if (trimmed.startsWith('###')) {
        return <h3 key={idx}>{trimmed.replace('###', '').trim()}</h3>;
      }
      
      // Bullet lists: * Text or - Text
      if (trimmed.startsWith('*') || trimmed.startsWith('-')) {
        const itemText = trimmed.substring(1).trim();
        return (
          <ul key={idx}>
            <li>{formatBoldText(itemText)}</li>
          </ul>
        );
      }

      return <p key={idx}>{formatBoldText(line)}</p>;
    });
  };

  const formatBoldText = (text) => {
    const parts = text.split(/\*\*([^*]+)\*\*/g);
    return parts.map((part, index) => {
      return index % 2 === 1 ? <strong key={index}>{part}</strong> : part;
    });
  };

  return (
    <div className="app-container">
      
      {/* 1. SIDEBAR - CHAT ASSISTANT */}
      <div className="sidebar-panel">
        <div className="sidebar-header">
          <Compass className="transit-color" size={24} />
          <div>
            <h1>99.co Intelligence Agent</h1>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Neighborhood Analytics & Scorer</div>
          </div>
        </div>

        {/* Message Logs */}
        <div className="chat-message-list">
          {messages.map((msg, idx) => (
            <div key={idx} className={`message-bubble ${msg.sender}`}>
              {renderMessageContent(msg.text)}
              
              {/* If agent message contains matching properties, show interactive focus badges */}
              {msg.sender === 'agent' && msg.matchingIds && msg.matchingIds.length > 0 && (
                <div style={{ marginTop: '12px', borderTop: '1px solid var(--border-color)', paddingTop: '10px' }}>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '6px', fontWeight: '500' }}>🏡 Rekomendasi Terkait:</div>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                    {msg.matchingIds.map(id => {
                      const prop = properties.find(p => p.id === id);
                      return prop ? (
                        <div 
                          key={id} 
                          className="recommended-property-link"
                          onClick={() => setSelectedProperty(prop)}
                        >
                          <Home size={10} />
                          {prop.price_formatted} - {prop.location.split(',')[0]}
                        </div>
                      ) : null;
                    })}
                  </div>
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div className="message-bubble agent">
              <div className="typing-dots">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          )}
          <div ref={messageEndRef} />
        </div>

        {/* Chat Input Field */}
        <form onSubmit={handleSendMessage} className="chat-input-area">
          <div className="chat-input-wrapper">
            <input 
              type="text" 
              className="chat-input-field" 
              placeholder="Tanyakan properti di area tertentu..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={loading}
            />
            <button type="submit" className="chat-send-btn" disabled={loading || !input.trim()}>
              <Send size={18} />
            </button>
          </div>
        </form>
      </div>

      {/* 2. MAP DISPLAY PANEL */}
      <div className="map-explorer-panel">
        
        {/* Leaflet Map mount */}
        <div className="map-container-wrapper">
          <div ref={mapContainerRef} className="map-element" />
        </div>

        {/* Property Scorecard Details Panel (Drawer Overlay) */}
        {selectedProperty && (
          <div className="details-drawer">
            <div className="drawer-header">
              <div className="drawer-title">{selectedProperty.title}</div>
              <button className="drawer-close-btn" onClick={() => setSelectedProperty(null)}>
                <X size={18} />
              </button>
            </div>

            <div className="drawer-content">
              {/* Cover Image */}
              {selectedProperty.image_url ? (
                <img 
                  src={selectedProperty.image_url} 
                  alt={selectedProperty.title} 
                  className="detail-image"
                  onError={(e) => { e.target.style.display = 'none'; }}
                />
              ) : (
                <div className="detail-image" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', backgroundColor: 'var(--bg-deep)' }}>
                  <Building size={32} style={{ color: 'var(--border-color)' }} />
                </div>
              )}

              {/* Price & Location */}
              <div className="price-tag">{selectedProperty.price_formatted}</div>
              <div className="location-text">
                <MapPin size={14} className="transit-color" />
                {selectedProperty.location}
              </div>

              {/* Specifications */}
              <div className="specs-grid">
                <div className="spec-item">
                  <div className="spec-value">{selectedProperty.bedrooms || '-'}</div>
                  <div className="spec-label">Bedrooms</div>
                </div>
                <div className="spec-item">
                  <div className="spec-value">{selectedProperty.bathrooms || '-'}</div>
                  <div className="spec-label">Bathrooms</div>
                </div>
                <div className="spec-item">
                  <div className="spec-value">{selectedProperty.land_size_m2 ? `${selectedProperty.land_size_m2}m²` : '-'}</div>
                  <div className="spec-label">Land Size</div>
                </div>
              </div>

              {/* Subspecs */}
              <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', display: 'flex', flexDirection: 'column', gap: '6px', marginBottom: '20px' }}>
                <div>🔑 Sertifikat: <strong>{selectedProperty.certificate || 'Tidak Disebutkan'}</strong></div>
                {selectedProperty.electricity_watts && <div>⚡ Listrik: <strong>{selectedProperty.electricity_watts} Watt</strong></div>}
                {selectedProperty.furnishing && <div>🛋️ Furnitur: <strong>{selectedProperty.furnishing}</strong></div>}
                {selectedProperty.agent_name && <div>👤 Agen: <strong>{selectedProperty.agent_name} {selectedProperty.agency_name ? `(${selectedProperty.agency_name})` : ''}</strong></div>}
                <div style={{ marginTop: '8px' }}>
                  <a 
                    href={selectedProperty.url} 
                    target="_blank" 
                    rel="noreferrer"
                    style={{ color: 'var(--accent-blue)', display: 'inline-flex', alignItems: 'center', gap: '4px', textDecoration: 'none' }}
                  >
                    Buka Halaman Utama 99.co <ExternalLink size={12} />
                  </a>
                </div>
              </div>

              {/* Scorecard Segment */}
              {selectedProperty.scores && (
                <div className="scorecard-section">
                  <h3>
                    <Activity size={16} className="transit-color" />
                    Analisis Lingkungan Sekitar
                  </h3>

                  {/* Overall score */}
                  <div className="overall-score-wrapper">
                    <div className="overall-circle">
                      {selectedProperty.scores.overall_score.toFixed(1)}
                    </div>
                    <div className="overall-text">
                      <h4>Rata-rata Kualitas Lokasi</h4>
                      <p>Skor teragregasi dari aksesitas publik & keselamatan.</p>
                    </div>
                  </div>

                  {/* Sub-scores */}
                  <div className="metrics-list">
                    
                    {/* 0. Legal */}
                    {selectedProperty.scores.legal_score !== undefined && (
                      <div className="metric-row">
                        <div className="metric-label-row">
                          <span className="metric-label">Legalitas & Sertifikat</span>
                          <span className="metric-val legal-color">{(selectedProperty.scores.legal_score || 5).toFixed(1)}/10</span>
                        </div>
                        <div className="metric-bar-outer">
                          <div className="metric-bar-inner legal-bar" style={{ width: `${(selectedProperty.scores.legal_score || 5) * 10}%` }} />
                        </div>
                      </div>
                    )}

                    {/* 1. Transit */}
                    <div className="metric-row">
                      <div className="metric-label-row">
                        <span className="metric-label">Akses Transportasi</span>
                        <span className="metric-val transit-color">{selectedProperty.scores.transit_score.toFixed(1)}/10</span>
                      </div>
                      <div className="metric-bar-outer">
                        <div className="metric-bar-inner transit-bar" style={{ width: `${selectedProperty.scores.transit_score * 10}%` }} />
                      </div>
                    </div>

                    {/* 2. Health */}
                    <div className="metric-row">
                      <div className="metric-label-row">
                        <span className="metric-label">Layanan Kesehatan</span>
                        <span className="metric-val health-color">{selectedProperty.scores.health_score.toFixed(1)}/10</span>
                      </div>
                      <div className="metric-bar-outer">
                        <div className="metric-bar-inner health-bar" style={{ width: `${selectedProperty.scores.health_score * 10}%` }} />
                      </div>
                    </div>

                    {/* 3. Education */}
                    <div className="metric-row">
                      <div className="metric-label-row">
                        <span className="metric-label">Fasilitas Pendidikan</span>
                        <span className="metric-val edu-color">{selectedProperty.scores.education_score.toFixed(1)}/10</span>
                      </div>
                      <div className="metric-bar-outer">
                        <div className="metric-bar-inner edu-bar" style={{ width: `${selectedProperty.scores.education_score * 10}%` }} />
                      </div>
                    </div>

                    {/* 4. Shopping */}
                    <div className="metric-row">
                      <div className="metric-label-row">
                        <span className="metric-label">Pusat Belanja & Pasar</span>
                        <span className="metric-val shopping-color">{selectedProperty.scores.shopping_score.toFixed(1)}/10</span>
                      </div>
                      <div className="metric-bar-outer">
                        <div className="metric-bar-inner shopping-bar" style={{ width: `${selectedProperty.scores.shopping_score * 10}%` }} />
                      </div>
                    </div>

                  </div>

                  {/* Legal Due Diligence Card */}
                  <div className="legal-card">
                    <div className="legal-header">
                      <span className="legal-title">
                        <ShieldCheck size={16} className="legal-color" />
                        Due Diligence Legalitas
                      </span>
                      <span className="legal-score-badge">
                        {(selectedProperty.scores.legal_score || 5).toFixed(1)}/10
                      </span>
                    </div>

                    {/* Certificate Badges */}
                    <div className="cert-badge-row">
                      {/* Certificate Type Badge */}
                      {(() => {
                        const cert = (selectedProperty.scores.certificate_type || selectedProperty.certificate || '').toUpperCase();
                        if (cert.includes('SHM')) return <span className="cert-badge badge-shm">📜 SHM (Hak Milik)</span>;
                        if (cert.includes('HGB')) return <span className="cert-badge badge-hgb">🏢 HGB (Hak Guna Bangunan)</span>;
                        if (cert.includes('STRATA')) return <span className="cert-badge badge-hgb">🏢 Strata Title</span>;
                        if (cert.includes('AJB') || cert.includes('GIRIK')) return <span className="cert-badge badge-warning">⚠️ {cert || 'AJB / Girik'}</span>;
                        return <span className="cert-badge badge-warning">📜 {cert || 'Perlu Konfirmasi'}</span>;
                      })()}

                      {/* IMB/PBG Badge */}
                      {selectedProperty.scores.imb_pbg_verified ? (
                        <span className="cert-badge badge-shm">✓ IMB / PBG Verified</span>
                      ) : (
                        <span className="cert-badge badge-warning">⚠ IMB Belum Tercantum</span>
                      )}
                    </div>

                    {/* Legal Verdict */}
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: '1.4' }}>
                      {selectedProperty.scores.legal_verdict || 'Analisis legalitas selesai.'}
                    </div>

                    {/* Red Flags Alert */}
                    {selectedProperty.scores.legal_risk_flags && selectedProperty.scores.legal_risk_flags.length > 0 && (
                      <div className="legal-flags-box">
                        <div className="legal-flags-title">
                          <AlertTriangle size={14} />
                          Catatan Perhatian Legal:
                        </div>
                        <ul style={{ paddingLeft: '16px', margin: 0, fontSize: '0.78rem', color: '#f87171' }}>
                          {selectedProperty.scores.legal_risk_flags.map((flag, idx) => (
                            <li key={idx}>{flag}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>

                  {/* Flood card */}
                  <div className="flood-card">
                    <div className="flood-header">
                      <span className="flood-title">Keselamatan & Bebas Banjir</span>
                      <span className="flood-score-badge">{selectedProperty.scores.flood_score.toFixed(1)}/10</span>
                    </div>
                    <div className="flood-confidence">Skor Keamanan (Keyakinan: {selectedProperty.scores.flood_confidence})</div>
                    
                    {/* Custom risk list if present */}
                    {selectedProperty.description && (
                      <ul className="flood-factors-list">
                        {selectedProperty.scores.flood_score >= 7.5 ? (
                          <li className="flood-factor-item">
                            <span className="flood-factor-bullet" style={{ color: 'var(--accent-green)' }}>✓</span>
                            Lingkungan aman dari luapan air sungai/drainase lokal.
                          </li>
                        ) : (
                          <li className="flood-factor-item">
                            <span className="flood-factor-bullet">⚠</span>
                            Waspada area dataran rendah atau daerah rawan genangan banjir.
                          </li>
                        )}
                        {/* Check if waterways exist nearby */}
                        {selectedProperty.scores.flood_score < 8.0 && (
                          <li className="flood-factor-item">
                            <span className="flood-factor-bullet">⚠</span>
                            Membutuhkan verifikasi kontur tanah langsung di lapangan.
                          </li>
                        )}
                      </ul>
                    )}
                  </div>

                  {/* Verdict text */}
                  <div className="verdict-box">
                    <div className="verdict-title">Kesimpulan Analisis Agen</div>
                    <div className="verdict-text">{selectedProperty.scores.verdict}</div>
                  </div>

                </div>
              )}

            </div>
          </div>
        )}

      </div>
    </div>
  );
}
