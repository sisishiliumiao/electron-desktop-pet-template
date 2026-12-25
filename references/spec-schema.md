# pet-spec.json 规格口径

`pet-spec.json` 是工程唯一配置真值；状态、触发器、帧清单、锚点、方向、循环与打包参数都从这里读取，QA 与体验门禁据此校验。修改动作时先改规格，再补素材。

## 顶层字段

| 字段 | 作用 | 取值要点 |
|---|---|---|
| `schemaVersion` | 规格版本 | 工程模板固定 `v5` |
| `app` | 应用标识 | 名称、包名、版本 |
| `targets` | 目标平台 | `windows.enabled/arch`、`macos.enabled/arch`；未做的平台置 `false` |
| `character` | 角色身份 | 母版资产、名称、原型、性格、必须保留的外貌特征、画风、是否可镜像 |
| `assetPipeline` | 素材管线 | 抠图模式、后端、主体种类、背景容差、羽化、安全边距、目标占用 |
| `experience` | 体验与互动 | 主题色板、圆角、桌宠尺寸档位、互动项（图标/文案/状态/时长/好感/反馈话术） |
| `motion` | 基础运动 | 呼吸周期与幅度、挤压拉伸、随机小动作间隔 |
| `features` | 功能开关 | 透明窗、拖拽、托盘、贴边、提醒、互动、好感、文件口袋、控制台、打字反应、自主巡逻 |
| `states` | 动作状态数组 | 见下节 |
| `storage` | 持久化 | userData 目录名、文件口袋目录名 |
| `build` | 打包 | 各平台安装/便携格式、超时分钟数、是否未签名 |

### character 关键项

- `coreAsset`：独立身份母版路径，**不得指向任一运行时动画帧**。
- `preserveTraits`：逐帧生成时必须保留的外貌清单（条纹、白嘴套/胸口/四爪、眼色、鼻色、体态、尾纹）。
- `style`：照片写实保留 `preserve`；轻度卡通贴纸用默认。`subjectKind` 只决定抠图后端（照片 `photo` / 插画 `illustration`），不决定生成画风。
- `mirrorSafe`：左右方向是否可由母版镜像得到；不可镜像时左右帧各自独立生成。

### assetPipeline 参考值

```json
{
  "backgroundMode": "semantic-cutout",
  "segmentationBackend": "auto",
  "subjectKind": "photo",
  "generationBackground": "transparent-grid",
  "backgroundTolerance": 28,
  "edgeFeather": 12,
  "safeMargin": 24,
  "targetOccupancy": 0.78
}
```

## 状态（states）字段

| 字段 | 作用 | 取值要点 |
|---|---|---|
| `id` | 状态唯一标识 | 蛇形小写，如 `walk-right` |
| `triggers` | 进入该状态的触发源 | 见触发器约定；可多个 |
| `frames` | 运行帧文件名数组 | 与 `src/assets/pet/` 下文件大小写一致；不得有未被引用的孤儿帧 |
| `frameDurationMs` | 单帧时长 | 待机偏长，行走/互动偏短；整体节奏见 motion-and-states |
| `loop` | 是否循环播放 | 随机单次动作 `false`；行走/拖拽/循环互动 `true` |
| `priority` | 抢占优先级 | 数字越大越优先；高优先级可打断低优先级，恢复时回到被打断状态 |
| `interrupt` | 被打断后行为 | `resume` 恢复续播；一次性动作结束交回基态 |
| `cooldownMs` | 再次触发冷却 | 循环互动需冷却，避免反复触发 |
| `direction` | 朝向 | `neutral` / `left` / `right` |
| `anchor` | 底锚 | `{x: 0.5, y: 0.95}`：水平居中、脚底贴近画布底部 |
| `mirrorSafe` | 该状态是否可镜像 | 左右独立生成时 `false` |

## 触发器命名约定

| 前缀 | 含义 | 示例 |
|---|---|---|
| `app:` | 应用生命周期 | `app:start` |
| `ambient:` | 环境/随机自触发 | `ambient:idle`、`ambient:blink` |
| `pointer:` | 指针操作 | `pointer:tap` |
| `reminder:` | 提醒到点 | `reminder:due` |
| `window:` | 窗口/拖拽/贴边 | `window:drag`、`window:edge-snap` |
| `interaction:` | 主动互动入口 | `interaction:pet-head`、`interaction:feed-fish` |
| `internal:` | 状态机内部衔接 | `internal:stretch`、`internal:sleep`、`internal:wake` |
| `movement:` | 自主移动方向 | `movement:left`、`movement:right` |

## 互动项（experience.interactions）

每项绑定一个 `stateId`，含 `emoji`、`label`、`durationMs`、`affectionGain`、多条 `feedback` 话术。喂食类状态时长偏长（约 7 秒），摸头/逗猫偏短（约 2 秒）；同一互动的反馈话术随好感/阶段轮换，不要写死单句。

## 校验入口

- `validate-spec.mjs`：schema、触发入口、动态帧基线、条件功能开关。
- `validate-asset-links.mjs`：规格引用帧与磁盘文件一一对应，无孤儿、无缺失。
- `qa-experience.mjs`：每个状态可达、每个互动有入口、条件功能不错配、动态帧不足拦截。
