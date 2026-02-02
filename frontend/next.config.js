/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  output: 'standalone',
  images: {
    domains: ['s.gravatar.com', 'lh3.googleusercontent.com'],
  },
}

module.exports = nextConfig
