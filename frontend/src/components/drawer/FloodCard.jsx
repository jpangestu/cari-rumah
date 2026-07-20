import React from 'react';

export default function FloodCard({ scores }) {
  if (!scores) return null;
  const floodScore = typeof scores.flood_score === 'number' ? scores.flood_score : 8.0;
  const confidence = scores.flood_confidence || 'Tinggi';

  return (
    <div className="flood-card">
      <div className="flood-header">
        <span className="flood-title">Keselamatan & Bebas Banjir</span>
        <span className="flood-score-badge">{floodScore.toFixed(1)}/10</span>
      </div>
      <div className="flood-confidence">Skor Keamanan (Keyakinan: {confidence})</div>
      
      <ul className="flood-factors-list">
        {floodScore >= 7.5 ? (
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
        {floodScore < 8.0 && (
          <li className="flood-factor-item">
            <span className="flood-factor-bullet">⚠</span>
            Membutuhkan verifikasi kontur tanah langsung di lapangan.
          </li>
        )}
      </ul>
    </div>
  );
}
