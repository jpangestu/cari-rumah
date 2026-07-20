import React from "react";
import { ShieldCheck, AlertTriangle } from "lucide-react";

export default function LegalCard({ scores, certificate }) {
  if (!scores) return null;
  const legalScore =
    typeof scores.legal_score === "number" ? scores.legal_score : 8.0;

  return (
    <div className="legal-card">
      <div className="legal-header">
        <span className="legal-title">
          <ShieldCheck size={16} className="legal-color" />
          Legalitas
        </span>
        <span className="legal-score-badge">{legalScore.toFixed(1)}/10</span>
      </div>

      <div className="cert-badge-row">
        {(() => {
          const cert = (
            scores.certificate_type ||
            certificate ||
            ""
          ).toUpperCase();
          if (cert.includes("SHM"))
            return (
              <span className="cert-badge badge-shm">📜 SHM (Hak Milik)</span>
            );
          if (cert.includes("HGB"))
            return (
              <span className="cert-badge badge-hgb">
                🏢 HGB (Hak Guna Bangunan)
              </span>
            );
          if (cert.includes("STRATA"))
            return (
              <span className="cert-badge badge-hgb">🏢 Strata Title</span>
            );
          if (cert.includes("AJB") || cert.includes("GIRIK"))
            return (
              <span className="cert-badge badge-warning">
                ⚠️ {cert || "AJB / Girik"}
              </span>
            );
          return (
            <span className="cert-badge badge-warning">
              📜 {cert || "Perlu Konfirmasi"}
            </span>
          );
        })()}

        {scores.imb_pbg_verified ? (
          <span className="cert-badge badge-shm">✓ IMB / PBG Verified</span>
        ) : (
          <span className="cert-badge badge-warning">
            ⚠ IMB Belum Tercantum
          </span>
        )}
      </div>

      <div
        style={{
          fontSize: "0.8rem",
          color: "var(--text-muted)",
          lineHeight: "1.4",
        }}
      >
        {scores.legal_verdict || "Analisis legalitas selesai."}
      </div>

      {scores.legal_risk_flags && scores.legal_risk_flags.length > 0 && (
        <div className="legal-flags-box">
          <div className="legal-flags-title">
            <AlertTriangle size={14} />
            Catatan Perhatian Legal:
          </div>
          <ul
            style={{
              paddingLeft: "16px",
              margin: 0,
              fontSize: "0.78rem",
              color: "#f87171",
            }}
          >
            {scores.legal_risk_flags.map((flag, idx) => (
              <li key={idx}>{flag}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
