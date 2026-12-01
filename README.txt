Tennis IQ V2 — 免费公开部署
1. 在 GitHub 创建公开仓库 tennis-iq，默认分支 main。
2. 将压缩包内所有文件（包括 .github/workflows/update.yml）放到仓库根目录。可使用 git push；网页上传时务必确认隐藏目录也已上传。
3. Settings > Pages > Build and deployment > Source 选择 GitHub Actions。
4. Actions > Update and publish Tennis IQ > Run workflow。等待运行成功，打开 Pages 显示的网址。
5. 每天 UTC 00:00（北京时间08:00）计划更新；可能延迟。公开仓库长期无活动时定时任务可能停用。
本地预览：直接打开 index.html；资讯读取建议使用 python3 -m http.server 8000 后访问 localhost:8000。
新闻来自 Google News RSS 对六个赛事官网的索引，不是官方实时接口。保留原文标题及链接，不自动翻译新闻或生成 AI 赛后结论。首次同步前为空。网络及 GitHub 部署未实际验证。训练和复盘保存在浏览器本地，不跨设备同步。球员观察和战术图是教学示例。
