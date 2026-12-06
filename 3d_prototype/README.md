# 3D 萌宠物语 — GPU 渲染验证原型

此目录是独立的 3D 技术验证区，不覆盖现有 2D Godot 游戏与原始素材。

## 第一阶段目标
- 用 Blender Python 自动生成一个风格化狐狸棚拍场景。
- 在 Kaggle T4 x2 环境枚举 Cycles GPU 设备。
- 分别用 GPU 0、GPU 1 和双 GPU 渲染，记录设备名与耗时。
- 输出 `.blend` 工程、PNG 预览和 `gpu_render_report.json`。

## 重要边界
Box 当前没有 NVIDIA GPU，也未安装 Blender；它负责工程、脚本和文件管理。Blender 渲染必须在真正分配到 T4 的 Kaggle 会话内执行。Kaggle 目前页面曾出现 Draft Session 启动，但保存草稿时报 `ConcurrencyViolation`，且公开 Logs 仍显示旧版本取消；因此尚未确认 GPU 设备可用。

运行方式（在有 Blender + Kaggle GPU 的 Notebook 环境）：
`blender -b --python fox_gpu_render_probe.py`
[exit status 0]