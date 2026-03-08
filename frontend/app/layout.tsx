import type { Metadata } from "next";
import { Inter, Libre_Baskerville, Noto_Serif_SC } from "next/font/google";
import "./globals.css";
import Header from "@/components/Header";

const inter = Inter({ 
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const legalFont = Libre_Baskerville({
  weight: ["400", "700"],
  subsets: ["latin"],
  variable: "--font-legal", // 定义一个 CSS 变量名
  display: "swap",
});

const notoserif = Noto_Serif_SC({
  weight: ["400", "700"],
  subsets: ["latin"],
  variable: "--font-noto",
  display: "swap",
});


export const metadata: Metadata = {
  title: "LegalOutlaw AI",
  description: "法律人专用的AI法律顾问 - 解放双手，提升效率，助力企业法务团队轻松应对合同审查、法律咨询等挑战！",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
  <html 
    lang="zh-CN" 
    className={`${inter.variable} ${legalFont.variable} ${notoserif.variable}`}
  >
    <head>
      {/* Next.js 会自动处理字体，这里不再需要手动添加 Google Fonts 的 link 标签 */}
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    </head>
    <body className="min-h-screen bg-[#0f172a] text-white antialiased overflow-x-hidden">
      <div className="relative">
        {/* 背景装饰元素：保持低调奢华，减少大面积杂色 */}
        <div className="fixed inset-0 bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-[#D0A144]/5 via-transparent to-transparent pointer-events-none"></div>
        <div className="fixed top-0 right-0 w-64 h-64 bg-[#D0A144]/5 rounded-full blur-[120px] pointer-events-none"></div>
        
        <div className="relative z-10">
          <Header />
          <main className="container mx-auto px-4 py-8 md:px-6 lg:px-8">
            {children}
          </main>
          
          <footer className="border-t border-white/5 mt-16 py-12">
            <div className="container mx-auto px-4 text-center">
              <p className="text-[#94a3b8] text-sm mb-3 tracking-wide">
                © 2026 LEGAL OUTLAW AI. ALL RIGHTS RESERVED.
              </p>
              <div className="flex items-center justify-center space-x-2">
                <span className="h-[1px] w-8 bg-[#D0A144]/30"></span>
                <p className="text-[10px] uppercase tracking-[0.2em] text-[#D0A144]/60">
                  Professional Legal Technology
                </p>
                <span className="h-[1px] w-8 bg-[#D0A144]/30"></span>
              </div>
              <p className="text-[10px] sm:text-[11px] text-gray-500 mt-6 tracking-[0.3em] opacity-70 transition-opacity hover:opacity-100 cursor-default">
                高 端 法 律 科 技 解 决 方 案 · 为 企 业 法 务 团 队 赋 能
              </p>
            </div>
          </footer>
        </div>
      </div>
    </body>
  </html>
)
}
