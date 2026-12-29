# Netlify 构建目录

请将整个 GitHub 仓库导入 Netlify，选 `main`，保留根目录 [netlify.toml](../netlify.toml) 的设置。无需环境变量、Python 后端、数据库或登录页。Netlify 在 `deploy` 安装本目录的 Markdown 渲染依赖，执行 `python ../tools/build_static.py`，只发布本目录下的 `site`。

构建仅从 [固定资料清单](resources.txt)、页面所用脚本、公开索引、绘图样式表和 Skill 发布包取材。更新资源后，在仓库根目录执行 `python tools/build_static.py --zip` 构建并打包。生成的 `deploy/site/` 和 `MCM-Netlify-static.zip` 不入库。详细操作见[部署说明](../团队版使用与部署.md)。
