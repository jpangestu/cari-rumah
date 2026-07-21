import { useState, useCallback } from 'react';

export function useChat() {
  const [messages, setMessages] = useState([
    {
      sender: 'agent',
      text: 'Halo! Saya adalah Asisten Lingkungan & Properti Anda. Tuliskan kriteria rumah yang Anda cari (misal: "Cari rumah di Bogor dekat stasiun di bawah 2 Miliar" atau "Cari rumah bebas banjir di Depok dekat sekolah"), dan saya akan mencarikannya untuk Anda!'
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const sendMessage = useCallback(async (userQuery, onSuccess) => {
    if (!userQuery.trim() || loading) return;

    setMessages(prev => [...prev, { sender: 'user', text: userQuery }]);
    setLoading(true);

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userQuery })
      });
      const data = await res.json();

      setMessages(prev => [...prev, { 
        sender: 'agent', 
        text: data.response_text,
        matchingIds: data.matching_ids,
        recommendedIds: data.recommended_ids
      }]);

      if (onSuccess) onSuccess(data);
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, { 
        sender: 'agent', 
        text: 'Maaf, saya mengalami kegagalan teknis saat menghubungkan ke server agen. Pastikan backend server Anda aktif.'
      }]);
    } finally {
      setLoading(false);
    }
  }, [loading]);

  const clearMessages = useCallback(() => {
    setMessages([
      {
        sender: 'agent',
        text: 'Halo! Saya adalah Asisten Lingkungan & Properti Anda. Tuliskan kriteria rumah yang Anda cari (misal: "Cari rumah di Bogor dekat stasiun di bawah 2 Miliar" atau "Cari rumah bebas banjir di Depok dekat sekolah"), dan saya akan mencarikannya untuk Anda!'
      }
    ]);
    setInput('');
  }, []);

  return {
    messages,
    input,
    setInput,
    loading,
    sendMessage,
    clearMessages
  };
}
