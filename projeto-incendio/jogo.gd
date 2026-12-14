extends Node2D

const FogoScene = preload("res://Fogo.tscn")
const TEX_HEART_FULL = preload("res://HUDAssets/heart_pixel.png")
const TEX_HEART_EMPTY = preload("res://HUDAssets/heart_empty.png")
const FONT_PIXEL = preload("res://HUDAssets/PressStart2P-Regular.ttf")

# Dimensões reais do cenário (TileMapLayer Chao: 72x40.5 tiles de 16px)
const MAP_SIZE := Vector2(1152.0, 648.0)
# Margens de segurança para o spawn (pixels desde a borda visível)
const SPAWN_MARGIN := 48.0
const HUD_TOP_HEIGHT := 76.0

@onready var spawn_timer: Timer = $SpawnTimer
@onready var camera: Camera2D = $Camera2D
# Referências à HUD pixel art
@onready var hud_pontos: Label = $HUD/HUDContainer/Layout/PainelPontos/MarginPontos/LabelPontos
@onready var hud_coracoes: HBoxContainer = $HUD/HUDContainer/Layout/PainelVidas/MarginVidas/Coracoes

# Referência ao autoload — acessado via get_node para evitar erro de análise estática
var _global: Node


func _ready() -> void:
	_global = get_node("/root/Global")

	_atualizar_camera()
	get_viewport().size_changed.connect(_atualizar_camera)

	# Reseta stats para cada partida
	_global.pontos = 0
	_global.vidas = 3
	_atualizar_hud()

	# Configura o timer de spawn conforme a dificuldade
	spawn_timer.wait_time = _global.get_spawn_interval()
	spawn_timer.timeout.connect(_on_spawn_timer_timeout)
	spawn_timer.start()


func _atualizar_camera() -> void:
	var vp_size: Vector2 = get_viewport_rect().size
	if vp_size.x <= 0.0 or vp_size.y <= 0.0:
		return
	var zoom_factor: float = maxf(vp_size.x / MAP_SIZE.x, vp_size.y / MAP_SIZE.y)
	camera.position = MAP_SIZE * 0.5
	camera.zoom = Vector2(zoom_factor, zoom_factor)


func _get_spawn_rect() -> Rect2:
	var vp_size: Vector2 = get_viewport_rect().size
	var zoom_factor: float = maxf(camera.zoom.x, 0.001)
	var visible_size: Vector2 = vp_size / zoom_factor
	var visible_rect := Rect2(camera.position - visible_size * 0.5, visible_size)
	var safe_rect := visible_rect.intersection(Rect2(Vector2.ZERO, MAP_SIZE))
	if not safe_rect.has_area():
		safe_rect = Rect2(Vector2.ZERO, MAP_SIZE)

	var top_margin: float = maxf(SPAWN_MARGIN, HUD_TOP_HEIGHT / zoom_factor + 20.0)
	var min_x: float = safe_rect.position.x + SPAWN_MARGIN
	var max_x: float = safe_rect.end.x - SPAWN_MARGIN
	var min_y: float = safe_rect.position.y + top_margin
	var max_y: float = safe_rect.end.y - SPAWN_MARGIN

	if min_x > max_x:
		min_x = safe_rect.get_center().x
		max_x = min_x
	if min_y > max_y:
		min_y = safe_rect.get_center().y
		max_y = min_y

	return Rect2(min_x, min_y, max_x - min_x, max_y - min_y)


func _on_spawn_timer_timeout() -> void:
	# Spawna a quantidade de fogos configurada pela dificuldade
	for _i in range(_global.fogos_por_spawn):
		_spawnar_fogo()


func _spawnar_fogo() -> void:
	var fogo: Area2D = FogoScene.instantiate() as Area2D

	# Define o tempo de vida ANTES de add_child()
	fogo.life_time = _global.get_fire_lifetime()

	# Posição aleatória dentro da interseção entre cenário e área visível
	var spawn_rect: Rect2 = _get_spawn_rect()
	fogo.position = Vector2(
		randf_range(spawn_rect.position.x, spawn_rect.end.x),
		randf_range(spawn_rect.position.y, spawn_rect.end.y)
	)

	# Conecta os sinais
	fogo.fogo_apagado.connect(_on_fogo_apagado)
	fogo.fogo_nao_apagado.connect(_on_fogo_nao_apagado)

	add_child(fogo)


func _on_fogo_apagado() -> void:
	_global.pontos += 1
	_atualizar_hud()
	_animar_ponto_ganho()
	# Efeito sonoro de ponto ganho
	get_node("/root/AudioManager").play_sfx_ponto()


func _animar_ponto_ganho() -> void:
	# Efeito de pop/pulso no contador
	hud_pontos.pivot_offset = hud_pontos.size / 2.0
	var tween_pop := create_tween()
	tween_pop.tween_property(hud_pontos, "scale", Vector2(1.2, 1.2), 0.08).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween_pop.tween_property(hud_pontos, "scale", Vector2.ONE, 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)

	# Indicador flutuante "+1"
	var plus_one := Label.new()
	plus_one.text = "+1"
	plus_one.add_theme_font_override("font", FONT_PIXEL)
	plus_one.add_theme_font_size_override("font_size", 14)
	plus_one.add_theme_color_override("font_color", Color(0.35, 1.0, 0.45, 1.0))
	plus_one.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 1.0))
	plus_one.add_theme_constant_override("shadow_offset_x", 2)
	plus_one.add_theme_constant_override("shadow_offset_y", 2)
	plus_one.mouse_filter = Control.MOUSE_FILTER_IGNORE

	$HUD.add_child(plus_one)

	var start_pos := hud_pontos.global_position + Vector2(randf_range(10.0, 40.0), 24.0)
	plus_one.global_position = start_pos

	var tween := create_tween()
	tween.set_parallel(true)
	tween.tween_property(plus_one, "position:y", start_pos.y - 28.0, 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(plus_one, "modulate:a", 0.0, 0.55).set_ease(Tween.EASE_IN)
	tween.chain().tween_callback(plus_one.queue_free)


func _on_fogo_nao_apagado() -> void:
	_global.vidas -= 1
	_atualizar_hud()
	# Efeito sonoro de vida perdida
	get_node("/root/AudioManager").play_sfx_vida_perdida()
	if _global.vidas <= 0:
		_game_over()


func _atualizar_hud() -> void:
	# Atualiza label de pontuação
	hud_pontos.text = "PONTOS: %d" % _global.pontos

	# Atualiza corações (cheio vs vazio)
	var coracoes: Array[Node] = hud_coracoes.get_children()
	for i in range(coracoes.size()):
		if coracoes[i] is TextureRect:
			coracoes[i].texture = TEX_HEART_FULL if i < _global.vidas else TEX_HEART_EMPTY


func _game_over() -> void:
	spawn_timer.stop()
	# Remove todos os fogos restantes
	for child in get_children():
		if child is Area2D:
			child.queue_free()
	# Vai para a tela de Game Over
	get_tree().change_scene_to_file("res://GameOver.tscn")
