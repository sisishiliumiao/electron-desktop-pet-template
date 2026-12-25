# 门禁校验与打包交付

从素材就绪到可运行产物的固定顺序、受控构建要求和交付核验清单。

## 校验顺序（每步退出码为准，不凭目录存在猜测）

1. **全量检查**：`npm run check`
   依次跑类型检查、开发契约、规格校验、素材链接、UI QA、体验 QA、素材 QA。任一阻断项不得进入打包。
2. **单测**：`npm test`（状态抢占、计时器、拖拽、持久化、监听降级、体验、端口）。
3. **开发冒烟**：`npm run test:dev-smoke`
   隔离 userData，验证三个 renderer 握手、互动恢复、严格设置、提醒、窗口、拖拽 IPC，退出后关闭调试端口。

> 冒烟若报“三个 ready renderer 未在时限内证明”，先排查是否有旧 release 包残留进程占用单实例/托盘；清理后重跑，不要反复重启构建。

## 打包前检查

- 杀掉目标 `release/` 目录下残留的桌宠进程；不要动其他实例目录。
- 确认 `.build/activity.lock` 无活跃 PID；过期锁由构建脚本安全回收，不手工清理。
- 依赖准备：`npm run preflight` 核对 Electron 版本、`dist/version`、真实可执行文件；缓存 Electron ZIP 须与官方校验和一致。
- 构建只启动一个受控任务；`.webpack` 存在属正常，不视为冲突。

## 打包命令（Windows 优先）

| 命令 | 产物 | 用途 |
|---|---|---|
| `npm run package:win` | `release/<应用>-win32-x64-ready-to-run/`（EXE + 同目录依赖） | 本机先验收，默认路线 |
| `npm run make:win` | `release/` 下 `Setup.exe` + manifest | 安装版（Squirrel） |
| `npm run portable:win` | `release/` 下便携 ZIP | 传输压缩包 |

- macOS 在真实 Mac 上生成 DMG / ZIP；不在非 Mac 环境交叉构建。
- `package` 只做一次；Maker 用 `--skip-package` 复用结果。
- 总超时取 `pet-spec.json` 的 `build.timeoutMinutes`（默认 20 分钟），超时记录失败，不自动重启。

## 产物核验

- `release/<应用>-win32-x64-ready-to-run/` 内：EXE、`resources/app.asar`、`locales/`、运行 DLL/pak、`icon.ico` 齐全。
- 对照 `release/manifest.json` 核对 EXE 字节数与 SHA-256，实际哈希必须与清单一致。
- 进程级启动：启动 EXE 等待数秒，确认进程树存活；当前环境无法截图时只记录“进程级核验通过，真人观感待确认”。
- 打包会清掉手动放置的 `icon.ico`，需用端坐首帧重新生成多尺寸图标（见 `scripts/make_shortcut_icon.py`）。
- 桌面快捷方式：目标与工作目录都指向 ready-to-run 目录内 EXE，图标指向同目录 `icon.ico`。

## 交付纪律

- 交付**整目录**，明确说明 EXE 依赖同目录文件，不能单独拷贝 EXE 或 ZIP 替代可执行目录。
- 未签名应用须提示 Windows 可能弹安全提醒。
- 真人清单（启动/退出、托盘、左右键、互动、动作气泡、好感、拖拽、贴边、置顶、提醒、面板、条件功能、重启恢复）在真人试玩前只能写“待确认”。
- Squirrel 安装器失败不等于 package 失败：保留已成功的 package 目录；未经用户同意不得擅自改交 ZIP 或伪造清单。
