"use client";

import { useState } from "react";
import Link from "next/link";
import { Menu, X, FileText, Shield, Mail, BarChart3, Settings } from "lucide-react";

export default function Header() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const navItems = [
    { name: "合同审查", href: "/review", icon: FileText },
    { name: "风险报告", href: "/risk", icon: Shield },
    { name: "起草工具", href: "/draft", icon: FileText },
    { name: "邮件助手", href: "/email", icon: Mail },
    { name: "数据看板", href: "/dashboard", icon: BarChart3 },
  ];

  return (
    <header className="sticky top-0 z-50 backdrop-blur-xl bg-[#0f172a]/90 border-b border-[#D0A144]/20">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <div className="flex items-center space-x-3">
            <div className="relative">
              <div className="w-10 h-10 bg-gradient-to-br from-[#D0A144] to-[#f0c266] rounded-lg flex items-center justify-center">
                <span className="text-[#0f172a] font-bold text-lg">⚖️</span>
              </div>
              <div className="absolute -top-1 -right-1 w-4 h-4 bg-[#D0A144] rounded-full animate-pulse"></div>
            </div>
            <div>
              <h1 className="text-2xl font-bold tracking-tight">
                <span className="bg-gradient-to-r from-[#D0A144] via-[#f0c266] to-[#D0A144] bg-clip-text text-transparent">
                  LegalOutlaw
                </span>
                <span className="text-white"> AI</span>
              </h1>
              <p className="text-xs text-[#94a3b8] tracking-wider">高端AI法律顾问平台</p>
            </div>
          </div>

          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center space-x-1">
            {navItems.map((item) => (
              <Link
                key={item.name}
                href={item.href}
                className="group px-4 py-2 rounded-lg transition-all duration-200 hover:bg-white/5 relative"
              >
                <div className="flex items-center space-x-2">
                  <item.icon className="w-4 h-4 text-[#94a3b8] group-hover:text-[#D0A144] transition-colors" />
                  <span className="text-sm font-medium text-[#94a3b8] group-hover:text-white transition-colors">
                    {item.name}
                  </span>
                </div>
                <div className="absolute bottom-0 left-4 right-4 h-px bg-gradient-to-r from-transparent via-[#D0A144] to-transparent opacity-0 group-hover:opacity-100 transition-opacity"></div>
              </Link>
            ))}
            <button className="ml-4 px-4 py-2 bg-gradient-to-r from-[#D0A144] to-[#f0c266] text-[#0f172a] font-semibold rounded-lg hover:shadow-lg hover:shadow-[#D0A144]/20 transition-all">
              开始使用
            </button>
            <button className="p-2 text-[#94a3b8] hover:text-white transition-colors">
              <Settings className="w-5 h-5" />
            </button>
          </nav>

          {/* Mobile Menu Button */}
          <button
            className="md:hidden p-2 text-[#94a3b8] hover:text-white transition-colors"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          >
            {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>

        {/* Mobile Menu */}
        {mobileMenuOpen && (
          <div className="md:hidden mt-4 pb-4">
            <div className="glass rounded-xl p-4 space-y-2">
              {navItems.map((item) => (
                <Link
                  key={item.name}
                  href={item.href}
                  className="flex items-center space-x-3 px-4 py-3 rounded-lg hover:bg-white/5 transition-colors"
                  onClick={() => setMobileMenuOpen(false)}
                >
                  <item.icon className="w-5 h-5 text-[#94a3b8]" />
                  <span className="text-[#94a3b8] font-medium">{item.name}</span>
                </Link>
              ))}
              <button className="w-full mt-4 py-3 bg-gradient-to-r from-[#D0A144] to-[#f0c266] text-[#0f172a] font-semibold rounded-lg">
                开始使用
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Status Bar */}
      <div className="bg-gradient-to-r from-[#D0A144]/10 to-transparent py-2 border-t border-[#D0A144]/10">
        <div className="container mx-auto px-4">
          <div className="flex items-center justify-between text-xs">
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-1">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span className="text-[#94a3b8]">系统状态: </span>
                <span className="text-white font-medium">在线</span>
              </div>
              <div className="hidden sm:flex items-center space-x-1">
                <div className="w-2 h-2 bg-[#D0A144] rounded-full"></div>
                <span className="text-[#94a3b8]">API: </span>
                <span className="text-white font-medium">运行中</span>
              </div>
            </div>
            <div className="text-[#94a3b8] hidden sm:block">
              专业模式 • 企业级安全 • v1.0.0
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}