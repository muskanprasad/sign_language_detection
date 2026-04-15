export default function SignDisplay({ label, confidence }) {
  if (!label) return (
    <div className="text-center py-6">
      <p className="text-zinc-600 text-sm">Waiting for sign...</p>
    </div>
  );

  return (
    <div className="text-center py-4">
      <p className="text-xs text-zinc-500 uppercase tracking-widest mb-1">Detected</p>
      <p className="text-4xl font-bold text-green-400 capitalize">{label}</p>
    </div>
  );
}