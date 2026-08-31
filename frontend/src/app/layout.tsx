import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "RazorRecover AI | Autonomous Payment Recovery Agent Engine",
  description: "Autonomous Agentic AI Payment Recovery Platform built for Razorpay Test Mode & Enterprise Merchants.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="bg-[#0b0f19] text-slate-100 antialiased selection:bg-blue-500/30 selection:text-blue-200">
        {children}
      </body>
    </html>
  );
}
