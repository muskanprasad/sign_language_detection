export default function ConfidenceBar({ confidence }) {
  const pct     = Math.round(confidence * 100);
  const color   = pct >= 90 ? 'bg-green-500' : pct >= 75 ? 'bg-yellow-400' : 'bg-red-400';

  return (
    <div className="w-full">
      <div className="flex justify-between text-xs text-zinc-400 mb-1">
        <span>Confidence</span>
        <span>{pct}%</span>
      </div>
      <div className="w-full bg-zinc-800 rounded-full h-1.5">
        <div
          className={`${color} h-1.5 rounded-full transition-all duration-300`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}