"use client";

import { useState, useRef } from "react";
import { FileText, Upload, X, CheckCircle, AlertCircle, Download, ChevronLeft, BarChart3, Clock, Shield } from "lucide-react";
import axios from "axios";
import Link from "next/link";

type ReviewStatus = "idle" | "uploading" | "processing" | "success" | "error";
type FileType = ".docx" | ".pdf" | ".md";

interface ReviewResult {
  success: boolean;
  message: string;
  original_filename: string;
  output_filename: string;
  output_path: string;
  content_preview: string;
  content_length: number;
  content?: string; 
  structured_rows?: any[];
}

export default function ReviewPage() {
  const [file, setFile] = useState<File | null>(null);
  const [side, setSide] = useState("甲方");
  const [inviteCode, setInviteCode] = useState("");
  const [status, setStatus] = useState<ReviewStatus>("idle");
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState<ReviewResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const acceptedFileTypes: FileType[] = [".docx", ".pdf", ".md"];
  const acceptedFileTypesString = acceptedFileTypes.join(", ");

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      const fileExtension = selectedFile.name.slice(selectedFile.name.lastIndexOf(".")).toLowerCase() as FileType;
      
      if (!acceptedFileTypes.includes(fileExtension)) {
        setError(`不支持的文件格式。请上传以下格式的文件：${acceptedFileTypesString}`);
        return;
      }

      if (selectedFile.size > 50 * 1024 * 1024) {
        setError("文件大小超过限制（最大50MB）");
        return;
      }

      setFile(selectedFile);
      setError(null);
      setResult(null);
    }
  };

  const handleUpload = async () => {
    // 1. 先检查有没有填码
    if (!inviteCode.trim()) {
      setError("请先输入邀请码才能开始");
      return;
    }

    if (!file) {
      setError("请先选择文件");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("side", side);
    // 👇👇👇 2. 把邀请码传给后端
    formData.append("invite_code", inviteCode.trim());
    

    setStatus("uploading");
    setProgress(0);
    setError(null);

    const progressInterval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 90) {
          clearInterval(progressInterval);
          return prev;
        }
        return prev + 10;
      });
    }, 300);

    try {
      const response = await axios.post("http://43.153.173.138:8000/review", formData, {
        headers: { "Content-Type": "multipart/form-data" },
        timeout: 600000, 
        onUploadProgress: (progressEvent) => {
          if (progressEvent.total) {
            const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
            setProgress(percentCompleted);
          }
        },
      });

      clearInterval(progressInterval);
      setProgress(100);

      if (response.data.success) {
        setResult(response.data);
        setStatus("success");
      } else {
        setError(response.data.message || "文件处理失败");
        setStatus("error");
      }
    } catch (err: any) {
      clearInterval(progressInterval);
      setStatus("error");
      if (axios.isAxiosError(err)) {
        if (err.code === 'ECONNABORTED') {
          setError("审查耗时较长，请稍后刷新列表查看（AI 仍在处理中）");
        } else {
          setError(err.response?.data?.detail || err.response?.data?.message || "上传失败，请检查网络连接");
        }
      } else {
        setError("上传失败，请检查网络连接");
      }
      console.error("Upload error:", err);
    }
  }; // <--- 之前这里漏掉了闭合括号

  const handleDownloadExcel = async () => {
    if (!result) {
      setError("没有可用的审查结果");
      return;
    }

    const content = result.content || result.content_preview;
    if (!content) {
      setError("没有可下载的内容");
      return;
    }

    setStatus("processing");

    try {
      const response = await axios.post(
        // 注意：如果你有环境变量，最好用 process.env.NEXT_PUBLIC_API_URL
        "http://43.153.173.138:8000/download-excel", 
        {
          content: content,
          // 👇👇👇 关键：把审核结果里的结构化数据传回去！
          structured_rows: result.structured_rows || [], 
          filename: `${file?.name.replace(/\.[^/.]+$/, "") || "contract_review"}.xlsx`,
        },
        { responseType: "blob" }
      );
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `${file?.name.replace(/\.[^/.]+$/, "") || "contract_review"}.xlsx`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
      setStatus("success");
    } catch (err: any) {
      setStatus("error");
      setError("Excel生成失败，请稍后重试");
    }
  };

  const handleReset = () => {
    setFile(null);
    setStatus("idle");
    setProgress(0);
    setResult(null);
    setError(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const renderFilePreview = () => {
    if (!file) return null;
    const fileSize = (file.size / (1024 * 1024)).toFixed(2);
    return (
      <div className="glass rounded-xl p-4 mt-6">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <div className="w-12 h-12 rounded-lg bg-gradient-to-br from-[#D0A144] to-[#f0c266] flex items-center justify-center">
              <FileText className="w-6 h-6 text-[#0f172a]" />
            </div>
            <div>
              <h4 className="font-semibold text-white truncate max-w-xs">{file.name}</h4>
              <p className="text-sm text-[#94a3b8]">{fileSize} MB</p>
            </div>
          </div>
          <button onClick={handleReset} className="p-2 text-[#94a3b8] hover:text-white">
            <X className="w-5 h-5" />
          </button>
        </div>
      </div>
    );
  };

  const renderProgress = () => {
    if (status !== "uploading" && status !== "processing") return null;
    const statusText = status === "uploading" ? "正在上传并分析..." : "正在生成文件...";
    return (
      <div className="space-y-4 mt-6">
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-white">{statusText}</span>
          <span className="text-sm font-medium text-[#D0A144]">{progress}%</span>
        </div>
        <div className="h-2 bg-[#334155] rounded-full overflow-hidden">
          <div className="h-full bg-gradient-to-r from-[#D0A144] to-[#f0c266]" style={{ width: `${progress}%` }} />
        </div>
      </div>
    );
  };

  const renderResult = () => {
    if (!result) return null;
    return (
      <div className="glass rounded-xl p-6 space-y-6 mt-6">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-[#10b981] to-[#34d399] flex items-center justify-center">
            <CheckCircle className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="font-bold text-white">审查完成</h3>
            <p className="text-sm text-[#94a3b8]">{result.message}</p>
          </div>
        </div>
        <div className="border-t border-white/10 pt-6">
          <h4 className="font-semibold text-white mb-3">内容预览</h4>
          <div className="glass rounded-lg p-4 max-h-60 overflow-y-auto">
            <pre className="text-sm text-[#94a3b8] whitespace-pre-wrap font-mono">
              {result.content_preview}
            </pre>
          </div>
        </div>
        <div className="flex flex-col sm:flex-row gap-4 pt-4">
          <button onClick={handleDownloadExcel} className="group flex-1 py-4 px-6 rounded-xl bg-gradient-to-r from-[#D0A144] to-[#f0c266] text-[#0f172a] font-bold">
            <Download className="w-5 h-5 inline mr-2" />下载Excel修订对照表
          </button>
        </div>
      </div>
    );
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8 p-4">
      <div className="flex items-center justify-between">
        <div>
          <Link href="/" className="inline-flex items-center space-x-2 text-[#94a3b8] hover:text-white transition-colors mb-2">
            <ChevronLeft className="w-4 h-4" /><span>返回首页</span>
          </Link>
          <h1 className="text-3xl md:text-4xl font-bold text-white">合同审查工具</h1>
          <p className="text-[#94a3b8] mt-2">上传合同文件，获取AI驱动的条款分析与修订建议</p>
        </div>
      </div>

      <div className="glass rounded-2xl p-6 md:p-8">
        <div className="text-center space-y-4">
          <div className="w-16 h-16 rounded-full bg-gradient-to-br from-[#D0A144]/20 to-[#f0c266]/20 flex items-center justify-center mx-auto">
            <Upload className="w-8 h-8 text-[#D0A144]" />
          </div>
          <h3 className="text-xl font-bold text-white">上传合同文件</h3>
          <div className="flex items-center justify-center space-x-4 mb-6">
            <span className="text-sm font-medium text-[#94a3b8]">审阅立场:</span>
            <div className="flex bg-[#1e293b] p-1 rounded-lg border border-white/10">
              <button
                onClick={() => setSide("甲方")}
                className={`px-4 py-1.5 rounded-md text-sm font-bold transition-all ${
                  side === "甲方" ? "bg-[#D0A144] text-[#0f172a]" : "text-[#94a3b8] hover:text-white"
                }`}
              >
                代表甲方
              </button>
              <button
                onClick={() => setSide("乙方")}
                className={`px-4 py-1.5 rounded-md text-sm font-bold transition-all ${
                  side === "乙方" ? "bg-[#D0A144] text-[#0f172a]" : "text-[#94a3b8] hover:text-white"
                }`}
              >
                代表乙方
              </button>
            </div>
          </div>
          <div className="w-full max-w-md mx-auto mb-6 text-left">
            <label className="block text-sm font-medium text-[#94a3b8] mb-2">
              邀请码 <span className="text-[#D0A144]">*</span>
            </label>
            <input
              type="text"
              value={inviteCode}
              onChange={(e) => setInviteCode(e.target.value)}
              placeholder="请输入您的邀请码 (如: LEGAL-8888)"
              className="w-full bg-[#1e293b] border border-white/10 rounded-xl px-4 py-3 text-white placeholder-gray-600 focus:outline-none focus:border-[#D0A144] focus:ring-1 focus:ring-[#D0A144] transition-all"
            />
            <p className="text-xs text-gray-500 mt-2 ml-1">
              * 测试期间仅限受邀用户使用
            </p>
          </div>
          <div className="pt-4">
            <input ref={fileInputRef} type="file" accept={acceptedFileTypesString} onChange={handleFileChange} className="hidden" id="file-upload" />
            <label htmlFor="file-upload" className="inline-flex items-center justify-center px-8 py-4 rounded-xl border-2 border-dashed border-[#D0A144]/40 text-[#D0A144] cursor-pointer hover:border-[#D0A144]">
              <FileText className="w-5 h-5 mr-2" />选择文件
            </label>
          </div>
          {file && status === "idle" && (
            <button onClick={handleUpload} className="w-full py-4 rounded-xl bg-gradient-to-r from-[#D0A144] to-[#f0c266] text-[#0f172a] font-bold">开始审查</button>
          )}
        </div>

        {error && (
          <div className="mt-6 p-4 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 flex items-center space-x-2">
            <AlertCircle className="w-5 h-5" /><span className="font-medium">{error}</span>
          </div>
        )}

        {renderFilePreview()}
        {renderProgress()}
        {renderResult()}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="glass rounded-xl p-6">
          <Shield className="w-10 h-10 text-[#D0A144] mb-4" />
          <h4 className="font-bold text-white mb-2">智能分析</h4>
          <p className="text-sm text-[#94a3b8]">自动识别风险条款，提供专业建议</p>
        </div>
        <div className="glass rounded-xl p-6">
          <FileText className="w-10 h-10 text-[#D0A144] mb-4" />
          <h4 className="font-bold text-white mb-2">红蓝修订</h4>
          <p className="text-sm text-[#94a3b8]">清晰展示修改痕迹</p>
        </div>
        <div className="glass rounded-xl p-6">
          <Download className="w-10 h-10 text-[#D0A144] mb-4" />
          <h4 className="font-bold text-white mb-2">一键导出</h4>
          <p className="text-sm text-[#94a3b8]">生成专业Excel报告</p>
        </div>
      </div>
    </div>
  );
}