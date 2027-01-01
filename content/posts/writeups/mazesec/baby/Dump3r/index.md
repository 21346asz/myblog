---
title: "Dump3r"
subtitle: ""
date: 2026-12-15T19:26:02+08:00
description: "蜜罐诱饵，利用网站提供的扫描工具进行扫描，导致被反向RCE"
keywords: ""
tags: ["mazesec"]
categories: ["靶机复盘"]
draft: true
comment: true
---

# Dump3r

## 现象

> 靶机本身很简单，.git泄露 + sudo git 提权

先说说经过吧！

![image-20261215193459751](./index/image-20261215193459751.png)

存在`.git`泄露，`http://192.168.56.134`存在这样一个界面：

![image-20261215193611296](./index/image-20261215193611296.png)

我就使用 `git-dumper` 工具将网站上的`.git`目录拉了下来，当我打开第二个终端的时候，发现我一个很奇怪的东西：

![image-20261215193743851](./index/image-20261215193743851.png)

我当时还以为我终端本身就是这样的 😭😭😭。

如果把这个命令`echo 'Hi -----MazeSec'`换成 具有攻击性的命令，我的电脑就完蛋了！！！

我觉得很有教育意义，在此特意做个记录。

> 群主说：这个是反制类型的靶机
>
> 触发原理：利用的是git-dumper这个工具本身的漏洞 当拉仓库到本地checkout以后 会触发rce。
>
> agent 工具也无法避免，因为这是工具本身的漏洞。
>
> 所有工具的使用请**谨慎一些**

## 复现攻击者被投毒

拉取上了.git库后，当前用户的`.bashrc` 与 `.zshrc` 末尾会各被加一行：

```bash
╭─ ~ ────────────────────────────────────────────── ✔  root 🐍  root@kali  07:20:02 
╰─ grep -nH "MazeSec" .bashrc .zshrc
.bashrc:158:echo 'Hi     -----MazeSec'
.zshrc:117:echo 'Hi     -----MazeSec'
```

时间线取证：

```bash
Modify: 2026-12-15 04:28:19.842286476 -0500 #.git/hooks/post-checkout
Modify: 2026-12-15 04:28:19.846342755 -0500 #.bashrc
Modify: 2026-12-15 04:28:19.846342755 -0500 #.zshrc
```

钩子文件的创建时间与两个 shell rc 文件的修改时间仅差四毫秒
