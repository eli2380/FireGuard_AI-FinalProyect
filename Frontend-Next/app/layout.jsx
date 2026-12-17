import '@/styles/globals.css';
import { I18nProvider } from '@/context/I18nContext';
import { SettingsProvider } from '@/context/SettingsContext';
import { ToastProvider } from '@/context/ToastContext';
import { NavigationProvider } from '@/context/NavigationContext';
import AppShell from '@/components/layout/AppShell';

export const metadata = {
  title: 'FIREGUARD AI - NASA Space Apps',
  description: 'Interfaz científica para entender el comportamiento del fuego en microgravedad (NASA Space Apps Challenge 2026, Flame in Freefall)',
  icons: {
    icon: [
      { url: '/assets/nasa-logo.png', type: 'image/png' },
      { url: '/favicon.ico' },
    ],
    shortcut: '/assets/nasa-logo.png',
    apple: '/assets/nasa-logo.png',
  },
};

export const viewport = {
  width: 'device-width',
  initialScale: 1,
  viewportFit: 'cover',
};

export default function RootLayout({ children }) {
  return (
    <html lang="es">
      <head>
        <meta charSet="utf-8" />
        <link rel="icon" href="/assets/nasa-logo.png" type="image/png" />
        <link rel="shortcut icon" href="/assets/nasa-logo.png" type="image/png" />
        <link rel="apple-touch-icon" href="/assets/nasa-logo.png" />
      </head>
      <body>
        <I18nProvider>
          <SettingsProvider>
            <ToastProvider>
              <NavigationProvider>
                <AppShell>{children}</AppShell>
              </NavigationProvider>
            </ToastProvider>
          </SettingsProvider>
        </I18nProvider>
      </body>
    </html>
  );
}
