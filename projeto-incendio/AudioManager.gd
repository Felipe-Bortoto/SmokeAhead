extends Node

## AudioManager — Autoload persistente entre cenas
## Música de fundo original estilo 8-bit e efeitos sonoros sintetizados.

# ─────────────────────────────────────────────
# Constantes de síntese
# ─────────────────────────────────────────────
const SAMPLE_RATE  := 44100
const BPM          := 148.0
const BEAT         := 60.0 / BPM   # duração de 1 semínima em segundos
const VOLUME_SCALE := 0.5          # Redução de 50% no volume geral (música e SFX)
const MUTE_DB      := -80.0

# Frequências das notas (Hz)
const NOTE: Dictionary = {
	"C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23,
	"G4": 392.00, "A4": 440.00, "Bb4": 466.16, "B4": 493.88,
	"C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46,
	"G5": 783.99, "A5": 880.00, "B5": 987.77, "C6": 1046.50,
	"G3": 196.00, "A3": 220.00, "B3": 246.94, "C3": 130.81,
	"REST": 0.0
}

# ─────────────────────────────────────────────
# Melodia original estilo 8-bit (não é o Mario)
# Formato: [nota, duração_em_beats]
# ─────────────────────────────────────────────
const MELODY: Array = [
	# === Introdução ===
	["C5", 0.5], ["E5", 0.5], ["G5", 0.5], ["E5", 0.5],
	["C5", 0.5], ["G4", 0.5], ["A4", 1.0],
	["F4", 0.5], ["A4", 0.5], ["C5", 0.5], ["A4", 0.5],
	["F4", 0.5], ["C4", 0.5], ["D4", 1.0],

	# === Frase A ===
	["G4", 0.5], ["G4", 0.25], ["A4", 0.25], ["G4", 0.5], ["E4", 0.5],
	["C5", 0.5], ["B4", 0.5], ["A4", 1.0],
	["F4", 0.5], ["F4", 0.25], ["G4", 0.25], ["F4", 0.5], ["D4", 0.5],
	["Bb4", 0.5], ["A4", 0.5], ["G4", 1.0],

	# === Frase B (ponte) ===
	["E5", 0.5], ["D5", 0.5], ["C5", 0.5], ["REST", 0.25], ["E5", 0.25],
	["F5", 0.5], ["E5", 0.5], ["D5", 1.0],
	["D5", 0.5], ["C5", 0.5], ["B4", 0.5], ["REST", 0.25], ["D5", 0.25],
	["E5", 0.5], ["D5", 0.5], ["C5", 1.0],

	# === Frase C (clímax) ===
	["G5", 0.5], ["F5", 0.25], ["E5", 0.25], ["G5", 0.5], ["A5", 0.5],
	["C6", 1.0], ["REST", 0.5], ["A5", 0.5],
	["G5", 0.5], ["E5", 0.5], ["C5", 0.5], ["E5", 0.5],
	["G5", 2.0],

	# === Conclusão ===
	["E5", 0.5], ["C5", 0.5], ["G4", 0.5], ["C5", 0.5],
	["E5", 0.5], ["G5", 0.5], ["C6", 1.5],
	["REST", 0.5], ["G5", 0.5], ["E5", 0.5], ["C5", 0.5],
	["G4", 2.0],
]

# ─────────────────────────────────────────────
# Nodes de áudio
# ─────────────────────────────────────────────
var _music_player:  AudioStreamPlayer
var _music_playing: bool = false


func _ready() -> void:
	_music_player = AudioStreamPlayer.new()
	_music_player.name = "MusicPlayer"
	_music_player.bus  = "Master"
	_music_player.volume_db = linear_to_db(VOLUME_SCALE)
	add_child(_music_player)
	play_music()


# ─────────────────────────────────────────────
# Música — inicia uma única vez, persiste entre cenas
# ─────────────────────────────────────────────
func play_music() -> void:
	if _music_playing:
		return
	_music_playing = true

	var stream := _build_music_stream()
	_music_player.stream = stream
	_music_player.play()

	if not _music_player.finished.is_connected(_on_music_finished):
		_music_player.finished.connect(_on_music_finished)


func _on_music_finished() -> void:
	_music_player.play()


func stop_music() -> void:
	_music_playing = false
	_music_player.stop()


# ─────────────────────────────────────────────
# Controle de volume (chamado pelo menu)
# ─────────────────────────────────────────────
# Volume dos SFX em dB (-80 = mudo, linear_to_db(VOLUME_SCALE) = máximo)
var _sfx_volume_db: float = linear_to_db(VOLUME_SCALE)

func set_music_volume(db: float) -> void:
	_music_player.volume_db = MUTE_DB if db <= MUTE_DB else db + linear_to_db(VOLUME_SCALE)

func set_sfx_volume(db: float) -> void:
	_sfx_volume_db = MUTE_DB if db <= MUTE_DB else db + linear_to_db(VOLUME_SCALE)


# ─────────────────────────────────────────────
# SFX: ganhou ponto 🏆
# Arpejo ascendente 8-bit (C5 → E5 → G5 → C6)
# ─────────────────────────────────────────────
func play_sfx_ponto() -> void:
	var freqs  := [523.25, 659.25, 783.99, 1046.50]   # C5 E5 G5 C6
	var note_d := 0.08
	var gap    := 0.02
	var total  := (note_d + gap) * freqs.size()
	var samples := int(SAMPLE_RATE * total)
	var data    := PackedFloat32Array()
	data.resize(samples)

	for i in range(samples):
		var t: float        = float(i) / SAMPLE_RATE
		var seg_idx: int    = int(t / (note_d + gap))
		if seg_idx >= freqs.size():
			data[i] = 0.0
			continue
		var t_in_seg: float = fmod(t, note_d + gap)
		if t_in_seg > note_d:
			data[i] = 0.0
			continue

		var freq: float   = freqs[seg_idx]
		var phase: float  = TAU * freq * t_in_seg
		var square: float = 1.0 if sin(phase) >= 0.0 else -1.0

		var env: float
		if t_in_seg < 0.01:
			env = t_in_seg / 0.01
		else:
			env = exp(-6.0 * (t_in_seg - 0.01))

		data[i] = square * env * 0.4

	_play_sfx_from_data(data, _sfx_volume_db + 1.5)


# ─────────────────────────────────────────────
# SFX: vida perdida 💔
# Dois tons descendentes graves (doom-tone)
# ─────────────────────────────────────────────
func play_sfx_vida_perdida() -> void:
	var total   := 0.7
	var samples := int(SAMPLE_RATE * total)
	var data    := PackedFloat32Array()
	data.resize(samples)

	# Parte 1: tom agudo rápido (0.0–0.15s)
	var p1_end := 0.15
	# Parte 2: tom descendente grave (0.18s–0.70s)
	var p2_start := 0.18

	for i in range(samples):
		var t: float = float(i) / SAMPLE_RATE
		var sample: float = 0.0

		if t < p1_end:
			# Bipe curto agudo
			var freq: float = 660.0
			var env: float  = exp(-8.0 * t)
			sample = sin(TAU * freq * t) * env * 0.6

		elif t >= p2_start:
			# Glissando descendente: 440Hz → 110Hz
			var progress: float = (t - p2_start) / (total - p2_start)
			var freq: float     = lerp(440.0, 110.0, progress)
			# Onda quadrada para o tom grave
			var sq: float       = 1.0 if sin(TAU * freq * t) >= 0.0 else -1.0
			# Envelope: decay suave
			var env: float      = exp(-2.5 * (t - p2_start))
			sample = sq * env * 0.55

		data[i] = clamp(sample, -1.0, 1.0)

	_play_sfx_from_data(data, _sfx_volume_db + 3.0)


# ─────────────────────────────────────────────
# Helper: cria e toca WAV a partir de amostras float
# ─────────────────────────────────────────────
func _play_sfx_from_data(data: PackedFloat32Array, volume_db: float) -> void:
	if _sfx_volume_db <= MUTE_DB:
		return
	var wav := AudioStreamWAV.new()
	wav.format    = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate  = SAMPLE_RATE
	wav.stereo    = false
	wav.loop_mode = AudioStreamWAV.LOOP_DISABLED

	var byte_data := PackedByteArray()
	byte_data.resize(data.size() * 2)
	for i in range(data.size()):
		var s: int = int(clamp(data[i], -1.0, 1.0) * 32767.0)
		byte_data[i * 2]     = s & 0xFF
		byte_data[i * 2 + 1] = (s >> 8) & 0xFF

	wav.data = byte_data

	var sfx := AudioStreamPlayer.new()
	sfx.stream    = wav
	sfx.bus       = "Master"
	sfx.volume_db = volume_db
	add_child(sfx)
	sfx.play()
	sfx.finished.connect(sfx.queue_free)


# ─────────────────────────────────────────────
# Constrói o stream da música sintetizado
# ─────────────────────────────────────────────
func _build_music_stream() -> AudioStreamWAV:
	var all_samples := PackedFloat32Array()

	for entry in MELODY:
		var note_name: String = entry[0]
		var beats: float      = entry[1]
		var dur: float        = beats * BEAT
		var freq: float       = NOTE.get(note_name, 0.0)
		var seg := _make_note(freq, dur)
		all_samples.append_array(seg)

	var wav := AudioStreamWAV.new()
	wav.format    = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate  = SAMPLE_RATE
	wav.stereo    = false
	wav.loop_mode = AudioStreamWAV.LOOP_DISABLED

	var byte_data := PackedByteArray()
	byte_data.resize(all_samples.size() * 2)
	for i in range(all_samples.size()):
		var s: int = int(clamp(all_samples[i], -1.0, 1.0) * 32767.0)
		byte_data[i * 2]     = s & 0xFF
		byte_data[i * 2 + 1] = (s >> 8) & 0xFF

	wav.data = byte_data
	return wav


# Gera amostras de uma nota com envelope ADSR e timbre 8-bit
func _make_note(freq: float, duration: float) -> PackedFloat32Array:
	var n_samples := int(SAMPLE_RATE * duration)
	var result    := PackedFloat32Array()
	result.resize(n_samples)

	var attack:  float = min(0.01, duration * 0.1)
	var release: float = min(0.06, duration * 0.3)

	for i in range(n_samples):
		var t: float = float(i) / SAMPLE_RATE

		var env: float
		if t < attack:
			env = t / attack
		elif t > duration - release:
			env = (duration - t) / release
		else:
			env = 1.0

		var sample: float = 0.0
		if freq > 0.0:
			var phase: float = fmod(t * freq, 1.0)
			# 50% duty square + triangle blend para timbre suave
			var sq:  float = 1.0 if phase < 0.5 else -1.0
			var tri: float = 1.0 - abs(4.0 * phase - 2.0)
			sample = (sq * 0.55 + tri * 0.45) * env * 0.32

		result[i] = sample

	return result
