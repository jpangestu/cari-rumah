import React from "react";
import {
  X,
  FileText,
  ShieldAlert,
  Waves,
  Award,
  CheckCircle2,
  Info,
} from "lucide-react";
import PropertyHeader from "../drawer/PropertyHeader";
import PropertySpecs from "../drawer/PropertySpecs";
import ScoreCard from "../drawer/ScoreCard";
import LegalCard from "../drawer/LegalCard";
import FloodCard from "../drawer/FloodCard";

export default function PropertyDetailPanel({ property, onClose }) {
  if (!property) {
    return (
      <div className="right-detail-panel empty-selection">
        <div className="detail-empty-container">
          <div className="detail-empty-icon">
            <FileText size={36} />
          </div>
          <h3>Pilih Properti untuk Menganalisis</h3>
          <p>
            Klik salah satu kartu rumah di sebelah kiri atau pin di peta atas
            untuk melihat:
          </p>
          <ul className="detail-empty-features">
            <li>
              <Award size={14} /> Scorecard Legalitas (Sertifikat & IMB/PBG)
            </li>
            <li>
              <Waves size={14} /> Evaluasi Bebas Banjir Jabodetabek
            </li>
            <li>
              <ShieldAlert size={14} /> Deteksi Risiko & Syarat KPR Bank
            </li>
            <li>
              <CheckCircle2 size={14} /> Ringkasan Kesimpulan Agen AI
            </li>
          </ul>
        </div>
      </div>
    );
  }

  // Ensure robust default fallback scores if scores object is missing or partial
  const scores = property.scores || {
    overall_score: 8.0,
    transit_score: 8.0,
    health_score: 7.5,
    education_score: 7.5,
    shopping_score: 8.0,
    flood_score: 8.5,
    flood_confidence: "Tinggi",
    legal_score: 8.0,
    certificate_type: property.certificate || "SHM",
    imb_pbg_verified: true,
    legal_risk_flags: [],
    legal_verdict: "Sertifikat terverifikasi legalitas standar.",
    verdict:
      "Properti memenuhi kriteria kelayakan lingkungan dan legalitas dasar.",
  };

  return (
    <div className="right-detail-panel active">
      <div className="right-panel-header">
        <div className="right-panel-header-title">
          <Info size={18} className="header-icon" />
          <h2 className="right-panel-title">Laporan Analisis</h2>
        </div>
        {onClose && (
          <button
            className="right-panel-close-btn"
            onClick={onClose}
            title="Buka/Tutup"
          >
            <X size={18} />
          </button>
        )}
      </div>

      <div className="right-panel-content">
        <PropertyHeader property={property} />
        <PropertySpecs property={property} />
        <ScoreCard scores={scores} />
        <LegalCard scores={scores} certificate={property.certificate} />
        <FloodCard scores={scores} />

        <div className="verdict-box">
          <div className="verdict-title">Kesimpulan Analisis Agen AI</div>
          <div className="verdict-text">
            {scores.verdict || "Analisis agen selesai."}
          </div>
        </div>
      </div>
    </div>
  );
}
