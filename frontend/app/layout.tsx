import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "RamGrows Voice Front Desk",
  description: "Operator dashboard for RamGrows Tax voice front desk demo"
};

export default function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
