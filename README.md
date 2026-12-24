# sp-auto-coffee

**白银之城咖啡工坊自动化**

一个基于屏幕视觉识别的 Windows 自动化脚本，用于自动完成咖啡工坊玩法中的咖啡豆、杯型、配料、火候和牛奶打发流程。

> [!WARNING]
> 本项目是非官方的第三方自动化工具，与游戏开发商、发行商及任何官方平台无关。使用自动化可能违反游戏服务条款，并可能导致账号警告、限制、封禁或数据丢失。本项目仅供学习、技术研究与个人测试使用；使用前请阅读文末[免责声明](#免责声明)。

## 功能

- 启动时识别咖啡工坊菜单，支持日常营业与峰值营业两种「开始制作」按钮样式，不切换当前营业模式。
- 自动识别并循环处理 Step1 至 Step4：
  - Step1：咖啡豆与杯型；
  - Step2：基础配料、糖浆与雪顶；
  - Step3：按住 / 松开 Space 控制火候；
  - Step4：根据箭头与色块时机完成牛奶打发。
- Step1 会记录当前订单整行图标；Step2 从记录取目标，订单行尚未上移时也不会漏选。
- 只处理当前订单，不操作排队订单；默认模式结束时不自动领取奖励或重新挑战。
- 脚本退出或按 `Esc` 中止时输出本次运行耗时，便于比较不同模式的效率。

## 环境要求

- Windows 10 / 11
- Python 3.10 或更高版本
- 管理员权限：游戏和脚本需要相同权限级别，`run.bat` 会自动请求 UAC。
- 游戏为 16:9 全屏画面，仅使用主显示器。
- 运行期间保持游戏窗口在前台；脚本只会在启动时自动切换一次窗口。
- 循环模式需要 Windows OCR 中文语言包（`zh-Hans-CN`）。

## 安装依赖

在项目目录执行：

```powershell
pip install opencv-python-headless mss pyautogui numpy psutil winocr
```

如果本机有多个 Python，建议使用与 `run.bat` 相同的解释器：

```powershell
python -m pip install opencv-python-headless mss pyautogui numpy psutil winocr
```

依赖清单也保存在 [`requirements.txt`](requirements.txt) 中。

## 使用

1. 启动游戏，确认游戏为 16:9 全屏，并处于主显示器。
2. 进入咖啡工坊，选择当前营业模式并停留在对应的菜单画面（见下方示例）。
3. 请以管理员身份运行 [`run.bat`](run.bat)，或在管理员终端中使用 `python main.py` 命令启动。
4. 脚本会自动完成当前流程并循环；按 `Esc` 可随时停止。
5. 到达结算界面后程序会输出本次运行耗时（单位：秒）并退出，不会点击「领取奖励」「重新挑战」或「跳过」按钮。

### 循环领取模式：

1. 启动游戏，确认游戏为 16:9 全屏，并处于主显示器。
2. 进入咖啡工坊，选择要运行的营业模式并停留在对应菜单画面；**推荐使用「峰值营业」**（见下方示例）。
3. 请以管理员身份运行 [`run-loop.bat`](run-loop.bat)，或在管理员终端中使用 `python main.py --loop` 命令启动
4. 循环领取模式会自动消耗所有体力领取奖励；按 `Esc` 可随时停止

#### 循环领取模式规则说明：

1. 制作过程中会读取右上角金额；金额达到 `loop.amount_threshold`（默认 `25000`）会发送 Esc 打开暂停界面，点击「退出经营」并在「结束经营」弹窗中点击「确认」。如果出现「营业完成」总结界面，会先点击「点击空白处继续」再进入领奖界面。
2. 读取扣除后的右上角体力。体力大于 0 时点击「重新挑战」，体力为 0 时结束循环模式并输出总耗时。
3. 循环模式中由脚本发送的 Esc 只用于打开游戏暂停界面，不会中止脚本；用户手动按 Esc 仍会中止脚本。

金额和体力通过 Windows OCR 识别。金额达到阈值后的两次复读确认、领奖后读取扣后体力，以及各界面按钮出现后的动作等待，都可抑制过渡动画导致的误读和无效点击。配置、ROI 和点击坐标位于 [`config.json`](config.json) 的 `loop` 节；其中 `ui_action_delay_seconds` 控制按钮出现后的等待时间。

### 咖啡工坊菜单示例

**峰值营业入口**

![峰值营业的咖啡工坊菜单，右下角有「开始制作」按钮](assets/screenshots/peak-business.webp)

**日常营业入口**

![日常营业的咖啡工坊菜单，右下角有「开始制作」按钮](assets/screenshots/daily-business.webp)

`run.bat` 默认使用 `PATH` 中的本机 `python`。

运行耗时从脚本进入运行流程开始计时（包含启动等待和窗口切换），到脚本退出时结束。默认模式在结算界面退出；循环模式在体力为 0 后退出，或按 `Esc` 中止时退出。

## 配置

[`config.json`](config.json) 保存基准分辨率、目标槽位、模板路径、阈值、点击坐标和步骤配置。游戏 UI、比例或分辨率发生变化时，需要重新校准对应区域和阈值。

- 模板文件位于 [`assets/signatures/`](assets/signatures/)。

## 项目结构

```text
.
├── README.md            # 项目说明
├── main.py              # 命令行入口
├── coffee_bot.py        # 配置、视觉识别、点击与循环状态机
├── game_window.py       # 游戏窗口查找、前台切换与权限检查
├── config.json          # 步骤、模板、阈值和坐标配置
├── run.bat              # Windows 一键启动脚本
├── requirements.txt     # 依赖清单
├── assets/
│   └── signatures/      # SIFT 特征模板
└── LICENSE              # MIT License
```

## 已知限制

- 仅支持 Windows 主显示器的 16:9 全屏画面；窗口化、超宽屏或 4:3 会报错。
- 依赖当前游戏 UI 的特征和坐标；游戏更新、主题变化或分辨率变化可能导致识别失败，需要重新校准。
- 当前只在有限的关卡和营业模式下做过实机验证，不保证所有关卡、模式和账号环境都能通过。
- 不切换关卡、不切换日常/峰值营业模式；默认模式不自动领取结算奖励。
- Windows OCR 对数字的识别可能受背景、动画和分辨率影响。实机验证中曾出现金额漏读前导位和误读；当前在阈值比较前加入了复读与两次确认保护，但仍不保证每次 OCR 都正确。若需要更稳定的阈值识别，可改用固定数字模板。
- 如果从 Step2 直接启动而没有 Step1 的识别队列，Step2 会回退到第一行实时识别，仍可能在订单行过渡时漏识别。
- 自动化行为的账号合规风险由使用者自行确认；作者不保证不会触发游戏的风控或处罚机制。

## 第三方组件说明

本项目的原创代码和文档采用 [MIT License](LICENSE)。项目运行时会使用下列第三方组件；它们由各自的作者保有版权，并分别适用其许可证。本项目的 MIT License 不改变这些组件的许可条件。

### 直接依赖

以下组件与 [`requirements.txt`](requirements.txt) 对应。具体版本以实际安装结果和各组件的发行说明为准。

| 组件                                                  | 在本项目中的用途                | 许可证                                                             | 上游项目                                                        |
| ----------------------------------------------------- | ------------------------------- | ------------------------------------------------------------------ | --------------------------------------------------------------- |
| OpenCV（`opencv-python-headless` 或 `opencv-python`） | 图像处理、特征匹配与画面识别    | Apache-2.0；`opencv-python` 打包器另为 MIT                         | [opencv/opencv-python](https://github.com/opencv/opencv-python) |
| NumPy                                                 | 图像数组与数值计算              | BSD-3-Clause（分发包中还包含 0BSD、MIT、Zlib、CC0-1.0 等兼容许可） | [numpy/numpy](https://github.com/numpy/numpy)                   |
| mss                                                   | 屏幕捕获                        | MIT                                                                | [BoboTiG/python-mss](https://github.com/BoboTiG/python-mss)     |
| PyAutoGUI                                             | 鼠标与键盘输入                  | BSD-3-Clause                                                       | [asweigart/pyautogui](https://github.com/asweigart/pyautogui)   |
| psutil                                                | 进程与权限检查                  | BSD-3-Clause                                                       | [giampaolo/psutil](https://github.com/giampaolo/psutil)         |
| WinOCR                                                | 调用 Windows OCR 的 Python 封装 | MIT                                                                | [GitHub30/winocr](https://github.com/GitHub30/winocr)           |

### 运行环境与系统组件

- [Python](https://www.python.org/)：Python Software Foundation License 2.0。
- **Microsoft Windows OCR**：WinOCR 调用 Windows 自带的 `Windows.Media.Ocr` 引擎，并需要系统安装 `zh-Hans-CN` OCR 语言包。该组件属于 Windows 操作系统，遵循 Microsoft 的许可条款；本项目不随仓库分发它的代码或语言包。

### 主要传递依赖

以下组件由 pip 随直接依赖自动安装；实际安装集合可能随操作系统、Python 版本和依赖解析结果变化。

- **PyWinRT**（`winrt-runtime`、`winrt-Windows.*`）：MIT；WinOCR 所需的 Windows Runtime Python 投影，见 [pywinrt/pywinrt](https://github.com/pywinrt/pywinrt)。
- **PyAutoGUI 的依赖**：PyScreeze、PyGetWindow、PyMsgBox、MouseInfo、PyTweening、PyRect、Pyperclip、Pillow。按各项目上游 `LICENSE` 文件：PyScreeze、PyGetWindow、PyMsgBox、PyTweening、PyRect、Pyperclip 为 BSD-3-Clause；Pillow 为 MIT-CMU；**MouseInfo 为 GPL-3.0**。
- **typing_extensions**：Python Software Foundation License 2.0；PyWinRT 的依赖。

部分包在 PyPI 元数据中的许可证标注与上游许可证文本不一致；以上以各项目上游仓库的 `LICENSE` 文件为准。第三方许可证全文随对应的 pip 分发包提供（通常位于包的 `dist-info/licenses` 目录）。

> **重新分发提示：** PyAutoGUI 的传递依赖 MouseInfo 使用 GPL-3.0。通过 pip 安装使用本项目不会改变该组件的许可证；如果你重新打包或分发包含这些依赖的安装包，请自行核对并履行各组件许可证（尤其是 GPL-3.0）规定的义务。

## 免责声明

- 本项目是个人开发的开源项目，为**非官方**工具，未获得游戏开发商、发行商或任何官方平台的授权、认可或背书，也不代表其立场。
- 本项目仅用于学习、技术研究与个人自动化测试。请勿将其用于代练、商业代打、破坏游戏公平性、绕过游戏机制，或任何违反法律法规及游戏用户协议 / 服务条款的用途。
- 使用本项目可能导致游戏账号被警告、限制、封禁，或造成游戏数据丢失；使用本项目产生的一切风险由使用者自行承担。
- 游戏画面、角色、图标、UI、标识、截图等内容的版权及其他权利归原权利人所有。脚本使用的 UI 特征模板仅用于功能识别，不表示对其拥有任何权利；如权利人提出要求，相关内容会被移除。
- 本项目按“现状（AS IS）”提供，不作任何明示或默示担保，包括但不限于可用性、准确性、无错误、不侵权、适销性或特定用途适用性。
- 在任何情况下，作者或贡献者均不对因使用或无法使用本项目而产生的任何直接、间接、附带、特殊、惩罚性或后果性损害承担责任。
- 根目录的 [`LICENSE`](LICENSE)（MIT License）仅适用于本项目原创的代码和文档，不授予游戏截图、UI 素材、商标或其他第三方内容的任何使用权。
- 使用本项目或其任何部分，即表示你已阅读、理解并同意上述免责声明；如不同意，请勿使用或分发。

### English Disclaimer

This is an unofficial, fan-made automation project and is not affiliated with, endorsed by, or sponsored by the game's developer, publisher, or any official platform. It is intended for learning, technical research, and personal testing only. Using automation may violate the game's Terms of Service and may lead to account warnings, restrictions, bans, or data loss; you use this project entirely at your own risk. Game assets, screenshots, trademarks, and other third-party content remain the property of their respective owners. The software is provided "AS IS", without warranty of any kind. The MIT License applies only to the original source code and documentation in this repository and does not grant any rights to game assets or trademarks.

## License

[MIT License](LICENSE) © 2026 千

上述 MIT License 仅适用于本项目的原创代码和文档；第三方组件适用各自的许可证，详见 [第三方组件说明](#第三方组件说明)。
