'use client';
import { useState, useEffect, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { expressAPI } from '@/lib/api';
import WebcamFeed from '@/components/Webcam';

export default function Dashboard() {
  const router = useRouter();
  const [user, setUser]               = useState(null);
  const [sessionId, setSessionId]     = useState(null);
  const [sentence, setSentence]       = useState([]);
  const [sessionActive, setSessionActive] = useState(false);

  useEffect(() => {
    const stored = localStorage.getItem('user');
    if (!stored) { router.push('/'); return; }
    setUser(JSON.parse(stored));
  }, [router]);

  const startSession = async () => {
    try {
      const { data } = await expressAPI.post('/sessions/start');
      setSessionId(data._id);
      setSessionActive(true);
      setSentence([]);
    } catch {
      console.error('Failed to start session');
    }
  };

  const endSession = async () => {
    if (!sessionId) return;
    try {
      await expressAPI.patch(`/sessions/${sessionId}/end`);
      setSessionId(null);
      setSessionActive(false);
    } catch {
      console.error('Failed to end session');
    }
  };

  const onWordDetected = useCallback(async (word) => {
    setSentence(prev => [...prev, word]);
    if (sessionId) {
      try {
        await expressAPI.patch(`/sessions/${sessionId}/word`, { word });
      } catch {
        console.error('Failed to save word');
      }
    }
  }, [sessionId]);

  const clearSentence = () => setSentence([]);

  const logout = () => {
    localStorage.clear();
    router.push('/');
  };

  return (
    <main className="min-h-screen bg-zinc-950 px-4 py-6">
      <div className="max-w-4xl mx-auto">

        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-green-500 flex items-center justify-center text-black font-bold text-sm">
              S
            </div>
            <span className="font-semibold">SignSpeak</span>
          </div>
          <div className="flex items-center gap-3">
            <span className="text-zinc-500 text-sm">{user?.name}</span>
            <button
              onClick={() => router.push('/history')}
              className="text-xs text-zinc-400 hover:text-white border border-zinc-700 px-3 py-1.5 rounded-lg transition-colors"
            >
              History
            </button>
            <button
              onClick={logout}
              className="text-xs text-zinc-400 hover:text-red-400 transition-colors"
            >
              Logout
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

          {/* Left — Webcam */}
          <div>
            <WebcamFeed
              sessionId={sessionId}
              onWordDetected={onWordDetected}
            />
          </div>

          {/* Right — Session + Sentence */}
          <div className="flex flex-col gap-4">

            {/* Session control */}
            <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-5">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <p className="font-medium text-sm">Session</p>
                  <p className="text-zinc-500 text-xs mt-0.5">
                    {sessionActive ? 'Recording signs...' : 'Start a session to save your signs'}
                  </p>
                </div>
                <div className={`w-2.5 h-2.5 rounded-full ${sessionActive ? 'bg-green-500 animate-pulse' : 'bg-zinc-700'}`} />
              </div>
              <button
                onClick={sessionActive ? endSession : startSession}
                className={`w-full py-2.5 rounded-xl text-sm font-medium transition-all ${
                  sessionActive
                    ? 'bg-zinc-800 hover:bg-zinc-700 text-zinc-300'
                    : 'bg-green-500/20 border border-green-500/40 text-green-400 hover:bg-green-500/30'
                }`}
              >
                {sessionActive ? 'End Session' : 'Start Session'}
              </button>
            </div>

            {/* Sentence builder */}
            <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-5 flex-1">
              <div className="flex items-center justify-between mb-4">
                <p className="font-medium text-sm">Sentence</p>
                {sentence.length > 0 && (
                  <button
                    onClick={clearSentence}
                    className="text-xs text-zinc-500 hover:text-white transition-colors"
                  >
                    Clear
                  </button>
                )}
              </div>

              <div className="min-h-24 flex flex-wrap gap-2 content-start">
                {sentence.length === 0 ? (
                  <p className="text-zinc-600 text-sm">Detected words will appear here...</p>
                ) : (
                  sentence.map((word, i) => (
                    <span
                      key={i}
                      className="bg-zinc-800 border border-zinc-700 text-green-400 text-sm px-3 py-1.5 rounded-lg capitalize"
                    >
                      {word}
                    </span>
                  ))
                )}
              </div>

              {/* Speak full sentence */}
              {sentence.length > 1 && (
                <button
                  onClick={() => {
                    const utterance = new SpeechSynthesisUtterance(sentence.join(' '));
                    utterance.rate = 0.85;
                    window.speechSynthesis.speak(utterance);
                  }}
                  className="mt-4 w-full py-2 rounded-xl text-xs font-medium bg-zinc-800 hover:bg-zinc-700 text-zinc-300 transition-colors"
                >
                  Speak full sentence
                </button>
              )}
            </div>

            {/* Signs reference */}
            <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-5">
              <p className="font-medium text-sm mb-3">Detectable signs</p>
              <div className="flex flex-wrap gap-1.5">
                {["hello","thank you","yes","no","please","sorry","help","water",
                  "food","good","bad","more","stop","go","name","i love you",
                  "fine","eat","drink","where"].map(sign => (
                  <span key={sign} className="text-xs text-zinc-500 bg-zinc-800 px-2 py-1 rounded-md capitalize">
                    {sign}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}