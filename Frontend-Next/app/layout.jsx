import '@/styles/globals.css';
import { I18nProvider } from '@/context/I18nContext';
import { SettingsProvider } from '@/context/SettingsContext';
import { ToastProvider } from '@/context/ToastContext';
import { NavigationProvider } from '@/context/NavigationContext';
import AppShell from '@/components/layout/AppShell';

export const metadata = {
  title: 'FIREGUARD AI',
  description: 'Interfaz científica para entender el comportamiento del fuego en microgravedad (NASA Space Apps Challenge 2026, Flame in Freefall)',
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
