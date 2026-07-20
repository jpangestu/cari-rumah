import React from "react";
import { Home, Shield, Droplets, MapPin } from "lucide-react";

const prompts = [
  {
    icon: MapPin,
    text: "Cari rumah di Depok dekat stasiun di bawah 2 Miliar",
  },
  {
    icon: Droplets,
    text: "Rumah bebas banjir di Bogor dengan sertifikat SHM",
  },
  {
    icon: Shield,
    text: "Properti dengan sertifikat SHM dan IMB lengkap",
  },
  {
    icon: Home,
    text: "Rumah 3 kamar dekat sekolah dan rumah sakit di JakSel",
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
