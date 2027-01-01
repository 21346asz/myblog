# 1urkers 的博客

[访问博客](https://blog.1urkers.cn/) · Hugo + FixIt · 渗透测试笔记与靶机复盘

## 本地运行

在仓库根目录执行以下命令。部署环境使用 Hugo Extended 0.166.0 和 Dart Sass 1.104.0，本地需能直接运行 Git、Hugo 和 Sass。

```powershell
git submodule update --init --recursive
hugo version
sass --version
hugo server -D
```

打开 [本地预览](http://localhost:1313/)。`-D` 包含草稿，按 Ctrl+C 停止预览。

## 写文章

每篇文章使用一个目录。按主题任选一条命令，新建后编辑生成的 `index.md`，将配图放在同一目录，用 `![截图](screenshot.png)` 引用。

```powershell
hugo new content posts/my-note/index.md
hugo new content posts/web_security/my-topic/index.md
hugo new content "posts/hack the box/Box/my-box/index.md"
hugo new content posts/writeups/hackmyvm/easy/my-machine/index.md
```

| 内容 | 相对 `content/posts/` 的位置 |
| --- | --- |
| 独立文章 | `blog-guide/` 等文章目录 |
| Web 安全笔记 | `web_security/<主题>/` |
| Hack The Box | `hack the box/<教程>/` 或 `hack the box/Box/<靶机>/` |
| 靶机复盘 | `writeups/<平台>/[难度]/<靶机>/`，平台包括 `hackmyvm`、`mazesec` 和 `chunqiu` |

[文章模板](archetypes/posts.md) 默认生成草稿。保留生成的日期，填写标题、摘要、分类和标签，准备发布时将 `draft` 改为 `false`。例如复盘文章可以这样填写部分字段。

```yaml
description: "记录实验过程和排查思路"
categories: ["靶机复盘"]
tags: ["HackMyVM", "Easy"]
draft: false
```

[文章链接规则](config/_default/permalinks.toml) 使用 `/p/:slugorfilename/`。同名文章即使分属不同平台也可能冲突，可给新文章指定唯一的 `slug`。修改已发布文章的目录名或 slug 前，先用 `hugo list all` 记录旧路径，必要时用 `aliases` 保留旧链接。

## 检查与发布

```powershell
.\scripts\check.ps1
git status --short
git add -- content/posts/my-note/
git diff --cached --stat
git commit -m "新增文章 my-note"
git push origin main
```

将示例路径换成实际文章目录。[检查脚本](scripts/check.ps1) 核对部署域名，统计文章与草稿，检查重复链接，再按线上地址在内存中构建。出现警告或错误时检查失败，不覆盖 `public/`。需要本地输出时运行 `hugo --minify --baseURL https://blog.1urkers.cn/`。

推送到 `main` 会触发 [GitHub Actions](.github/workflows/deploy.yml) 发布到 GitHub Pages。文章未出现时，检查文章是否位于 `content/posts/`、是否已提交、是否仍为草稿、发布日期是否在未来，再查看 Actions 日志。可用 `hugo list drafts` 和 `hugo list future` 排查。

## 字体与首屏加载

[阅读样式模板](layouts/_partials/reading-head.html) 合并字体和正文样式，提前加载文楷首页字包。文章里的其他常用字由补充包提供。新文章遇到未收录的字时，浏览器会加载原有文楷分包。日常写作和部署无需 Python。

如果首页文章变化较大，可在安装了 FontTools 和 Brotli 的 Python 环境中重新生成两个字包。使用独立的正式构建目录，避免草稿进入字表。

```powershell
hugo --minify --destination resources/_gen/font-site --cleanDestinationDir
python scripts/build-fonts.py resources/_gen/font-site
.\scripts\check.ps1
```

将 `assets/css/wenkai-core.css` 和 `assets/fonts/wenkai/` 下的 `home.woff2`、`posts.woff2` 一起提交。升级 FixIt 后检查首页头像的响应式尺寸，以及 [脚本模板](layouts/_partials/plugin/script.html) 引用的主题路径。

## 维护入口

| 需要调整的内容 | 文件或目录 |
| --- | --- |
| 站点标题、分页、本地默认地址 | [hugo.toml](config/_default/hugo.toml)，其中 example.com 在部署时由工作流覆盖 |
| 作者、社交链接、首页、搜索、字号 | [params.toml](config/_default/params.toml)，全站字号由 `[appearance]` 下的 `global_font_size` 控制，当前为 18px |
| 导航与关于页 | [menus.toml](config/_default/menus.toml)、[about.md](content/about.md) |
| 头像与背景 | [assets/img/](assets/img/) |
| 样式与字体 | [custom.scss](assets/scss/custom.scss)、[wenkai.css](assets/css/wenkai.css)、[static/fonts/](static/fonts/) |
| 主题与本地模板覆盖 | `themes/FixIt/` 为 Git 子模块，项目自定义模板位于 [layouts/](layouts/) |
| 线上域名 | [static/CNAME](static/CNAME) 与 [deploy.yml](.github/workflows/deploy.yml) 中的 base 需同步修改 |

`public/`、`resources/_gen/` 和 `.hugo_build.lock` 由 Hugo 生成，无需提交。升级主题时执行 `git submodule update --remote themes/FixIt`，重新运行检查并预览首页、文章页和归档页，确认后再提交子模块版本变化。
