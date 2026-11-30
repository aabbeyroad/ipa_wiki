import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "IPA WIKI | 인천항 지식검색",
  description: "인천항과 인천항만공사의 공개정보를 검색하고 출처와 함께 확인합니다.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="ko">
      <body>{children}</body>
    </html>
  );
}

