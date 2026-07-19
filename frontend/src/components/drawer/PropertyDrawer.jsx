import React from 'react';
import { X } from 'lucide-react';
import { useBottomSheet } from '../../hooks/useBottomSheet';
import DrawerHandle from './DrawerHandle';
import PropertyHeader from './PropertyHeader';
import PropertySpecs from './PropertySpecs';
import ScoreCard from './ScoreCard';
import LegalCard from './LegalCard';
import FloodCard from './FloodCard';

export default function PropertyDrawer({ property, onClose }) {
  const { isOpen, snapPoint, sheetRef, dragHandlers, SNAP_POINTS, open } = useBottomSheet();

  React.useEffect(() => {
    if (property) {
      // Open drawer when property is selected
      open();
    }
  }, [property, open]);

  if (!property) return null;

  return (
    <>
      {isOpen && snapPoint > SNAP_POINTS.HIDDEN && (
        <div className="sheet-backdrop" onClick={onClose}></div>
      )}
      
      <div 
        ref={sheetRef}
        className={`property-drawer ${isOpen ? 'open' : ''}`}
        style={{ height: `${snapPoint}vh` }}
      >
        <DrawerHandle dragHandlers={dragHandlers} />
        
        <button className="drawer-close-btn" onClick={onClose}>
          <X size={18} />
        </button>

        <div className="drawer-content">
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
    </>
  );
}
