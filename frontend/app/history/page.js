'use client';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { expressAPI } from '@/lib/api';

export default function History() {
  const router = useRouter();
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading]   = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) { router.push('/'); return; }
    expressAPI.get('/history')
      .then(({ data }) => setSessions(data))
      .catch(() => router.push('/'))
      .finally(() => setLoading(false));
  }, [router]);

  const fmt = (date) => new Date(date).toLocaleString('en-IN', {
    day: 'numeric', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit'
  });

  const duration = (start, end) => {
    if (!end) return 'Ongoing';
    const secs = Math.round((new Date(end) - new Date(start)) / 1000);
    return secs < 60 ? `${secs}s` : `${Math.round(secs/60)}m`;
  };

  return (
    <main className="min-h-screen bg-zinc-950 px-4 py-6">
      <div className="max-w-2xl mx-auto">

        <div className="flex items-center gap-4 mb-8">
          <button
            onClick={() => router.push('/dashboard')}
            className="text-zinc-500 hover:text-white transition-colors text-sm"
          >
            ← Back
          </button>
          <h1 className="font-semibold">Session History</h1>
        </div>

        {loading ? (
          <p className="text-zinc-500 text-sm text-center py-12">Loading...</p>
        ) : sessions.length === 0 ? (
          <p className="text-zinc-500 text-sm text-center py-12">No sessions yet. Start detecting!</p>
        ) : (
          <div className="flex flex-col gap-3">
            {sessions.map(session => (
              <div key={session._id} className="bg-zinc-900 border border-zinc-800 rounded-2xl p-5">
                <div className="flex items-start justify-between mb-3">
                  <div>
                    <p className="text-sm font-medium">{fmt(session.startedAt)}</p>
                    <p className="text-xs text-zinc-500 mt-0.5">
                      Duration: {duration(session.startedAt, session.endedAt)} · {session.totalSigns} signs
                    </p>
                  </div>
                  <span className={`text-xs px-2 py-1 rounded-full ${
                    session.endedAt
                      ? 'bg-zinc-800 text-zinc-400'
                      : 'bg-green-500/20 text-green-400'
                  }`}>
                    {session.endedAt ? 'Completed' : 'Live'}
                  </span>
                </div>

                {session.detectedWords?.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {session.detectedWords.map((word, i) => (
                      <span key={i} className="text-xs bg-zinc-800 text-green-400 px-2 py-1 rounded-md capitalize">
                        {word}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </main>
  );
}