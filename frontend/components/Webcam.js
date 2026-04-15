'use client';
import { useRef, useEffect, useState, useCallback } from 'react';
import { mlAPI, expressAPI } from '@/lib/api';
import SignDisplay from './SignDisplay';
import ConfidenceBar from './ConfidenceBar';

export default function WebcamFeed({ sessionId, onWordDetected }) {
  const videoRef        = useRef(null);
  const canvasRef       = useRef(null);
  const intervalRef     = useRef(null);
  const lastLabelRef    = useRef('');

  const [label, setLabel]           = useState('');
  const [confidence, setConfidence] = useState(0);
  const [active, setActive]         = useState(false);
  const [error, setError]           = useState('');

  // Start webcam stream
  const startCamera = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480, facingMode: 'user' }
      });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await videoRef.current.play();
        setActive(true);
        setError('');
      }
    } catch {
      setError('Camera access denied. Please allow camera permissions.');
    }
  }, []);

  // Stop webcam stream
  const stopCamera = useCallback(() => {
    if (videoRef.current?.srcObject) {
      videoRef.current.srcObject.getTracks().forEach(t => t.stop());
      videoRef.current.srcObject = null;
    }
    clearInterval(intervalRef.current);
    setActive(false);
    setLabel('');
    setConfidence(0);
  }, []);

  // Capture frame → send to FastAPI → get prediction
  const predict = useCallback(async () => {
    if (!videoRef.current || !canvasRef.current) return;

    const video  = videoRef.current;
    const canvas = canvasRef.current;
    const ctx    = canvas.getContext('2d');

    canvas.width  = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);

    // Convert canvas to base64 JPEG (lower quality = faster transmission)
    const base64 = canvas.toDataURL('image/jpeg', 0.7).split(',')[1];

    try {
      const { data } = await mlAPI.post('/predict', { frame: base64 });

      if (data.ready && data.label) {
        setLabel(data.label);
        setConfidence(data.confidence);

        // Only save & speak if it's a new word (avoid repeating same sign)
        if (data.label !== lastLabelRef.current) {
          lastLabelRef.current = data.label;
          onWordDetected(data.label);

          // Text to speech
          if ('speechSynthesis' in window) {
            const utterance = new SpeechSynthesisUtterance(data.label);
            utterance.rate   = 0.9;
            utterance.volume = 1;
            window.speechSynthesis.speak(utterance);
          }
        }
      } else if (data.ready && !data.label) {
        // Model ran but confidence was below threshold
        setLabel('');
        setConfidence(data.confidence || 0);
      }
    } catch {
      // FastAPI might miss a frame occasionally — that's fine
    }
  }, [onWordDetected]);

  // Run prediction every 100ms when active
  useEffect(() => {
    if (active) {
      intervalRef.current = setInterval(predict, 100);
    }
    return () => clearInterval(intervalRef.current);
  }, [active, predict]);

  // Cleanup on unmount
  useEffect(() => {
    return () => stopCamera();
  }, [stopCamera]);

  return (
    <div className="flex flex-col gap-4">
      {/* Video feed */}
      <div className="relative rounded-2xl overflow-hidden bg-zinc-900 border border-zinc-800 aspect-video">
        <video
          ref={videoRef}
          className="w-full h-full object-cover scale-x-[-1]"
          muted
          playsInline
        />
        <canvas ref={canvasRef} className="hidden" />

        {/* Overlay when inactive */}
        {!active && (
          <div className="absolute inset-0 flex items-center justify-center bg-zinc-900/80">
            <p className="text-zinc-500 text-sm">Camera off</p>
          </div>
        )}

        {/* Live indicator */}
        {active && (
          <div className="absolute top-3 left-3 flex items-center gap-2 bg-black/60 px-3 py-1.5 rounded-full">
            <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
            <span className="text-xs text-white font-medium">Live</span>
          </div>
        )}
      </div>

      {/* Sign display */}
      <div className="bg-zinc-900 border border-zinc-800 rounded-2xl px-6 py-4">
        <SignDisplay label={label} confidence={confidence} />
        {label && <ConfidenceBar confidence={confidence} />}
      </div>

      {/* Controls */}
      {error && <p className="text-red-400 text-xs text-center">{error}</p>}
      <button
        onClick={active ? stopCamera : startCamera}
        className={`w-full py-3 rounded-xl font-semibold text-sm transition-all ${
          active
            ? 'bg-red-500/20 border border-red-500/40 text-red-400 hover:bg-red-500/30'
            : 'bg-green-500 text-black hover:bg-green-400'
        }`}
      >
        {active ? 'Stop Camera' : 'Start Camera'}
      </button>
    </div>
  );
}