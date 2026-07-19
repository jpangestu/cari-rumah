import React from 'react';

export default function DrawerHandle({ dragHandlers }) {
  return (
    <div 
      className="drawer-handle" 
      {...dragHandlers}
    >
      <div className="drawer-handle-bar"></div>
    </div>
  );
}
