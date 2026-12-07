extends Node3D

const SAVE_PATH := "user://fox_companion_save.json"
const STAGE_NAMES := ["幼年期", "成长初期", "成长中期", "成熟伙伴"]
const STAGE_THRESHOLDS := [0, 100, 320, 700]
const MAX_STAT := 100
const OFFLINE_CAP_SECONDS := 8 * 60 * 60

@onready var fox_pivot: Node3D = $FoxPivot
@onready var fox_model: Node3D = $FoxPivot/FoxModel
@onready var animation_player: AnimationPlayer = $FoxPivot/FoxModel.find_child("AnimationPlayer", true, false)
@onready var aura: OmniLight3D = $FoxPivot/Aura
@onready var particles: GPUParticles3D = $EvolutionParticles

var state: Dictionary = {
    "stage": 0,
    "growth": 0,
    "hunger": 78,
    "mood": 82,
    "energy": 86,
    "bond": 10,
    "coins": 30,
    "last_seen": 0
}
var dragging := false
var pointer_start := Vector2.ZERO
var last_pointer := Vector2.ZERO
var touch_dragging := false
var ui_message: Label
var stage_label: Label
var growth_label: Label
var growth_bar: ProgressBar
var hunger_label: Label
var mood_label: Label
var energy_label: Label
var bond_label: Label
var coins_label: Label
var feed_button: Button
var pet_button: Button
var play_button: Button
var save_timer: Timer
var needs_timer: Timer
var action_return_timer: Timer
var evolution_tween: Tween

func _ready() -> void:
    _load_state()
    _apply_offline_time()
    $Camera3D.look_at(Vector3(0.0, 0.7, 0.0), Vector3.UP)
    _build_ui()
    _apply_stage_look()
    _refresh_ui()
    needs_timer = Timer.new()
    needs_timer.wait_time = 90.0
    needs_timer.timeout.connect(_tick_needs)
    add_child(needs_timer)
    needs_timer.start()
    action_return_timer = Timer.new()
    action_return_timer.one_shot = true
    action_return_timer.timeout.connect(func(): _play_animation("idle"))
    add_child(action_return_timer)
    if animation_player:
        print("FOX3D_READY clips=", animation_player.get_animation_list())
        _play_animation("idle")
    else:
        push_warning("Fox GLB AnimationPlayer not found")
    save_timer = Timer.new()
    save_timer.wait_time = 20.0
    save_timer.timeout.connect(_save_state)
    add_child(save_timer)
    save_timer.start()
    set_process(true)

func _process(_delta: float) -> void:
    if aura:
        aura.light_energy = 0.85 + sin(Time.get_ticks_msec() * 0.0018) * 0.12

func _notification(what: int) -> void:
    if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_APPLICATION_RESUMED:
        _save_state()

func _build_ui() -> void:
    var layer := CanvasLayer.new()
    layer.name = "GameUI"
    add_child(layer)
    var root := Control.new()
    root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    root.mouse_filter = Control.MOUSE_FILTER_PASS
    layer.add_child(root)

    var top := PanelContainer.new()
    top.set_anchors_preset(Control.PRESET_TOP_WIDE)
    top.offset_left = 22
    top.offset_top = 22
    top.offset_right = -22
    top.offset_bottom = 168
    top.add_theme_stylebox_override("panel", _panel_style(Color(0.035, 0.055, 0.10, 0.88), 22))
    root.add_child(top)
    var top_box := VBoxContainer.new()
    top_box.add_theme_constant_override("separation", 8)
    top.add_child(top_box)
    var title_row := HBoxContainer.new()
    top_box.add_child(title_row)
    var title := _label("暖心小狐狸", 30, Color(1.0, 0.88, 0.62), true)
    title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    title_row.add_child(title)
    coins_label = _label("✦ 30", 22, Color(1.0, 0.79, 0.35), true)
    title_row.add_child(coins_label)
    stage_label = _label("幼年期", 19, Color(0.94, 0.94, 1.0), true)
    top_box.add_child(stage_label)
    growth_label = _label("成长 0 / 100", 15, Color(0.79, 0.84, 0.93), false)
    top_box.add_child(growth_label)
    growth_bar = ProgressBar.new()
    growth_bar.custom_minimum_size = Vector2(0, 13)
    growth_bar.show_percentage = false
    growth_bar.max_value = 100
    growth_bar.add_theme_stylebox_override("background", _panel_style(Color(0.12, 0.15, 0.22), 8))
    growth_bar.add_theme_stylebox_override("fill", _panel_style(Color(1.0, 0.68, 0.28), 8))
    top_box.add_child(growth_bar)

    var hint := _label("轻触狐狸摸摸它 · 拖动屏幕旋转观察", 16, Color(0.94, 0.92, 0.88), true)
    hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    hint.set_anchors_preset(Control.PRESET_CENTER_TOP)
    hint.offset_left = 12
    hint.offset_top = 190
    hint.offset_right = -12
    hint.offset_bottom = 226
    root.add_child(hint)

    var bottom := PanelContainer.new()
    bottom.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
    bottom.offset_left = 18
    bottom.offset_top = -310
    bottom.offset_right = -18
    bottom.offset_bottom = -18
    bottom.add_theme_stylebox_override("panel", _panel_style(Color(0.035, 0.055, 0.10, 0.91), 24))
    root.add_child(bottom)
    var bottom_box := VBoxContainer.new()
    bottom_box.add_theme_constant_override("separation", 10)
    bottom.add_child(bottom_box)

    var stats_grid := GridContainer.new()
    stats_grid.columns = 2
    stats_grid.add_theme_constant_override("h_separation", 22)
    stats_grid.add_theme_constant_override("v_separation", 8)
    bottom_box.add_child(stats_grid)
    hunger_label = _label("🍖 饱腹 78", 17, Color(1.0, 0.86, 0.69), true)
    mood_label = _label("♡ 心情 82", 17, Color(1.0, 0.86, 0.69), true)
    energy_label = _label("☾ 精力 86", 17, Color(1.0, 0.86, 0.69), true)
    bond_label = _label("✧ 亲密 10", 17, Color(1.0, 0.86, 0.69), true)
    stats_grid.add_child(hunger_label)
    stats_grid.add_child(mood_label)
    stats_grid.add_child(energy_label)
    stats_grid.add_child(bond_label)

    ui_message = _label("今天也要和小狐狸好好相处呀。", 16, Color(0.94, 0.91, 0.82), true)
    ui_message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    bottom_box.add_child(ui_message)

    var row1 := HBoxContainer.new()
    row1.add_theme_constant_override("separation", 10)
    bottom_box.add_child(row1)
    feed_button = _button("喂食  -3星币", Color(0.25, 0.55, 0.43), _on_feed)
    pet_button = _button("摸摸陪伴", Color(0.43, 0.43, 0.70), _on_pet)
    row1.add_child(feed_button)
    row1.add_child(pet_button)
    var row2 := HBoxContainer.new()
    row2.add_theme_constant_override("separation", 10)
    bottom_box.add_child(row2)
    play_button = _button("玩耍互动", Color(0.76, 0.46, 0.25), _on_play)
    var rest_button := _button("休息一下", Color(0.28, 0.43, 0.62), _on_rest)
    row2.add_child(play_button)
    row2.add_child(rest_button)

    var footer := _label("成长会带来阶段变化 · 进度自动保存", 13, Color(0.69, 0.75, 0.86), false)
    footer.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    bottom_box.add_child(footer)

func _label(value: String, size: int, color: Color, bold: bool) -> Label:
    var node := Label.new()
    node.text = value
    node.add_theme_font_size_override("font_size", size)
    node.add_theme_color_override("font_color", color)
    if bold:
        node.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.25))
        node.add_theme_constant_override("shadow_offset_x", 1)
        node.add_theme_constant_override("shadow_offset_y", 1)
    return node

func _panel_style(color: Color, radius: int) -> StyleBoxFlat:
    var style := StyleBoxFlat.new()
    style.bg_color = color
    style.corner_radius_top_left = radius
    style.corner_radius_top_right = radius
    style.corner_radius_bottom_left = radius
    style.corner_radius_bottom_right = radius
    style.content_margin_left = 16
    style.content_margin_right = 16
    style.content_margin_top = 12
    style.content_margin_bottom = 12
    style.border_color = Color(1, 1, 1, 0.10)
    style.set_border_width_all(1)
    return style

func _button(caption: String, color: Color, callback: Callable) -> Button:
    var button := Button.new()
    button.text = caption
    button.custom_minimum_size = Vector2(0, 58)
    button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    button.add_theme_font_size_override("font_size", 17)
    button.add_theme_color_override("font_color", Color.WHITE)
    button.add_theme_stylebox_override("normal", _panel_style(color, 15))
    button.add_theme_stylebox_override("hover", _panel_style(color.lightened(0.10), 15))
    button.add_theme_stylebox_override("pressed", _panel_style(color.darkened(0.12), 15))
    button.pressed.connect(callback)
    return button

func _refresh_ui() -> void:
    var stage := int(state.stage)
    stage_label.text = "伙伴阶段 · " + STAGE_NAMES[stage]
    coins_label.text = "✦ %d" % int(state.coins)
    var next_goal: int = STAGE_THRESHOLDS[stage + 1] if stage < 3 else 1000
    var floor_goal: int = STAGE_THRESHOLDS[stage]
    growth_label.text = "成长值 %d / %d" % [int(state.growth), next_goal]
    growth_bar.value = clampf(float(int(state.growth) - floor_goal) / float(max(1, next_goal - floor_goal)) * 100.0, 0.0, 100.0)
    hunger_label.text = "🍖 饱腹 %d" % int(state.hunger)
    mood_label.text = "♡ 心情 %d" % int(state.mood)
    energy_label.text = "☾ 精力 %d" % int(state.energy)
    bond_label.text = "✧ 亲密 %d" % int(state.bond)
    feed_button.disabled = int(state.coins) < 3 or int(state.hunger) >= 98
    play_button.disabled = int(state.energy) < 12

func _on_feed() -> void:
    if int(state.coins) < 3:
        _say("星币不够啦，先陪小狐狸玩一会儿。")
        return
    if int(state.hunger) >= 98:
        _say("小狐狸已经吃饱啦，摸摸它吧。")
        return
    state.coins = int(state.coins) - 3
    state.hunger = mini(MAX_STAT, int(state.hunger) + 26)
    state.mood = mini(MAX_STAT, int(state.mood) + 8)
    state.growth = int(state.growth) + 14
    state.bond = mini(MAX_STAT, int(state.bond) + 2)
    _play_action("attack")
    _say("咔嚓咔嚓！小狐狸吃得很开心，成长 +14")
    _after_action()

func _on_pet() -> void:
    state.mood = mini(MAX_STAT, int(state.mood) + 12)
    state.bond = mini(MAX_STAT, int(state.bond) + 7)
    state.growth = int(state.growth) + 5
    state.energy = maxi(0, int(state.energy) - 2)
    _play_action("attack")
    _say("小狐狸蹭了蹭你的手，亲密度 +7")
    _after_action()

func _on_play() -> void:
    if int(state.energy) < 12:
        _say("小狐狸有点累了，让它休息一下吧。")
        return
    state.energy = maxi(0, int(state.energy) - 12)
    state.hunger = maxi(0, int(state.hunger) - 6)
    state.mood = mini(MAX_STAT, int(state.mood) + 18)
    state.bond = mini(MAX_STAT, int(state.bond) + 4)
    state.growth = int(state.growth) + 18
    state.coins = int(state.coins) + 2
    _play_action("walk", 3.0)
    _say("你们玩了一场追逐游戏！成长 +18，星币 +2")
    _after_action()

func _on_rest() -> void:
    state.energy = mini(MAX_STAT, int(state.energy) + 30)
    state.mood = mini(MAX_STAT, int(state.mood) + 4)
    _play_animation("idle")
    _say("小狐狸蜷起来休息，精力恢复了。")
    _after_action()

func _after_action() -> void:
    _check_evolution()
    _refresh_ui()
    _save_state()

func _check_evolution() -> void:
    var old_stage := int(state.stage)
    while int(state.stage) < 3 and int(state.growth) >= STAGE_THRESHOLDS[int(state.stage) + 1]:
        state.stage = int(state.stage) + 1
    if int(state.stage) > old_stage:
        _apply_stage_look()
        particles.emitting = false
        particles.restart()
        particles.emitting = true
        if evolution_tween and evolution_tween.is_running():
            evolution_tween.kill()
        evolution_tween = create_tween()
        evolution_tween.tween_property(fox_pivot, "scale", Vector3.ONE * 1.16, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
        evolution_tween.tween_property(fox_pivot, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_SINE)
        _say("✨ 成长突破！小狐狸进入%s！" % STAGE_NAMES[int(state.stage)])

func _apply_stage_look() -> void:
    var stage := int(state.stage)
    var colors := [Color(1.0, 0.68, 0.35), Color(1.0, 0.48, 0.22), Color(0.45, 0.78, 1.0), Color(0.72, 0.55, 1.0)]
    aura.light_color = colors[stage]
    aura.omni_range = 3.0 + float(stage) * 0.8
    aura.light_energy = 0.8 + float(stage) * 0.25
    fox_model.scale = Vector3.ONE * (0.25 + float(stage) * 0.012)

func _say(message: String) -> void:
    ui_message.text = message

func _play_action(name: String, duration: float = 2.4) -> void:
    _play_animation(name)
    action_return_timer.start(duration)

func _tick_needs() -> void:
    state.hunger = maxi(0, int(state.hunger) - 1)
    state.mood = maxi(0, int(state.mood) - (2 if int(state.hunger) < 30 else 1))
    if int(state.energy) < 20:
        state.mood = maxi(0, int(state.mood) - 1)
    _refresh_ui()
    _save_state()

func _play_animation(name: String) -> void:
    if not animation_player:
        return
    if animation_player.has_animation(name):
        animation_player.play(name)
    elif animation_player.has_animation("idle"):
        animation_player.play("idle")

func _unhandled_input(event: InputEvent) -> void:
    if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
        if event.pressed:
            dragging = true
            pointer_start = event.position
            last_pointer = event.position
        elif dragging:
            dragging = false
            if pointer_start.distance_to(event.position) < 12.0:
                _on_pet()
    elif event is InputEventMouseMotion and dragging:
        var delta: Vector2 = event.position - last_pointer
        fox_pivot.rotate_y(delta.x * 0.009)
        last_pointer = event.position
    elif event is InputEventScreenTouch:
        if event.pressed:
            touch_dragging = true
            pointer_start = event.position
            last_pointer = event.position
        elif touch_dragging:
            touch_dragging = false
            if pointer_start.distance_to(event.position) < 14.0:
                _on_pet()
    elif event is InputEventScreenDrag and touch_dragging:
        var delta: Vector2 = event.position - last_pointer
        fox_pivot.rotate_y(delta.x * 0.009)
        last_pointer = event.position

func _load_state() -> void:
    if not FileAccess.file_exists(SAVE_PATH):
        return
    var file := FileAccess.open(SAVE_PATH, FileAccess.READ)
    if file == null:
        return
    var parsed: Variant = JSON.parse_string(file.get_as_text())
    file.close()
    if parsed is Dictionary:
        for key in state.keys():
            if parsed.has(key):
                state[key] = parsed[key]
    state.stage = clampi(int(state.stage), 0, 3)
    for key in ["hunger", "mood", "energy", "bond"]:
        state[key] = clampi(int(state[key]), 0, MAX_STAT)
    state.growth = maxi(0, int(state.growth))
    state.coins = maxi(0, int(state.coins))

func _save_state() -> void:
    state.last_seen = int(Time.get_unix_time_from_system())
    var file := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
    if file:
        file.store_string(JSON.stringify(state))
        file.close()

func _apply_offline_time() -> void:
    var now := int(Time.get_unix_time_from_system())
    var previous := int(state.last_seen)
    if previous <= 0 or now <= previous:
        state.last_seen = now
        return
    var elapsed := mini(now - previous, OFFLINE_CAP_SECONDS)
    var hours := float(elapsed) / 3600.0
    state.hunger = maxi(0, int(state.hunger) - int(hours * 3.0))
    state.mood = maxi(0, int(state.mood) - int(hours * 2.0))
    state.energy = mini(MAX_STAT, int(state.energy) + int(hours * 5.0))
    state.last_seen = now