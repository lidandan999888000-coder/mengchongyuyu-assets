extends SceneTree

func _initialize() -> void:
    call_deferred("_run")

func _run() -> void:
    var packed: PackedScene = load("res://scenes/main.tscn")
    assert(packed != null, "main scene must load")
    var game: Node = packed.instantiate()
    root.add_child(game)
    await process_frame
    assert(game.animation_player != null, "rigged fox animation player must exist")
    assert(game.animation_player.has_animation("idle"), "idle clip missing")
    assert(game.animation_player.has_animation("walk"), "walk clip missing")
    assert(game.animation_player.has_animation("attack"), "attack clip missing")
    game.state.stage = 0
    game.state.coins = 30
    game.state.hunger = 50
    game.state.mood = 50
    game.state.energy = 80
    game.state.bond = 10
    game.state.growth = 95
    game._on_feed()
    assert(game.state.hunger == 76, "feeding should restore hunger")
    assert(game.state.coins == 27, "feeding should spend 3 coins")
    assert(game.state.stage == 1, "100 growth should trigger stage 1")
    game.state.growth = 315
    game._on_pet()
    assert(game.state.stage == 2, "320 growth should trigger stage 2")
    game.state.growth = 695
    game._on_pet()
    assert(game.state.stage == 3, "700 growth should trigger stage 3")
    assert(game.state.bond > 10, "petting should increase bond")
    game._on_play()
    assert(game.state.energy == 64, "playing should consume energy")
    assert(game.state.coins == 29, "playing should award coins")
    game._on_rest()
    assert(game.state.energy == 94, "resting should restore energy")
    var hunger_before_tick: int = int(game.state.hunger)
    game._tick_needs()
    assert(game.state.hunger == hunger_before_tick - 1, "needs timer should decrease hunger")
    game._save_state()
    print("GAMEPLAY_SMOKE_OK stage=", game.state.stage, " growth=", game.state.growth, " bond=", game.state.bond, " coins=", game.state.coins)
    game.queue_free()
    await process_frame
    quit()