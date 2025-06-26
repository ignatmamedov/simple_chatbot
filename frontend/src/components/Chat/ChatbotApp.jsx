import React, { useState, useEffect } from 'react';
import Button from '@/components/ui/Button.jsx';
import Input from '@/components/ui/Input.jsx';
import { LoaderCircle, Trash2 } from 'lucide-react';

const API_BASE = import.meta.env.VITE_API_BASE

export default function ChatbotApp() {
  const [messages, setMessages] = useState(() => {
    try {
      const saved = localStorage.getItem('chatbot_messages');
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  });

  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [token, setToken] = useState(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const existing = localStorage.getItem('chatbot_token');
    if (existing) {
      setToken(existing);
      setAuthLoading(false);
      return;
    }

    (async () => {
      try {
        const res = await fetch(`${API_BASE}/auth/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({}),
        });
        const data = await res.json();
        const t = data?.token || data?.access || data?.key;
        if (t) {
          localStorage.setItem('chatbot_token', t);
          setToken(t);
        } else {
          console.error('No token returned from /auth/');
        }
      } catch (err) {
        console.error('Auth error', err);
      } finally {
        setAuthLoading(false);
      }
    })();
  }, []);

  useEffect(() => {
    localStorage.setItem('chatbot_messages', JSON.stringify(messages));
  }, [messages]);

  const sendQuery = async () => {
    if (!input.trim()) {
      setError('Please ask a question!');
      setTimeout(() => setError(''), 3000);
      return;
    }
    if (loading || !token) return;

    setMessages((prev) => [...prev, { role: 'user', content: input }]);
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/chat/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ question: input }),
      });
      const data = await res.json();
      setMessages((prev) => [
        ...prev,
        { role: 'bot', content: data?.answer ?? data?.message ?? '(no response)' },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: 'bot', content: '⚠️ Error contacting server.' },
      ]);
    } finally {
      setLoading(false);
      setInput('');
    }
  };

  const handleClear = async () => {
    if (!token) return;
    try {
      await fetch(`${API_BASE}/chat/clear`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
      });
    } finally {
      setMessages([]);
      localStorage.removeItem('chatbot_messages');
    }
  };

  if (authLoading) {
    return (
        <div className="min-h-screen flex items-center justify-center text-gray-500 gap-2">
          <LoaderCircle className="animate-spin w-5 h-5" /> Obtaining token…
        </div>
    );
  }

  return (
      <div className="min-h-screen bg-gray-50 flex flex-col items-center p-4">
        <h1 className="text-3xl font-bold mb-4">Sherpa Chatbot</h1>

        <div className="w-full max-w-xl flex flex-col gap-4 p-4 shadow-2xl rounded-2xl bg-white">
          {error && (
              <div className="bg-red-100 text-red-700 px-3 py-2 rounded-lg text-sm">
                {error}
              </div>
          )}

          <div className="flex flex-col gap-2 h-96 overflow-y-auto p-2 rounded-xl">
            {messages.map((m, i) => (
                <div
                    key={i}
                    className={
                        'max-w-sm md:max-w-md lg:max-w-lg p-2 rounded-xl text-sm ' +
                        (m.role === 'user'
                            ? 'bg-blue-100 self-end'
                            : 'bg-gray-200 self-start')
                    }
                >
                  {m.content}
                </div>
            ))}

            {loading && (
                <div className="flex items-center gap-2 text-gray-500 text-sm">
                  <LoaderCircle className="animate-spin w-4 h-4" /> Thinking…
                </div>
            )}
          </div>

          <div className="flex gap-2 w-full">
            <Input
                className="flex-grow"
                value={input}
                placeholder="Ask me anything…"
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && sendQuery()}
                disabled={loading}
            />
            <Button onClick={sendQuery} disabled={loading || !token}>
              Send
            </Button>
            <Button
                className="bg-gray-200 text-gray-800"
                onClick={handleClear}
                disabled={loading || !token}
            >
              <Trash2 className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </div>
  );
}
