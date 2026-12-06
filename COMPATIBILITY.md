# 兼容性与验证状态
采用 Agent Skills 的 YAML frontmatter 和按需参考文件模式：https://agentskills.io/specification 。目录名与 name 均为 yanliangwenchou。
| 宿主 | 使用方式 | 当前状态 |
|---|---|---|
| 支持 Agent Skills 的宿主（如 Claude Code / Codex 的相应环境） | 按各自官方文档导入目录 | 尚未做实际安装/运行测试 |
| 支持文件的聊天或工作环境 | 上传总入口与所需文件，按权限读取 | 尚未做端到端测试 |
| Gemini 等其他智能体环境 | 手动提供根入口与参考文件 | 尚未验证 |
| 视频/画布工具 | 交接场次、镜头、资产、预算等任务包 | 未建立原生连接 |
本包不带执行平台凭证或自动扫描脚本。不同宿主能力、权限、记忆、调度及安装路径不同；以其当前文档与实测为准。静态测试脚本见 scripts/validate.py，需要 Python 3，仅检查包结构与文件链接等，不执行模型。
