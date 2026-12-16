import "@fontsource-variable/public-sans";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata = {
  title: "MairieTransparente",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="fr">
      <body>{children}</body>
    </html>
  );
}
