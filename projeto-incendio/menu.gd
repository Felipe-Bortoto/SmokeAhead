extends Node2D

const MAX_VOLUME := 10

# Referência aos autoloads
var _global: Node
var _audio: Node

# Volumes atuais (0 a 10) e último volume não-nulo para restaurar ao desmutar
var _volumes: Dictionary = {"musica": MAX_VOLUME, "sfx": MAX_VOLUME}
var _prev_volumes: Dictionary = {"musica": MAX_VOLUME, "sfx": MAX_VOLUME}
var _hover_stack: Dictionary = {"musica": 0, "sfx": 0}
var _dragging_canal: String = ""
var _drag_moved: bool = false

# Estilos reutilizáveis das stacks
var _style_on: StyleBoxFlat
var _style_off: StyleBoxFlat
var _style_hover_on: StyleBoxFlat
var _style_hover_off: StyleBoxFlat

# Referências aos nós de UI
@onready var btn_jogar = $UI/Center/PainelPrincipal/Margin/VBox/BtnJogar
@onready var painel_dificuldade = $UI/Center/PainelPrincipal/Margin/VBox/PainelDificuldade
@onready var btn_musica_mute: Button = $UI/Center/PainelPrincipal/Margin/VBox/PainelAudio/MarginAudio/VBoxAudio/LinhaMusica/BtnMusicaMute
@onready var barra_musica: HBoxContainer = $UI/Center/PainelPrincipal/Margin/VBox/PainelAudio/MarginAudio/VBoxAudio/LinhaMusica/BarraMusica
@onready var label_vol_musica: Label = $UI/Center/PainelPrincipal/Margin/VBox/PainelAudio/MarginAudio/VBoxAudio/LinhaMusica/LabelVolMusica
@onready var btn_sfx_mute: Button = $UI/Center/PainelPrincipal/Margin/VBox/PainelAudio/MarginAudio/VBoxAudio/LinhaSFX/BtnSFXMute
@onready var barra_sfx: HBoxContainer = $UI/Center/PainelPrincipal/Margin/VBox/PainelAudio/MarginAudio/VBoxAudio/LinhaSFX/BarraSFX
@onready var label_vol_sfx: Label = $UI/Center/PainelPrincipal/Margin/VBox/PainelAudio/MarginAudio/VBoxAudio/LinhaSFX/LabelVolSFX


func _ready() -> void:
	_global = get_node("/root/Global")
	_audio = get_node("/root/AudioManager")

	_criar_estilos_stacks()
	_conectar_barra_audio(barra_musica, btn_musica_mute, "musica")
	_conectar_barra_audio(barra_sfx, btn_sfx_mute, "sfx")

	# Carrega configurações salvas de volume
	if _global.has_meta("vol_musica"):
		_volumes["musica"] = clampi(int(_global.get_meta("vol_musica")), 0, MAX_VOLUME)
		if _volumes["musica"] > 0:
			_prev_volumes["musica"] = _volumes["musica"]
	if _global.has_meta("vol_sfx"):
		_volumes["sfx"] = clampi(int(_global.get_meta("vol_sfx")), 0, MAX_VOLUME)
		if _volumes["sfx"] > 0:
			_prev_volumes["sfx"] = _volumes["sfx"]

	_atualizar_ui_volume()
	_aplicar_volumes()


# ─── Fluxo Jogar -> Dificuldades ──────────────────────────────────────────────

func _on_btn_jogar_pressed() -> void:
	painel_dificuldade.visible = not painel_dificuldade.visible
	if painel_dificuldade.visible:
		btn_jogar.text = "v DIFICULDADE v"
	else:
		btn_jogar.text = "> JOGAR <"


func _on_btn_facil_pressed() -> void:
	_global.aplicar_dificuldade("facil")
	get_tree().change_scene_to_file("res://Jogo.tscn")


func _on_btn_medio_pressed() -> void:
	_global.aplicar_dificuldade("medio")
	get_tree().change_scene_to_file("res://Jogo.tscn")


func _on_btn_dificil_pressed() -> void:
	_global.aplicar_dificuldade("dificil")
	get_tree().change_scene_to_file("res://Jogo.tscn")


func _on_btn_insano_pressed() -> void:
	_global.aplicar_dificuldade("insano")
	get_tree().change_scene_to_file("res://Jogo.tscn")


# ─── Controles de Volume (barra com 10 stacks) ───────────────────────────────

func _criar_estilos_stacks() -> void:
	_style_on = _fazer_estilo_stack(Color(0.95, 0.68, 0.18, 1.0), Color(1.0, 0.9, 0.5, 1.0))
	_style_off = _fazer_estilo_stack(Color(0.14, 0.1, 0.08, 1.0), Color(0.38, 0.27, 0.17, 1.0))
	_style_hover_on = _fazer_estilo_stack(Color(1.0, 0.8, 0.3, 1.0), Color(1.0, 1.0, 0.85, 1.0))
	_style_hover_off = _fazer_estilo_stack(Color(0.32, 0.23, 0.15, 1.0), Color(0.9, 0.72, 0.35, 1.0))


func _fazer_estilo_stack(bg: Color, border: Color) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_width_left = 1
	sb.border_width_top = 1
	sb.border_width_right = 1
	sb.border_width_bottom = 1
	sb.border_color = border
	sb.anti_aliasing = false
	return sb


func _conectar_barra_audio(barra: HBoxContainer, btn_mute: Button, canal: String) -> void:
	barra.gui_input.connect(_on_barra_gui_input.bind(barra, canal))
	barra.mouse_exited.connect(_on_barra_mouse_exited.bind(canal))
	btn_mute.pressed.connect(_on_btn_mute_pressed.bind(canal))


func _stack_index_from_pos(barra: HBoxContainer, pos_x: float, allow_zero: bool) -> int:
	if allow_zero and pos_x <= 2.0:
		return 0
	var stacks := barra.get_children()
	for i in range(stacks.size()):
		var stack := stacks[i] as Control
		if pos_x <= stack.position.x + stack.size.x:
			return i + 1
	return MAX_VOLUME


func _on_barra_gui_input(event: InputEvent, barra: HBoxContainer, canal: String) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_dragging_canal = canal
			_drag_moved = false
			var novo_vol := _stack_index_from_pos(barra, event.position.x, false)
			if novo_vol == 1 and _volumes[canal] == 1:
				novo_vol = 0
			_definir_volume(canal, novo_vol, canal == "sfx")
		else:
			if _dragging_canal == canal and _drag_moved and canal == "sfx" and _volumes[canal] > 0:
				_audio.play_sfx_ponto()
			if _dragging_canal == canal:
				_dragging_canal = ""
				_drag_moved = false
				if not Rect2(Vector2.ZERO, barra.size).has_point(event.position):
					_hover_stack[canal] = 0
					_atualizar_ui_volume()

	elif event is InputEventMouseMotion:
		var hover_idx := _stack_index_from_pos(barra, event.position.x, false)
		if _hover_stack[canal] != hover_idx:
			_hover_stack[canal] = hover_idx
			_atualizar_ui_volume()

		if _dragging_canal == canal and (event.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
			var novo_vol := _stack_index_from_pos(barra, event.position.x, true)
			if novo_vol != _volumes[canal]:
				_drag_moved = true
				_definir_volume(canal, novo_vol, false)


func _on_barra_mouse_exited(canal: String) -> void:
	if _hover_stack[canal] != 0:
		_hover_stack[canal] = 0
		_atualizar_ui_volume()


func _on_btn_mute_pressed(canal: String) -> void:
	var novo_vol := 0
	if _volumes[canal] == 0:
		novo_vol = _prev_volumes[canal] if _prev_volumes[canal] > 0 else 5
	_definir_volume(canal, novo_vol, canal == "sfx")


func _definir_volume(canal: String, valor: int, tocar_preview_sfx: bool) -> void:
	var clamped := clampi(valor, 0, MAX_VOLUME)
	if clamped > 0:
		_prev_volumes[canal] = clamped
	_volumes[canal] = clamped
	_atualizar_ui_volume()
	_aplicar_volumes()
	if tocar_preview_sfx and clamped > 0:
		_audio.play_sfx_ponto()


func _atualizar_ui_volume() -> void:
	_atualizar_barra(barra_musica, label_vol_musica, _volumes["musica"], _hover_stack["musica"])
	_atualizar_barra(barra_sfx, label_vol_sfx, _volumes["sfx"], _hover_stack["sfx"])


func _atualizar_barra(barra: HBoxContainer, label_vol: Label, vol: int, hover_idx: int) -> void:
	label_vol.text = str(vol)
	var stacks := barra.get_children()
	for i in range(stacks.size()):
		var stack := stacks[i] as Panel
		var idx := i + 1
		var ativo := idx <= vol
		var em_hover := hover_idx > 0 and idx <= hover_idx
		if ativo:
			stack.add_theme_stylebox_override("panel", _style_hover_on if em_hover else _style_on)
		else:
			stack.add_theme_stylebox_override("panel", _style_hover_off if em_hover else _style_off)


func _aplicar_volumes() -> void:
	var vol_musica: int = _volumes["musica"]
	var vol_sfx: int = _volumes["sfx"]
	_global.set_meta("vol_musica", vol_musica)
	_global.set_meta("vol_sfx", vol_sfx)

	var db_musica: float = linear_to_db(float(vol_musica) / float(MAX_VOLUME)) if vol_musica > 0 else -80.0
	var db_sfx: float = linear_to_db(float(vol_sfx) / float(MAX_VOLUME)) if vol_sfx > 0 else -80.0

	_audio.set_music_volume(db_musica)
	_audio.set_sfx_volume(db_sfx)
