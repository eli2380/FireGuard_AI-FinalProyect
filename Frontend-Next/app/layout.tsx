import type { Metadata, Viewport } from 'next';
import '@/styles/styles.css';
import '@/styles/themes.css';

export const metadata: Metadata = {
  title: 'FIREGUARD AI',
  description:
    'Beyond Earth. Within Evidence. — NASA Space Apps Challenge 2026 · Flame in Freefall',
};

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  viewportFit: 'cover',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="es">
      <head>
        <link rel="icon" href="/assets/nasa-logo-small.png" />
      </head>
      <body>
        {/* Hidden global SVG patterns */}
        <svg width="0" height="0" style={{ position: 'absolute' }} aria-hidden="true">
          <defs>
            <pattern
              id="hp"
              width="6"
              height="6"
              patternUnits="userSpaceOnUse"
              patternTransform="rotate(45)"
            >
              <rect width="6" height="6" fill="#0d1526" />
              <line x1="0" y1="0" x2="0" y2="6" stroke="#a0a9b7" strokeWidth="2" />
            </pattern>
          </defs>
        </svg>

        {children}
      </body>
    </html>
  );
}
