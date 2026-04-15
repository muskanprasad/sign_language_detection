import './globals.css';

export const metadata = {
  title: 'SignSpeak — Real-time Sign Language Detection',
  description: 'ISL & ASL gesture recognition powered by deep learning',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}