import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({
  subsets: ['latin', 'cyrillic'],
  display: 'swap',
  variable: '--font-inter',
});

export const metadata: Metadata = {
  title: {
    default: 'DASHKA SIGN EASY',
    template: '%s | DASHKA SIGN',
  },
  description: 'Modern e-signing platform with PAdES support. Sign documents digitally with clean signatures, no metadata.',
  keywords: ['e-signature', 'digital signature', 'PAdES', 'PDF signing', 'document signing'],
  authors: [{ name: 'DASHKA SIGN Team' }],
  openGraph: {
    type: 'website',
    locale: 'en_US',
    url: 'https://dashkasign.eu',
    siteName: 'DASHKA SIGN EASY',
    title: 'DASHKA SIGN EASY - Modern E-Signing Platform',
    description: 'Sign documents digitally with clean signatures. No visible metadata, fully EU compliant.',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'DASHKA SIGN EASY',
    description: 'Modern e-signing platform with PAdES support.',
  },
  robots: {
    index: true,
    follow: true,
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={inter.variable}>
      <body className="min-h-screen bg-gray-50 font-sans antialiased">
        {children}
      </body>
    </html>
  );
}
