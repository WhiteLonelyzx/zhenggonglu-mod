# 构建与验证

## 依赖

| 工具 | 路径 |
|---|---|
| JDK | `C:\Program Files\Microsoft\jdk-25.0.3.9-hotspot\bin\java.exe` |
| apktool 2.11.1 | `C:\Users\yzx20\.dsh\tools\apktool\apktool_2.11.1.jar` |
| build-tools 34.0.0 | `C:\Users\yzx20\AppData\Local\Android\Sdk\build-tools\34.0.0` |
| Python 3.12 | DSH 自带运行时 |
| OpenCC | `pip install opencc-python-reimplemented` |

## 全流程

```powershell
$JAVA='C:\Program Files\Microsoft\jdk-25.0.3.9-hotspot\bin\java.exe'
$APKTOOL='C:\Users\yzx20\.dsh\tools\apktool\apktool_2.11.1.jar'
$BT='C:\Users\yzx20\AppData\Local\Android\Sdk\build-tools\34.0.0'
$PY='C:\Users\yzx20\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
$R='D:\Zhenggonglu-APK-Patch'

# 1. 反编译
& $JAVA -jar $APKTOOL d -f -o "$R\work\out" "$R\original\base.apk"

# 2. 打补丁（顺序不可换：P1~P6 先于繁转简，否则改不到原文）
& $PY "$R\tools\apply_patches.py"
& $PY "$R\tools\apply_patches2.py"
& $PY "$R\tools\apply_patches3.py"
& $PY "$R\tools\apply_patches4.py"

# 3. 繁转简
& $PY "$R\tools\build_t2s.py"

# 4. 校验（这一步不过就别往下走）
& $PY "$R\tools\verify_patches.py"
& $PY "$R\tools\verify_t2s.py"
& 'C:\Users\yzx20\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe' --check "$R\work\out\assets\public\static\js\main.9401c36a.js"

# 5. 回编译 + 对齐 + 签名
& $JAVA -jar $APKTOOL b -f -o "$R\build\patched.apk" "$R\work\out"
& "$BT\zipalign.exe" -p -f 4 "$R\build\patched.apk" "$R\build\aligned.apk"
& "$BT\apksigner.bat" sign --ks "$R\tools\zhenggonglu.jks" --ks-pass pass:zgl123456 `
    --ks-key-alias zhenggonglu --v1-signing-enabled true --v2-signing-enabled true `
    --v3-signing-enabled true --out "$R\build\signed.apk" "$R\build\aligned.apk"
& "$BT\apksigner.bat" verify "$R\build\signed.apk"

# 6. 从成品 APK 里再核一遍
& $PY "$R\tools\verify_apk.py"
```

## 浏览器里实测壳内网页

壳内网页是 React SPA，桌面上直接开会被「不支援该平台」挡住（UA 判定）。
`tools/testserver.js` 起本地服务并注入 Android UA：

```powershell
& $NODE "$R\tools\testserver.js"     # http://localhost:47822/index.html
```

## 顺序上的坑

1. **必须先打补丁再做繁转简**。繁转简会把 JS 里的 `\uXXXX` 重写，
   之后补丁脚本的字符串锚点就匹配不上了。
2. **繁转简的 `\uXXXX` 必须成组取**（`(?:\\u[0-9a-fA-F]{4})+`）。
   逐字取的话 OpenCC 看不到词，`回覆` 会被当单字跑，结果是「回覆」漏转。
3. **`Sh` 不能简单 `return null`**。它外面包着弹窗 `Wv`，弹窗的关闭靠 `onUnavailable` 回调；
   要先异步回调再返回 null，否则留一块黑遮罩。
4. **改完 JS 必须 `node --check`**。整个 bundle 是单文件，一个语法错就是全白屏。
5. `work/out` 里的 `*.orig` 备份要**移出** APK 树，否则会被 apktool 打进包里。
