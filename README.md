# 正公录（cosav）APK 改装工程 · 去广告 / 繁转简 / 性能精简

- 包名：`com.vip.cos`（应用名 cosav，Capacitor + React 壳）
- 版本：**3.1.4**（versionCode 44，minSdk 23 / targetSdk 35）｜同时保留 3.0.45 版（versionCode 43）
- 原始包：`original\base.apk`，6,892,614 字节
- 原始 SHA256：见 `docs\00-原始包信息.txt`
- 成品（3.1.4）：`release\Zhenggonglu_cosav_3.1.4_no-ads_sc.apk`（7,045,586 字节）
- 成品（3.0.45 旧版）：`release\Zhenggonglu_cosav_3.0.45_no-ads_sc_v2.apk`
- 3.1.4 SHA256：`3262991B1CF59E8B7BEC6816DD6FF45234385B5615F437E4A287CF7884F6CB3D`

## 目录

| 路径 | 内容 |
|---|---|
| `original\base.apk` | 原始安装包（只读，勿改） |
| `work\out` | apktool 反编译树（smali / res / assets） |
| `work\backup` | 改动前的 `index.html` / `main.*.js` 原始副本 |
| `work\testserver.js` | 本地验证服务器（注入 Android UA，用于浏览器里跑壳内网页） |
| `tools\apply_patches.py` | 补丁 P1~P10（去广告 / 去自检 / 隐私） |
| `tools\apply_patches2.py` | 补丁 N1~N3（清单与 Capacitor 配置） |
| `tools\apply_patches3.py` | 补丁 P11~P12 / N4（启动上报、Sentry provider、广告素材） |
| `tools\apply_patches4.py` | 补丁 P13~P14（首页文字广告条、大图轮播） |
| `tools\build_t2s.py` | 繁体 → 简体批量转换（OpenCC t2s + 台湾用词表） |
| `tools\verify_patches.py` | 反编译树内补丁落地校验 |
| `tools\verify_apk.py` | **从最终签名 APK 里**复核补丁 |
| `tools\verify_t2s.py` / `tools\show_trad2.py` | 繁体残留检测 |
| `tools\zhenggonglu.jks` | 签名库（storepass/keypass：`zgl123456`，alias：`zhenggonglu`） |
| `analysis\patch-report.json` | 每条补丁的落地状态 |
| `analysis\t2s-map.json` | 繁转简对照表（逐条可审） |
| `docs\01-逆向分析报告.md` | 结构、广告体系、自检机制、性能点 |
| `docs\02-补丁说明.md` | 每个补丁的前后对比与验证方式 |
| `docs\03-3.1.4升级说明.md` | **从 OTA 热更新包逆向出 3.1.4 Web 资源并重打包**（API 签名 / AES 密钥 / 新锚点） |
| `tools\api.js` | 复刻官方 API 客户端（Tokenparam + AES-ECB 解密） |
| `tools\decrypt_ota.js` | 解密 OTA 热更新包（AES-256-CBC） |
| `tools\apply_314.py` | 3.1.4 专用补丁脚本（全部锚点用稳定字符串定位） |
| `tools\verify_314.py` | 3.1.4 成品复核 |
| `build\` | patched / aligned / signed 中间产物 |

## 补丁清单（18 条）

| 编号 | 目标 | 效果 |
|---|---|---|
| P1 | `Sh` 广告位组件 | 全部广告位（首页信息流/开屏/播放器/评论区/游戏页）一律返回 null，并立即回调 `onUnavailable` 关掉外层弹窗 |
| P2 | `JI` 播放器广告遮罩 | 15 秒倒计时遮罩与 `PLAYER_VIEW` 广告不再渲染 |
| P3 | `nL` 播放结束推广弹窗 | 鲨鲨云 5 秒倒计时推广图弹窗消失 |
| P4 | `Iq` VIP 遮挡页 | `vip-only-frame`（VIP 抢先看 / 立即解锁）整块不再渲染 |
| P5 | `$Q` 广告拦截提示 | 「偵測到廣告攔截」弹窗不再出现 |
| P6 | iframe 事件劫持器 | 停用 `addEventListener` 包装器（原用于探测 AdBlock），减少每次监听注册的开销 |
| P7 | Sentry | DSN 置空，不再加载 378+643 两个 chunk（约 230 KB）也不再上报 |
| P8 | `ZQ` 轮询 | 停用每 2 秒一次的定时器（原会把非 App 环境重定向到官网） |
| P9 | Google Analytics | 移除 `gtag.js` 远程脚本与初始化 |
| P10 | index.html 恢复脚本 | 移除「主包加载失败 → 整页重载」的自杀式逻辑与 DSN |
| P11 | 渠道上报 | `trackAppInstall` / `trackAppOpen` 不再在启动时发请求 |
| P12 | 广告素材 | 删除 `assets/public/ads/shark-cloud-500x250.png` |
| P13 | 顶部文字广告条 | 首页顶部滚动广告条 `_y` 不再渲染 |
| P14 | 大图广告轮播 | 首页 / 游戏页 `Jp` 轮播不再渲染 |
| N1 | AndroidManifest | `android:largeHeap="true"` |
| N2 | Capacitor | `useLegacyBridge: false` |
| N3 | Capacitor | `allowNavigation` 从 `*` 收紧到自有域，阻断任意跳转 |
| P15 | `Sx()` OTA 检查器 | 停用启动时的 `/ota/get_version` 检查，不再弹「必须更新」（顺带关掉热更新与 OTA 回滚备份） |
| P16 | `wx()` 版本闸门 | 恒返回 false，init 阶段不再返回 `updateRequired` 挡整页 |
| N4 | AndroidManifest | 移除 Sentry 的 3 个启动 provider |

## 繁转简

- 范围：`res/values*/*.xml`、`assets/public/**`（js/html/json/css，含 `\uXXXX` 转义）、`smali*/**\*.smali` 的 `\uXXXX` 常量
- 工具：OpenCC `t2s` + 台湾用词表（登入→登录、資訊→信息、伺服器→服务器、重新整理→刷新…）
- 结果：**剩余繁体字符串 0**（`tools\verify_t2s.py` 复核）
- 对照表：`analysis\t2s-map.json`

## 重建

```powershell
$JAVA='C:\Program Files\Microsoft\jdk-25.0.3.9-hotspot\bin\java.exe'
$APKTOOL='C:\Users\yzx20\.dsh\tools\apktool\apktool_2.11.1.jar'
$BT='C:\Users\yzx20\AppData\Local\Android\Sdk\build-tools\34.0.0'
$PY='C:\Users\yzx20\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
$R='D:\Zhenggonglu-APK-Patch'

& $JAVA -jar $APKTOOL d -f -o "$R\work\out" "$R\original\base.apk"
& $PY "$R\tools\apply_patches.py"
& $PY "$R\tools\apply_patches2.py"
& $PY "$R\tools\apply_patches3.py"
& $PY "$R\tools\apply_patches4.py"
& $PY "$R\tools\build_t2s.py"
& $PY "$R\tools\verify_patches.py"; & $PY "$R\tools\verify_t2s.py"

& $JAVA -jar $APKTOOL b -f -o "$R\build\patched.apk" "$R\work\out"
& "$BT\zipalign.exe" -p -f 4 "$R\build\patched.apk" "$R\build\aligned.apk"
& "$BT\apksigner.bat" sign --ks "$R\tools\zhenggonglu.jks" --ks-pass pass:zgl123456 `
    --ks-key-alias zhenggonglu --v1-signing-enabled true --v2-signing-enabled true `
    --v3-signing-enabled true --out "$R\build\signed.apk" "$R\build\aligned.apk"
& "$BT\apksigner.bat" verify "$R\build\signed.apk"
& $PY "$R\tools\verify_apk.py"
```

## 发布位置

| 渠道 | 地址 |
|---|---|
| 自建服务器（国内快） | <https://lonixbox.xyz/mods/zhenggonglu/> |
| GitHub 仓库 | <https://github.com/WhiteLonelyzx/zhenggonglu-mod> |
| GitHub Release | <https://github.com/WhiteLonelyzx/zhenggonglu-mod/releases/tag/v3.0.45-mod> |
| Gitea（自建） | <https://git.lonixbox.xyz/lonix/zhenggonglu-mod> |

## 安装

签名与原版不同，**必须先卸载原版**（会清空登录态与本地下载）：

```bash
adb uninstall com.vip.cos
adb install -r Zhenggonglu_cosav_3.0.45_no-ads_sc.apk
```

## 验证状态

- [x] apktool 反编译 / 回编译成功（build=0）
- [x] zipalign `-c -p 4` 通过
- [x] apksigner v1 + v2 + v3 签名成功，`verify` 返回 0
- [x] 补丁逐条在**最终签名 APK** 内复核通过（`tools\verify_apk.py`）
- [x] 繁体残留 0（`tools\verify_t2s.py`）
- [x] 浏览器内实跑壳内网页：首页 / 视频详情页无广告位、无拦截提示、无 Sentry 请求
- [ ] 真机安装与功能验证（桌面连接的设备当前为 `unauthorized`，需在手机上点「允许 USB 调试」）

## 已知限制

1. **登录态丢失**：签名变化必须卸载重装。
2. **VIP 视频**：P4 只是不渲染遮挡页；真正播放 VIP 片源仍取决于服务端下发的播放地址与账号等级。
3. **在线线路播放**：视频解码依赖 WebView + HLS，未改动播放器内核，只去掉了广告遮罩层。
4. **热更新**：应用自带 OTA 热更新通道（`QQ` 更新弹窗）。若后续热更新拉回原版 Web 资源，补丁会被覆盖，需重新打。
5. **服务端广告**：广告内容由 `/site/adtemplate` 下发，客户端已整体不请求该接口；若服务端把广告塞进正常数据字段，仍需再补规则。