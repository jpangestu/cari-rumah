import React from 'react';
import { Activity } from 'lucide-react';

export default function ScoreCard({ scores }) {
  if (!scores) return null;

  const safeNum = (val, defaultVal = 7.5) => (typeof val === 'number' && !isNaN(val) ? val : defaultVal);

  const overall = safeNum(scores.overall_score, 8.0);
  const legal = safeNum(scores.legal_score, 7.5);
  const transit = safeNum(scores.transit_score, 7.0);
  const health = safeNum(scores.health_score, 8.0);
  const edu = safeNum(scores.education_score, 7.5);
  const shopping = safeNum(scores.shopping_score, 7.5);

  return (
    <div className="scorecard-section">
      <h3>
        <Activity size={16} className="transit-color" />
        Analisis Lingkungan Sekitar
      </h3>

      <div className="overall-score-wrapper">
        <div className="overall-circle">
          {overall.toFixed(1)}
        </div>
        <div className="overall-text">
          <h4>Rata-rata Kualitas Lokasi</h4>
          <p>Skor teragregasi dari aksesitas publik & keselamatan.</p>
        </div>
      </div>

      <div className="metrics-list">
        <div className="metric-row">
          <div className="metric-label-row">
            <span className="metric-label">Legalitas & Sertifikat</span>
            <span className="metric-val legal-color">{legal.toFixed(1)}/10</span>
          </div>
          <div className="metric-bar-outer">
            <div className="metric-bar-inner legal-bar" style={{ width: `${legal * 10}%` }} />
          </div>
        </div>

        <div className="metric-row">
          <div className="metric-label-row">
            <span className="metric-label">Akses Transportasi</span>
            <span className="metric-val transit-color">{transit.toFixed(1)}/10</span>
          </div>
          <div className="metric-bar-outer">
            <div className="metric-bar-inner transit-bar" style={{ width: `${transit * 10}%` }} />
          </div>
        </div>

        <div className="metric-row">
          <div className="metric-label-row">
            <span className="metric-label">Layanan Kesehatan</span>
            <span className="metric-val health-color">{health.toFixed(1)}/10</span>
          </div>
          <div className="metric-bar-outer">
            <div className="metric-bar-inner health-bar" style={{ width: `${health * 10}%` }} />
          </div>
        </div>

        <div className="metric-row">
          <div className="metric-label-row">
            <span className="metric-label">Fasilitas Pendidikan</span>
            <span className="metric-val edu-color">{edu.toFixed(1)}/10</span>
          </div>
          <div className="metric-bar-outer">
            <div className="metric-bar-inner edu-bar" style={{ width: `${edu * 10}%` }} />
          </div>
        </div>

        <div className="metric-row">
          <div className="metric-label-row">
            <span className="metric-label">Pusat Belanja & Pasar</span>
            <span className="metric-val shopping-color">{shopping.toFixed(1)}/10</span>
          </div>
          <div className="metric-bar-outer">
            <div className="metric-bar-inner shopping-bar" style={{ width: `${shopping * 10}%` }} />
          </div>
        </div>
      </div>
    </div>
  );
}
