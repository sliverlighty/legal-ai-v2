import { FileText, Shield, PenSquare, Mail, ArrowRight, Sparkles, CheckCircle } from "lucide-react";
import Link from "next/link";

const featureCards = [
  {
    title: "合同审查",
    description: "AI驱动的合同条款分析与修订建议，支持DOCX、PDF、Markdown格式",
    icon: FileText,
    color: "from-[#D0A144] to-[#f0c266]",
    href: "/review",
    features: ["自动条款提取", "红蓝修订对照", "风险等级评估", "一键生成报告"],
  },
  {
    title: "风险报告",
    description: "基于法律数据库的智能风险识别与合规性检查",
    icon: Shield,
    color: "from-[#6366f1] to-[#8b5cf6]",
    href: "/risk",
    features: ["合规性分析", "风险矩阵", "优先级排序", "缓解建议"],
  },
  {
    title: "起草工具",
    description: "智能合同模板库与条款生成，支持自定义模板与条款库",
    icon: PenSquare,
    color: "from-[#10b981] to-[#34d399]",
    href: "/draft",
    features: ["智能模板", "条款库", "变量替换", "版本控制"],
  },
  {
    title: "邮件助手",
    description: "专业法律邮件草拟与谈判沟通辅助工具",
    icon: Mail,
    color: "from-[#f59e0b] to-[#fbbf24]",
    href: "/email",
    features: ["邮件模板", "语气调整", "合规检查", "多语言支持"],
  },
];

const stats = [
  { label: "审查效率", value: "97.5%", description: "平均时间节省" },
  { label: "准确率", value: "95.0%", description: "条款识别准确率" },
  { label: "用户满意度", value: "？？/5.0", description: "客户评价" },
  { label: "处理文档", value: "10K+", description: "累计处理文件" },
];

export default function Home() {
  return (
    <div className="space-y-12">
      {/* Hero Section */}
      <div className="text-center space-y-6 max-w-4xl mx-auto">
        <div className="inline-flex items-center space-x-2 px-4 py-2 rounded-full bg-gradient-to-r from-[#D0A144]/10 to-[#f0c266]/10 border border-[#D0A144]/20">
          <Sparkles className="w-4 h-4 text-[#D0A144]" />
          <span className="text-sm font-medium text-[#D0A144]">高端AI法律顾问平台</span>
        </div>
        <h1 className="text-3xl md:text-5xl font-serif font-medium tracking-wide leading-tight mb-6">
          <span className="bg-gradient-to-r from-white via-[#f0c266] to-[#D0A144] bg-clip-text text-transparent">
            定制化法律专业应用
          </span>
          <br />
          <span className="text-[#94a3b8] text-2xl md:text-4xl mt-2 block tracking-widest opacity-80">
            高 效 法 律 科 技
          </span>
        </h1>
       
        <p className="font-serif font-medium text-base md:text-lg text-[#94a3b8] max-w-3xl mx-auto leading-loose tracking-wider text-balance mt-6 mb-10">
          专为企业法务团队打造的 AI 辅助平台，结合深度法律专业知识与前沿人工智能技术，全方位提升合同审查效率与质量。
        </p>
        <div className="flex flex-col sm:flex-row gap-4 justify-center pt-4">
          <Link
            href="/review"
            className="group inline-flex items-center justify-center px-8 py-3 text-lg font-semibold rounded-lg bg-gradient-to-r from-[#D0A144] to-[#f0c266] text-[#0f172a] hover:shadow-xl hover:shadow-[#D0A144]/30 transition-all"
          >
            开始合同审查
            <ArrowRight className="ml-2 w-5 h-5 group-hover:translate-x-1 transition-transform" />
          </Link>
          <button className="!font-serif font-semibold tracking-wide btn-gold w-full sm:w-auto px-8 py-4 text-lg rounded-xl shadow-lg shadow-[#D0A144]/20 flex items-center justify-center gap-2 group hover:-translate-y-1 transition-all">
            预约演示
          </button>
        </div>
      </div>

      {/* Stats Section */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {stats.map((stat, index) => (
          <div
            key={index}
            className="glass rounded-xl p-6 text-center animate-in fade-in slide-up"
            style={{ animationDelay: `${index * 100}ms` }}
          >
            <div className="text-3xl font-bold text-white mb-2">{stat.value}</div>
            <div className="text-sm font-medium text-white mb-1">{stat.label}</div>
            <div className="text-xs text-[#94a3b8]">{stat.description}</div>
          </div>
        ))}
      </div>

      {/* Feature Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {featureCards.map((card, index) => {
          const Icon = card.icon;
          return (
            <Link
              key={index}
              href={card.href}
              className="group glass rounded-xl p-6 hover:scale-[1.02] transition-all duration-300 hover:border-[#D0A144]/30 animate-in fade-in slide-up"
              style={{ animationDelay: `${index * 150 + 400}ms` }}
            >
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <div className={`w-12 h-12 rounded-lg bg-gradient-to-br ${card.color} flex items-center justify-center`}>
                    <Icon className="w-6 h-6 text-[#0f172a]" />
                  </div>
                  <ArrowRight className="w-5 h-5 text-[#94a3b8] group-hover:text-[#D0A144] group-hover:translate-x-1 transition-all" />
                </div>
                <h3 className="text-xl font-bold text-white">{card.title}</h3>
                <p className="text-sm text-[#94a3b8]">{card.description}</p>
                <div className="pt-4 space-y-2">
                  {card.features.map((feature, featureIndex) => (
                    <div key={featureIndex} className="flex items-center space-x-2">
                      <CheckCircle className="w-4 h-4 text-[#D0A144]" />
                      <span className="text-sm text-[#94a3b8]">{feature}</span>
                    </div>
                  ))}
                </div>
              </div>
            </Link>
          );
        })}
      </div>

      {/* CTA Section */}
      <div className="glass rounded-2xl p-8 md:p-12 text-center space-y-6 max-w-4xl mx-auto">
        <h2 className="text-3xl font-bold text-white">立即体验专业级法律AI</h2>
        <p className="text-lg text-[#94a3b8] max-w-2xl mx-auto">
          上传您的第一份合同，体验AI驱动的智能审查流程。支持红蓝修订对照表、风险自动识别、一键生成专业报告。
        </p>
        <div className="flex flex-col sm:flex-row gap-4 justify-center pt-4">
          <Link
            href="/review"
            className="group inline-flex items-center justify-center px-8 py-4 text-lg font-semibold rounded-xl bg-gradient-to-r from-[#D0A144] to-[#f0c266] text-[#0f172a] hover:shadow-2xl hover:shadow-[#D0A144]/40 transition-all"
          >
            上传合同文件
            <FileText className="ml-2 w-5 h-5 group-hover:rotate-12 transition-transform" />
          </Link>
          <button className="!font-serif font-semibold tracking-wide w-full sm:w-auto px-8 py-4 text-lg text-white border border-white/10 rounded-xl hover:bg-white/5 transition-all flex items-center justify-center gap-2 hover:-translate-y-1">
            查看演示视频
          </button>
        </div>
        <p className="text-sm text-[#94a3b8] pt-4">
          支持 .docx, .pdf, .md 格式 • 企业级数据安全 • 实时进度跟踪
        </p>
      </div>
    </div>
  );
}
