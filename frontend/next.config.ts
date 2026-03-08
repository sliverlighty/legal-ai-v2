import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // 🌟 终极护盾：给前端加上耐心，允许代理请求等待 10 分钟 (600000 毫秒)
  experimental: {
    proxyTimeout: 600000,
  },

  // 允许跨域请求到后端API
  async headers() {
    return [
      {
        source: "/api/:path*",
        headers: [
          { key: "Access-Control-Allow-Credentials", value: "true" },
          { key: "Access-Control-Allow-Origin", value: "*" },
          { key: "Access-Control-Allow-Methods", value: "GET,OPTIONS,PATCH,DELETE,POST,PUT" },
          { key: "Access-Control-Allow-Headers", value: "X-CSRF-Token, X-Requested-With, Accept, Accept-Version, Content-Length, Content-MD5, Content-Type, Date, X-Api-Version" },
        ],
      },
    ];
  },
  
  // 开发模式下重写代理
async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: "http://43.153.173.138:8000/:path*", // 换成你的公网 IP
      },
    ];
  },
};

export default nextConfig;