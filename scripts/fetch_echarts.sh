#!/usr/bin/env bash
# 下载 ECharts 到本地，解决校内网络访问不了 CDN 的问题（离线演示用）
set -e
cd "$(dirname "$0")/.."
mkdir -p app/static/vendor
curl -L --fail -o app/static/vendor/echarts.min.js \
  "https://registry.npmmirror.com/echarts/5.5.1/files/dist/echarts.min.js"
echo "已下载 app/static/vendor/echarts.min.js"
