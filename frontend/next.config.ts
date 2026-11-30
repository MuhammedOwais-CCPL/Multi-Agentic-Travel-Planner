import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Emit a self-contained .next/standalone build so the Docker image can run
  // without installing node_modules. See docker/ for how this is consumed.
  output: "standalone",
};

export default nextConfig;
