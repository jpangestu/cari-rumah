import React, { useState } from 'react';
import LeftSidebar from '../sidebar/LeftSidebar';
import CenterMap from './CenterMap';
import PropertyDetailPanel from '../right-panel/PropertyDetailPanel';

export default function ResultsLayout({
  properties,
  recommendedIds,
  messages,
  input,
  onInputChange,
  onSendMessage,
  loading
}) {
  const [selectedProperty, setSelectedProperty] = useState(null);
  const [isRightPanelOpen, setIsRightPanelOpen] = useState(false);

  const handlePropertyClick = (property) => {
    setSelectedProperty(property);
    setIsRightPanelOpen(true);
  };

  const handleCloseRightPanel = () => {
    setIsRightPanelOpen(false);
    setTimeout(() => setSelectedProperty(null), 300); // Wait for animation
  };

  return (
    <div className="results-layout">
      <LeftSidebar 
        properties={properties}
        recommendedIds={recommendedIds}
        selectedProperty={selectedProperty}
        onPropertyClick={handlePropertyClick}
        messages={messages}
        input={input}
        onInputChange={onInputChange}
        onSendMessage={onSendMessage}
        loading={loading}
      />
      
      <CenterMap 
        properties={properties}
        selectedProperty={selectedProperty}
        recommendedIds={recommendedIds}
        onMarkerClick={handlePropertyClick}
      />
      
      <PropertyDetailPanel 
        property={selectedProperty}
        onClose={handleCloseRightPanel}
        isOpen={isRightPanelOpen}
      />
    </div>
  );
}
