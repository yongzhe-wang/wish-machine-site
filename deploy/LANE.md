# LANE yongzhe-wang--wish-machine-site/site-v2 — A 版做精致 + 一点质感，做成多页的真 wish-machine.com（sys3-259 run 4，thirdsystem #1322）

> 这份 LANE.md 按 mother 的回复放在 `deploy/`（Caddy 藏起来的目录），不在根目录 {#24716 "LANE.MD 写到 DEPLOY/LANE.MD（CADDY 藏起来的那个目录），根目录不要放"}。

## 结论

**一句话**：`deploy/build/build.py` 读 `brand/` 的字标、`arts.py` 的插画和 `content.md` 的原文 → 生成 9 个静态页面到仓库根的真路径（`/`、`/products/`、`/products/wishstar/`、`/about/`、`/contact/`、`/brand/`、`/privacy/`、`/terms/`、`404.html`），共用 `/assets/site.css` 和 `/fonts/*.woff2` → GCE 上的 Caddy 原样对外。这样做是为了去掉 hash 路由和每页内嵌的 base64 字体，同时把生成器、截图都放在对外藏起来的 `deploy/` 里。

**现状 snapshot**

| 项 | 值 |
|---|---|
| 分支 | `sys3-259`，基于 `origin/main` `d3de0d3`（main 没动过 {`ORIGIN/MAIN IS ALREADY IN HEAD`}） |
| 页面 | 9 个，HTML 7–32 KB；首页首次加载 HTML+CSS+两个字体+颗粒共 {`128547 BYTES`}，HTML gzip 后 {`INDEX.HTML GZIP: 7895`} |
| 外部请求 | {`REQUESTS: 179, OUTSIDE THE SITE: 0`}（9 页 × 1280/390/390 整页） |
| 链接 | 22 个全部 200（站内 15、Curve 3、Effable 3）+ 1 个 mailto |
| 版式 | 和 A 逐元素量过：About、Contact、Products 每个框位置相同，首页只有两张卡里的字上移 2px（状态行间距 6→8px） |
| 文字 | 5 个共有页面 + 页头页脚的可见文字和 A 逐字相同 {`HOME SAME … CONTACT SAME`、`CHROME SAME`} |
| 生成物和源一致 | `python3 deploy/build/build.py --check` → {`ok`} |

### 精致：具体改了哪几处
1. **卡片边缘**：每张卡一圈 1px 细线（深色卡用字色 9%，浅色卡用白 14–20%），加一层很低的软阴影 `--lift`；深色页面上苔绿、深绿卡的边现在清楚了（`assets/site.css` `.card::before`）。
2. **插画**（`deploy/build/arts.py`，形状一个没动，只叠了现有最深色 `#17201b` / 最浅色 `#f7fbf8` 的半透明层，没有新 hex、没有描边）：
   - Curve：飞行中的文件、消息、照片、日历底边暗一点，视频和深色卡顶边亮一点，像有厚度；箱沿在箱子上压一条阴影；「Friday dinner」标签下有软阴影；同级卡片圆角统一成 14（视频卡原来 16），标签 12（原来 10）。
   - Sparrow：月亮右下有暗面；四片叶子各有半边暗。
   - Wishstar：行星右下暗面；手机左边一条亮边。
   - Effable：资料卡和两个气泡正下方各有很淡的投影。
   - Factory：机身顶亮底暗。信封：前盖在信纸上压一条 V 形阴影。404：玻璃罩一道反光、底座右侧暗面。
   - 线宽没改：量过各场景在屏幕上的粗细，和各自物件大小成比例，没有不一致的地方（同一组 SVG 在不同卡里缩放不同，viewBox 单位统一没有意义）。
3. **字**：主句和卡片标题字距微收（-.006em / -.012em），状态行和标题的间距统一成 8px；`text-wrap: balance/pretty`；选中文字用薄荷底深字。
4. **hover / focus**：导航 hover 变薄荷色、当前页薄荷下划线（子页面 Wishstar 时 Products 也亮）；按钮 hover 换苔绿、按下下沉 1px；焦点环统一 2px + 3px 间距，卡内用深色、卡外用薄荷；整卡可点的卡片 Tab 到时整张卡出环（`:has()`，包在 `@supports` 里）；Curve 物件下落只在真鼠标下（`@media (hover:hover)`），减少动画时不动。截图核对见 `deploy/review/states-home.jpg`。
5. **390 宽**：Factory 卡的字从 4 行回到 3 行（插画 46%→40%、字 19→18px）；Brand 页按钮一行放下。
6. **app 图标**和 Contact 页的图标 D：一圈细环 + 软阴影；Wishstar 截图外一圈细环。

### 质感：具体改了哪几处
1. **细颗粒**：`assets/grain.png`，200px、白点黑点各 3 档 alpha、固定种子，{`ASSETS/GRAIN.PNG 13828 BYTES`}；按 100 CSS px 铺，retina 上一颗是一个物理像素。只铺在两处：页面底色（`html::before`，fixed，在所有内容下面，透明度 .35）和有插画的卡（`.grain::after`，在插画之上、字之下，`--gs` 逐卡调，Effable 浅卡 .65，其余 .8）。字永远在颗粒上面；唯一被颗粒盖到的字是插画里「Friday dinner」那张标签（它是画的一部分），2 倍放大看仍然干净。
2. **从一角晕开的同色光**：只给两处：Sparrow 卡从月亮那一角（右上，苔绿再亮一档），Wishstar 卡和 Wishstar 页大卡从左上（砖红再亮一档）。在颗粒下面，颗粒顺便把渐变的色带抖散。
3. **第一轮颗粒太重**：`amax=0.2`、DPR 1 下整页像砂纸，远看就看得见，违反 "slightly"；降到 0.12 并改成 2 倍分辨率 tile 后，远看几乎看不出，2 倍放大能看到（对比图第 2 段起）。

### 做成真网站
- 每页真路径 + 共用 `<head>`：title、description、canonical、og（`og:image` 带 `?v=` 版本号）、`twitter:card summary_large_image`、`theme-color`、`color-scheme dark`（换页不闪白）、favicon.ico + favicon.svg + apple-touch-icon、两个字体 preload、`/assets/site.css?v=<内容哈希>`（Caddy 不发 Cache-Control）。
- 每页一条严格 CSP meta：只许本站资源、不许任何脚本执行 —— 浏览器替 Privacy 页那句 "no tracking" 把关。页面没有内联 style（查过 `style=""` 为 0），也没有会执行的脚本；唯一的 `<script>` 是首页那段 `application/ld+json` 数据，浏览器不执行它，CSP 也没报。
- 首页加 JSON-LD Organization + WebSite（只放 content.md 里的事实）。
- `/brand/`：长版字标（深底、浅底）和图标 D 的 SVG/PNG 下载，文件就是 `brand/` 里现有的，页面放在同一目录 `brand/index.html`。
- `/privacy/`、`/terms/`：一句一行，Last updated December 11, 2026。只写核实过的：本站不用 cookie/统计/追踪（页面没有脚本，CSP 也禁了）；Curve 和 Effable 各有政策（4 个链接都 200，Effable 页写着 {"EFFABLE IS OPERATED BY WISH-MACHINE"}）。Terms 的 as-is 一句照抄 Curve terms 的说法 {"CURVE COMES AS IT IS, WITHOUT WARRANTIES, AND IT CAN CHANGE OR STOP."}。
- `assets/og.png` 1200×630，headless Chrome 从 HTML 截（字标 + 主句），{`ASSETS/OG.PNG 42303 BYTES`}；`favicon.ico` 16/32/48 各自渲染，`apple-touch-icon.png` 180 用方形图标 D（iOS 自己切圆角）。
- `robots.txt`、`sitemap.xml`（8 个地址）、`/.well-known/security.txt`（Contact、Expires `2027-12-10T00:00:00.000Z`、Preferred-Languages、Canonical）。
- `CNAME` 删了（brief 允许）。

### consult（Antigravity + Fable 5.2，consulter `sys3-c223` 已关）
- 采纳：晕光放颗粒下面、颗粒带逐卡强度；颗粒 tile 2 倍分辨率并用 DPR 2 截图评审；`color-scheme` meta；严格 CSP；JSON-LD；`build.py --check`；og 图带版本号；Curve 下落包进 `(hover:hover)`；Terms 写 "a Delaware corporation"（C corporation 是税务身份）、所有权扩到 app 名和图、加 iPhone/Apple Watch/LinkedIn 商标归属；插画只用黑白半透明叠色、不加硬偏移阴影。
- 不采纳：担心 `hide deploy/` 没生效 —— 线上 Caddyfile 用的是绝对路径 `/srv/site/deploy`，实测 {`DEPLOY PROBE: 404`}；Cache-Control、cron 改 reset 属于 `deploy/gce-startup.sh`，不在这条线，记在 Also noticed；管辖法律、责任限制、邮件用途是要拍板的法律决定，不写，列进没定的事；Wishstar 截图源只有 552px 宽，保持 500px。

## 改动

- 分支 `sys3-259`，一个提交（sha 见 handoff 第一行），基于 `d3de0d3`。
- **对外文件**（仓库根）：`index.html`（重写）、`404.html`（重写）、`products/index.html`、`products/wishstar/index.html`、`about/index.html`、`contact/index.html`、`brand/index.html`、`privacy/index.html`、`terms/index.html`、`assets/site.css`、`assets/grain.png`、`assets/og.png`、`assets/img/wishstar-{icon,sky,tonight,identify}.webp`（A 版用的同一批压缩图）、`favicon.ico`、`apple-touch-icon.png`、`robots.txt`、`sitemap.xml`、`.well-known/security.txt`；删 `CNAME`。没动：`brand/*.svg|png`、`fonts/`、`favicon.svg`、`.nojekyll`、`deploy/gce-startup.sh`。
- **藏起来的**（`deploy/`）：
  - `deploy/build/build.py`（生成器，`--check` 核对）、`arts.py`（插画）、`make_assets.py`（颗粒、图标、og 图；要 Pillow、rsvg-convert、Chrome）、`icons/`（三个产品图标源文件）。
  - `deploy/review/shoot.mjs`（CDP 截图 + 请求/链接/报错检查 + `--states` + `--rects`）、`frame390.html`（390 iframe）、`compare.py`（对比图）。
  - `deploy/.gitignore`（只忽略 `__pycache__/`）、`deploy/LANE.md`（本文件）。

### 截图路径（都在 `deploy/review/`，JPEG，合计约 3.3 MB）
- **对比图**：`deploy/review/compare-home-1280.jpg`：上面两整页并排，下面 5 组 2 倍放大局部，每组下面一句写改了什么。
- 每页 1280 整页和 390 整页：`deploy/review/shots/{home,products,wishstar,about,contact,brand,privacy,terms,404}-{1280,390}.jpg`。
- hover/focus：`deploy/review/states-home.jpg`（从上到下：导航 Tab、导航 hover、Open Curve Tab、Curve 卡 hover、Wishstar 卡 Tab、邮件地址 Tab、页脚 hover）。

## 测试

```
$ python3 -m http.server 8259 --bind 127.0.0.1 --directory /Users/yuli/wt/sys3-259
$ node deploy/review/shoot.mjs --base http://127.0.0.1:8259 --out /tmp/sys3-259/final --links
requests: 179, outside the site: 0
links: 22
  200 http://127.0.0.1:8259/ … 200 http://127.0.0.1:8259/terms/          (站内 15 个全 200，含 7 个 brand 下载)
  200 https://curve.wish-machine.com/  200 …/privacy.html  200 …/terms.html
  200 https://effable.me/  200 https://effable.me/privacy-policy  200 https://effable.me/terms-of-service
  mailto mailto:andrewwang@wish-machine.com
（没有任何 PROBLEM 行：没有 4xx/5xx、没有加载失败、没有 console error，CSP 也没有拦下任何东西）
$ node deploy/review/shoot.mjs … --pages home --widths none --states --dpr 2
state focus-nav About / focus-btn Open Curve / focus-card Wishstar / focus-mail andrewwang@wish-machine.com
$ python3 deploy/build/build.py --check
ok
```
- 390 截图是 iframe 套住截的，脚本断言 iframe 里 `innerWidth === 390`，9 页都没报。
- 版式：`shoot.mjs --rects` 量 A（`--hash`，A 原文件另起 8260 端口）和新版每个卡片/标题/段落/按钮/tag 的 x y w h，逐行 diff：About 8/8、Contact 5/5 相同；Products 25 个里只有 Wishstar 标题宽 154→153；Wishstar 页 A 的 15 个全部原位；首页 22 个里只有 Wishstar、Sparrow 卡里 4 行字上移 2px。
- HTML：每页 1 个 h1、标签全部闭合、title/description 齐全（Python `html.parser` 检查）。
- 看图（Read 逐张看过 1280 和 390，至少三轮）：
  - 第 1 轮：颗粒太重，远看像砂纸 → 降强度、tile 改 2 倍分辨率。
  - 第 2 轮：Brand 页小标题在 390 被 `.card h2` 盖成 34px、Icon 卡按钮折两行、404 卡贴着页头、390 Factory 卡字折 4 行、Privacy/Terms 字偏重 → 都改了；Tab 到 "Open Curve" 时整卡焦点环是深色画在深色页面上、看不见 → 卡外的环一律薄荷色。
  - 第 3 轮（最终）：全部复看，没有截断、重叠、溢出；颗粒没有让字发脏（2 倍放大看过邮件地址、Effable 正文、主句）。

## 没定的事
1. **Terms / Privacy 的措辞没请律师看过**。我没写：管辖法律、责任限制（Curve 的 terms 有一句 "not liable for indirect damages or lost data"，网站要不要也写）、品牌素材的使用许可（Brand 页提供下载但没说能怎么用）、给 andrewwang@ 写信的邮件会怎么用（你们有 mailing list，"只用来回复" 不一定是真的）、服务器日志（Caddyfile 里没有 `log` 指令，我判断不留访问日志，但 GCE 那层没查，所以没写）。这几件要 mother / 用户拍板。
2. Terms 写的是 "a Delaware corporation"（法律形式），About 照 content.md 还是 "Delaware C corporation"；两句都对，只是说法不同。
3. 颗粒和晕光的强度按 "slightly" 调在「2 倍放大才明显」；要更重或更轻，改 `assets/site.css` 的 `--gs` 和 `html::before` 的 `opacity`，再跑 `build.py`（CSS 哈希会变）。
4. `deploy/review/` 的截图合并后会留在 main 的历史里（约 3.3 MB）；不想要就合并时去掉这个目录。

## 下一步
1. mother 合并后，5 分钟内线上生效；建议上线后 curl 一遍：`/`、`/products`（应 308 到 `/products/`）、`/x/y`（应 404 且是新 404 页）、`/.well-known/security.txt`（200）、`/deploy/build/build.py`（404）。
2. 把对比图和截图放进 thirdsystem 的 Frontend design（frontend-taste skill 的交付流程第 5 步），worker 这条线没做。
3. `security.txt` 的 Expires 是 2027-12-10，之前要改日期重新生成（没有任何东西会提醒）。

## Also noticed（没动）
- `deploy/gce-startup.sh` 的 Caddyfile 没有 `Cache-Control`：HTML 会被浏览器按 Last-Modified 启发式缓存，几天内回访可能看到旧页面；CSS 我加了版本号，HTML 本身没办法。建议给 HTML 加 `header Cache-Control no-cache`。
- 同一个脚本的 cron 是 `git pull -q --ff-only`：服务器工作区一旦被改脏、或者 main 被 force-push，拉取会一直静默失败，网站停在旧版本没人知道。可以考虑 `git fetch && git reset --hard origin/main` 加失败提醒。
- `fonts/` 里两个字体（Gabarito、Instrument Sans，都是 OFL）没有附 OFL 许可文本；自托管算再分发，最好放一份 `OFL.txt`（这条在我之前就存在）。
- 根目录的 `.nojekyll` 是 GitHub Pages 留下的空文件，现在还会被公开服务；和 `CNAME` 一样可以删，brief 只点了 `CNAME`，我没动。
- Effable 自己的政策页写的公司名是 "Wish-Machine, Inc."（带连字符）、"Delaware C-corporation"，和网站、Curve 的 "Wish Machine, Inc." 不一致。
- Wishstar 页的 "Privacy" 链接指向网站的 `/privacy/`（content.md 说「先」这样）；Wishstar 上架时 App Store 要一个 app 自己的隐私政策地址。
