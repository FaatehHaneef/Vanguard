import type { Metadata } from "next";
import { Atkinson_Hyperlegible, Pixelify_Sans } from "next/font/google";
import localFont from "next/font/local";
import "./globals.css";

// Atkinson Hyperlegible was designed for readers with low vision.
const body = Atkinson_Hyperlegible({
  variable: "--font-body",
  subsets: ["latin"],
  weight: ["400", "700"],
});

const pixel = Pixelify_Sans({
  variable: "--font-pixel",
  subsets: ["latin"],
  weight: ["400", "700"],
});

// Pixelify Sans's 2, 5 and 8 read as Z, S and B, so numbers use Jersey 10 (SIL OFL 1.1,
// app/fonts/Jersey10-OFL.txt): its digits and % only, ahead of Pixelify in every stack.
const digits = localFont({
  src: "./fonts/Jersey10-Regular.ttf",
  variable: "--font-digits",
  display: "swap",
  adjustFontFallback: false,
  fallback: [],
  declarations: [
    { prop: "unicode-range", value: "U+0025, U+0030-0039" },
    { prop: "size-adjust", value: "130%" }, // Jersey 10 is compact: match Pixelify's height
  ],
});

export const metadata: Metadata = {
  title: "Vanguard",
  description:
    "Send simulated users with real limits through a website, and audit whether they stayed within them.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${body.variable} ${pixel.variable} ${digits.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col bg-night text-parchment">
        <a
          href="#main"
          className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:rounded focus:bg-amber focus:px-4 focus:py-2 focus:text-indigo"
        >
          Skip to content
        </a>
        {children}
      </body>
    </html>
  );
}
