import React, { useState } from 'react';
import LeftMainWorkspace from './LeftMainWorkspace';
import CenterMap from './CenterMap';
import PropertyDetailPanel from '../right-panel/PropertyDetailPanel';

export default function ResultsLayout({
  properties = [],
  recommendedIds = [],
  messages = [],
  input = '',
  onInputChange,
  onSendMessage,
  loading = false,
  onReset,
  currentPage,
  totalPages,
  onPageChange,
  error
}) {
  const [selectedProperty, setSelectedProperty] = useState(null);

  const handlePropertyClick = (property) => {
    setSelectedProperty(property);
  };

  const handleCloseDetailPanel = () => {
    setSelectedProperty(null);
  };

  const selectedLocationLabel = selectedProperty && selectedProperty.location
    ? selectedProperty.location.split(',')[0]
    : null;

  return (
    <div className="results-layout-container">
      {/* Left 2/3 Workspace: 2-Column Property Grid & Floating AI Chat */}
      <div className="results-left-pane">
        <LeftMainWorkspace 
          properties={properties}
          recommendedIds={recommendedIds}
          selectedProperty={selectedProperty}
          onPropertyClick={handlePropertyClick}
          messages={messages}
          input={input}
          onInputChange={onInputChange}
          onSendMessage={onSendMessage}
          loading={loading}
          onReset={onReset}
          currentPage={currentPage}
          totalPages={totalPages}
          onPageChange={onPageChange}
          error={error}
        />
      </div>

      {/* Right 1/3 Stacked Section: Top 35% Mini-Map & Bottom 65% Details */}
      <div className="results-right-pane">
        <div className="right-top-map-section">
          <div className="mini-map-header">
            <span>🗺️ Peta Lokasi Jabodetabek</span>
            {selectedLocationLabel && (
              <span className="active-pin-badge">{selectedLocationLabel}</span>
            )}
          </div>
          <div className="mini-map-wrapper">
            <CenterMap 
              properties={properties}
              selectedProperty={selectedProperty}
              recommendedIds={recommendedIds}
              onMarkerClick={handlePropertyClick}
            />
          </div>
        </div>

        <div className="right-bottom-detail-section">
          <PropertyDetailPanel 
            property={selectedProperty}
            onClose={handleCloseDetailPanel}
          />
        </div>
      </div>
    </div>
  );
}
