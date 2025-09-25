/** @type {import('next').NextConfig} */
const nextConfig = {
  outputFileTracingRoot: __dirname,
  images: {
    remotePatterns: [
      {
        protocol: 'https',
        hostname: '**',
      },
      {
        protocol: 'http',
        hostname: 'localhost',
        port: '**',
      },
      {
        protocol: 'https',
        hostname: 'your-dreamfast-instance.com',
      },
    ],
  },
}

module.exports = nextConfig
