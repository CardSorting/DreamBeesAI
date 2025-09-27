import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "DreamBeesArt - Professional AI Image Generation Software",
  description: "Create stunning AI artwork with DreamBeesArt. Professional-grade Stable Diffusion models running locally on your device. 100% private, lightning fast, and completely free to start.",
  keywords: [
    "AI image generation",
    "Stable Diffusion",
    "AI art",
    "desktop application",
    "local AI",
    "privacy",
    "image creation",
    "artificial intelligence",
    "creative software",
    "digital art"
  ],
  authors: [{ name: "DreamBeesArt Team" }],
  creator: "DreamBeesArt",
  publisher: "DreamBeesArt",
  formatDetection: {
    email: false,
    address: false,
    telephone: false,
  },
  metadataBase: new URL("https://dreambeesart.com"),
  alternates: {
    canonical: "/",
  },
  openGraph: {
    title: "DreamBeesArt - Professional AI Image Generation Software",
    description: "Create stunning AI artwork with DreamBeesArt. Professional-grade Stable Diffusion models running locally on your device. 100% private, lightning fast, and completely free to start.",
    url: "https://dreambeesart.com",
    siteName: "DreamBeesArt",
    images: [
      {
        url: "/og-image.png",
        width: 1200,
        height: 630,
        alt: "DreamBeesArt - AI Image Generation Software",
      },
    ],
    locale: "en_US",
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: "DreamBeesArt - Professional AI Image Generation Software",
    description: "Create stunning AI artwork with DreamBeesArt. Professional-grade Stable Diffusion models running locally on your device. 100% private, lightning fast, and completely free to start.",
    images: ["/og-image.png"],
    creator: "@dreambeesart",
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-video-preview": -1,
      "max-image-preview": "large",
      "max-snippet": -1,
    },
  },
  verification: {
    google: "your-google-verification-code",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="scroll-smooth">
      <head>
        <link rel="icon" href="/favicon.ico" />
        <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png" />
        <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png" />
        <link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png" />
        <link rel="manifest" href="/site.webmanifest" />
        <meta name="theme-color" content="#3b82f6" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </head>
      <body className={`${inter.className} antialiased`}>
        {children}
      </body>
    </html>
  );
}