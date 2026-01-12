import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], weight: ['300', '400', '500', '600', '700'] });

export const metadata: Metadata = {
  title: "UHI Explorer | Satellite Urban Analysis",
  description: "Elite Urban Heat Island analysis platform powered by Google Earth Engine. LST, NDVI, NTL, and LULC processing for sustainable urban planning.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning className="dark">
      <body className={`${inter.className} selection:bg-purple-500/30 bg-[#050505] antialiased overflow-x-hidden`} suppressHydrationWarning>
        {/* Persistent Background Elements */}
        <div className="fixed inset-0 bg-[#050505] pointer-events-none -z-20" />
        <div className="fixed top-0 left-0 w-full h-[800px] bg-gradient-to-b from-purple-900/10 to-transparent pointer-events-none -z-10" />
        <div className="fixed -top-48 -left-48 w-[600px] h-[600px] bg-purple-600/5 blur-[160px] rounded-full pointer-events-none -z-10" />
        <div className="fixed -bottom-48 -right-48 w-[600px] h-[600px] bg-blue-600/5 blur-[160px] rounded-full pointer-events-none -z-10" />

        <div className="root-container">
          <main className="flex-1 w-full">
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}
