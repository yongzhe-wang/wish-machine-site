#!/bin/bash
# wish-machine.com 的主机开机脚本：GCE 实例 wm-site（项目 wish-machine-apps，us-east1-b，e2-micro 免费档）。
#
# WHY: GitHub Pages 给这个域名签证书从 12/8 起一直卡在 dns_changed，用户让改用 GCE 免费机器托管。
#      Caddy 自己向 Let's Encrypt 签证书、到期前自动续；站点内容照旧来自这个仓库的 main 分支。
#      {USER 2026-12-11 "YOU SHOULD USE GCE FOR THIS, IF WE HAVE FREE"}
#      [CONFIDENCE: CONFIRMED 100% — 用户直接指示]
#
# 流程（每次开机都跑一遍，重复跑没有副作用）：
#   装 Caddy（装过就跳过）→ clone 仓库到 /srv/site（有了就跳过）→ 写 Caddyfile → 重载 Caddy
#   → 装 cron：每 5 分钟 git pull，push 到 main 以后几分钟内上线。
#
# 改完这个文件，推到实例并立刻重跑：
#   gcloud compute instances add-metadata wm-site --project=wish-machine-apps --zone=us-east1-b \
#     --metadata-from-file=startup-script=deploy/gce-startup.sh
#   gcloud compute ssh wm-site --project=wish-machine-apps --zone=us-east1-b \
#     --command='sudo google_metadata_script_runner startup'
set -e

# 第一次开机才装 Caddy，用 Caddy 官方的 apt 源，之后 apt upgrade 能跟着升级
if ! command -v caddy >/dev/null; then
  apt-get update -y
  apt-get install -y debian-keyring debian-archive-keyring apt-transport-https curl git gnupg
  # 官方源的签名 key 和源列表
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' > /etc/apt/sources.list.d/caddy-stable.list
  apt-get update -y && apt-get install -y caddy
fi

# 站点就是这个仓库本身（公开仓库，不需要凭据）；只 clone 最新一层，省盘
[ -d /srv/site/.git ] || git clone --depth 1 https://github.com/yongzhe-wang/wish-machine-site /srv/site

# 裸域名是主站，www 永久跳到裸域名；两个名字 Caddy 都会自动签证书
cat > /etc/caddy/Caddyfile <<'CADDY'
wish-machine.com {
	root * /srv/site
	encode gzip
	file_server {
		# 仓库整个在网站根目录下：藏掉 .git（12/11 实测 /.git/config 返回 200）和这个部署目录
		hide .git /srv/site/deploy
	}
	# 找不到的页面统一给仓库里的 404.html
	handle_errors {
		rewrite * /404.html
		file_server
	}
}

www.wish-machine.com {
	redir https://wish-machine.com{uri} permanent
}
CADDY

# 配置写坏了就在这里停下，不去重载，线上继续跑旧配置
caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile

# 开机自启；配置有变就平滑重载，第一次装好还没跑时直接启动
systemctl enable caddy
systemctl reload caddy || systemctl restart caddy

# 每 5 分钟拉一次 main：push 到 GitHub 就是发布
echo '*/5 * * * * root cd /srv/site && git pull -q --ff-only' > /etc/cron.d/site-pull
