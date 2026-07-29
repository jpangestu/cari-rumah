import React from "react";
import { Home, Shield, Droplets, MapPin } from "lucide-react";

const prompts = [
  {
    icon: MapPin,
    text: "Cari rumah di Jakarta Selatan dekat stasiun di bawah 2 Miliar",
  },
  {
    icon: Droplets,
    text: "Rumah bebas banjir di Jakarta Utara dengan sertifikat sertifikat SHM dan IMB",
  },
  {
    icon: Shield,
    text: "Carikan rumah di JakTim dengan luas tanah minimal 120m2",
  },
  {
    icon: Home,
    text: "Rumah 3 kamar dekat sekolah di Jakarta Barat di bawah 5 Miliar",
  },
];

export default function SuggestedPrompts({ onSelectPrompt }) {
  return (
    <div className="suggested-prompts">
      <div className="suggested-prompts-label">Contoh pencarian:</div>
      <div className="suggested-prompts-grid">
        {prompts.map((prompt, index) => {
          const Icon = prompt.icon;
          return (
            <button
              key={index}
              className="suggested-prompt-card"
              onClick={() => onSelectPrompt(prompt.text)}
            >
              <Icon size={20} className="prompt-icon" />
              <span className="prompt-text">{prompt.text}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
