import React, { useState, useEffect } from "react";
import PropertyList from "../properties/PropertyList";
import FloatingChatDrawer from "../chat/FloatingChatDrawer";
import { Home, Filter, Sparkles } from "lucide-react";

export default function LeftMainWorkspace({
  properties = [],
  recommendedIds = [],
  selectedProperty,
  onPropertyClick,
  messages = [],
  input = "",
  onInputChange,
  onSendMessage,
  loading = false,
  onReset,
}) {
  const [loadingText, setLoadingText] = useState(
    "Agen AI sedang menyisir ribuan listing properti...",
  );

  const loadingMessages = [
    "Agen AI sedang menyisir ribuan listing properti...",
    "Menganalisis risiko banjir dan legalitas surat...",
    "Menyaring kriteria spesifik Anda...",
    "Menyusun rekomendasi terbaik...",
  ];

  useEffect(() => {
    if (!loading) return;
    let i = 0;
    const interval = setInterval(() => {
      i = (i + 1) % loadingMessages.length;
      setLoadingText(loadingMessages[i]);
    }, 7000);
    return () => clearInterval(interval);
  }, [loading]);

  const scrollToRecommendation = () => {
    if (recommendedIds && recommendedIds.length > 0) {
      const element = document.getElementById(
        `property-card-${recommendedIds[0]}`,
      );
      if (element) {
        element.scrollIntoView({ behavior: "smooth", block: "center" });
      }
    }
  };

  return (
    <div className="left-main-workspace">
      {/* Workspace Header */}
      <div className="workspace-header">
        <div className="workspace-title-group">
          <div
            className="workspace-icon"
            onClick={onReset}
            style={{ cursor: "pointer" }}
            title="Kembali ke Beranda"
          >
            <Home size={20} />
          </div>
          <div>
            <h1 className="workspace-title">
              {loading ? "Memproses Permintaan..." : "Daftar Properti Pilihan"}
            </h1>
            <span
              className="workspace-subtitle"
              style={{
                color: loading ? "var(--accent-cyan)" : "inherit",
                transition: "color 0.3s",
              }}
            >
              {loading
                ? loadingText
                : `${properties.length} listing properti ditemukan`}
            </span>
          </div>
        </div>

        {!loading && recommendedIds.length > 0 && (
          <div
            className="workspace-recommendation-badge"
            onClick={scrollToRecommendation}
            style={{ cursor: "pointer" }}
            title="Lihat Rekomendasi"
          >
            <Sparkles size={14} />
            <span>{recommendedIds.length} Rekomendasi Agen AI</span>
          </div>
        )}
      </div>

      {/* 2-Column Property Cards Grid */}
      <div className="workspace-grid-scroll-area">
        <PropertyList
          properties={properties}
          recommendedIds={recommendedIds}
          selectedProperty={selectedProperty}
          onPropertyClick={onPropertyClick}
          loading={loading}
        />
      </div>

      {/* Collapsible Floating AI Chat Drawer */}
      <FloatingChatDrawer
        messages={messages}
        input={input}
        onInputChange={onInputChange}
        onSendMessage={onSendMessage}
        loading={loading}
        properties={properties}
        onPropertyClick={onPropertyClick}
      />
    </div>
  );
}
