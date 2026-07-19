import React from 'react';
import { Activity } from 'lucide-react';

export default function ScoreCard({ scores }) {
  if (!scores) return null;

  return (
    <div className="scorecard-section">
      <h3>
        <Activity size={16} className="transit-color" />
        Analisis Lingkungan Sekitar
      </h3>

      <div className="overall-score-wrapper">
        <div className="overall-circle">
          {scores.overall_score.toFixed(1)}
        </div>
        <div className="overall-text">
          <h4>Rata-rata Kualitas Lokasi</h4>
          <p>Skor teragregasi dari aksesitas publik & keselamatan.</p>
        </div>
      </div>

      <div className="metrics-list">
        {scores.legal_score !== undefined && (
          <div className="metric-row">
            <div className="metric-label-row">
              <span className="metric-label">Legalitas & Sertifikat</span>
              <span className="metric-val legal-color">{(scores.legal_score || 5).toFixed(1)}/10</span>
            </div>
            <div className="metric-bar-outer">
              <div className="metric-bar-inner legal-bar" style={{ width: `${(scores.legal_score || 5) * 10}%` }} />
            </div>
          </div>
        )}

        <div className="metric-row">
          <div className="metric-label-row">
            <span className="metric-label">Akses Transportasi</span>
            <span className="metric-val transit-color">{scores.transit_score.toFixed(1)}/10</span>
          </div>
          <div className="metric-bar-outer">
            <div className="metric-bar-inner transit-bar" style={{ width: `${scores.transit_score * 10}%` }} />
          </div>
        </div>

        <div className="metric-row">
          <div className="metric-label-row">
            <span className="metric-label">Layanan Kesehatan</span>
            <span className="metric-val health-color">{scores.health_score.toFixed(1)}/10</span>
          </div>
          <div className="metric-bar-outer">
            <div className="metric-bar-inner health-bar" style={{ width: `${scores.health_score * 10}%` }} />
          </div>
        </div>

        <div className="metric-row">
          <div className="metric-label-row">
            <span className="metric-label">Fasilitas Pendidikan</span>
            <span className="metric-val edu-color">{scores.education_score.toFixed(1)}/10</span>
          </div>
          <div className="metric-bar-outer">
            <div className="metric-bar-inner edu-bar" style={{ width: `${scores.education_score * 10}%` }} />
          </div>
        </div>

        <div className="metric-row">
          <div className="metric-label-row">
            <span className="metric-label">Pusat Belanja & Pasar</span>
            <span className="metric-val shopping-color">{scores.shopping_score.toFixed(1)}/10</span>
          </div>
          <div className="metric-bar-outer">
            <div className="metric-bar-inner shopping-bar" style={{ width: `${scores.shopping_score * 10}%` }} />
          </div>
        </div>
      </div>
    </div>
  );
}
