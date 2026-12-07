# 暖心小狐狸 3D 宠物养成

Godot 4.7.2 独立竖屏项目。包含真实绑定骨骼的 Fox.glb、触屏旋转、轻触抚摸、喂食、玩耍、休息、饱腹/心情/精力/亲密度、星币、成长阶段、进化光环与粒子反馈、本地 JSON 自动存档和离线状态衰减。

## 运行
使用 Godot 4.7.2 打开本目录的 project.godot。

## 测试
`godot --headless --editor --path . --quit`
`godot --headless --path . --script res://tests/gameplay_smoke.gd`

## Android 测试包
已使用 Godot 4.7.2 导出 `builds/FoxPet3D.apk`（arm64-v8a，Android 7.0+），APK 压缩完整性与 v2/v3 签名验证通过。尚未在实体手机上安装验证。

## 注意
当前成长阶段逻辑已实现，但仍使用同一只 3D 狐狸模型，阶段外观由光环和比例反馈区分。四套独立 3D 进化形态、更多动作、家园、音效及 Android 性能优化仍待开发。原 2D 项目未修改。