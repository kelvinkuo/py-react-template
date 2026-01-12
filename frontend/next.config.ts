import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: 'export',
  images: {
    unoptimized: true,
  },
  trailingSlash: true,
  // 开发模式下使用 rewrites 代理 API 请求到后端
  async rewrites() {
    // 只在开发模式下启用代理（静态导出不支持 rewrites，但开发模式可以）
    if (process.env.NODE_ENV === 'development') {
      return [
        {
          source: '/api/v1/:path*',
          destination: 'http://localhost:8000/api/v1/:path*',
        },
      ];
    }
    return [];
  },
};

export default nextConfig;
