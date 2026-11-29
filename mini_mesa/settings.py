from __future__ import annotations

import math
from dataclasses import dataclass


_MIX_HEADROOM = 0.90
_MAX_WET_SHARE = 0.80


def _validate_percent(name: str, value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} deve ser um número inteiro")
    if not 0 <= value <= 100:
        raise ValueError(f"{name} deve estar entre 0 e 100")


@dataclass(frozen=True, slots=True)
class ReverbSettings:
    """A single user-facing level mapped to the internal reverb parameters."""

    level_percent: int = 25
    enabled: bool = True

    def __post_init__(self) -> None:
        _validate_percent("Nível de reverb", self.level_percent)
        if not isinstance(self.enabled, bool):
            raise TypeError("Estado do reverb deve ser verdadeiro ou falso")

    @property
    def normalized_level(self) -> float:
        return self.level_percent / 100.0

    @property
    def wet_level(self) -> float:
        if not self.enabled:
            return 0.0
        return _MIX_HEADROOM * _MAX_WET_SHARE * self.normalized_level

    @property
    def dry_level(self) -> float:
        if not self.enabled:
            return _MIX_HEADROOM / 2.0
        # Pedalboard's FreeVerb dry control has an effective 2x gain.
        return (_MIX_HEADROOM - self.wet_level) / 2.0

    @property
    def room_size(self) -> float:
        return 0.25 + (0.60 * self.normalized_level)

    @property
    def damping(self) -> float:
        return 0.55 - (0.20 * self.normalized_level)


@dataclass(frozen=True, slots=True)
class SpatialSettings:
    """Three-dimensional voice position and optional automatic movement."""

    enabled: bool = False
    x: int = 0
    y: int = 0
    z: int = 100
    automatic: bool = False
    speed_percent: int = 35

    def __post_init__(self) -> None:
        if not isinstance(self.enabled, bool):
            raise TypeError("Estado do áudio espacial deve ser verdadeiro ou falso")
        for axis, value in (("X", self.x), ("Y", self.y), ("Z", self.z)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"Coordenada {axis} deve ser um número inteiro")
            if not -100 <= value <= 100:
                raise ValueError(f"Coordenada {axis} deve estar entre -100 e 100")
        if not isinstance(self.automatic, bool):
            raise TypeError("Movimento automático deve ser verdadeiro ou falso")
        if (
            isinstance(self.speed_percent, bool)
            or not isinstance(self.speed_percent, int)
        ):
            raise TypeError("Velocidade espacial deve ser um número inteiro")
        if not 1 <= self.speed_percent <= 100:
            raise ValueError("Velocidade espacial deve estar entre 1 e 100")

    @property
    def azimuth_degrees(self) -> int:
        """Horizontal angle: negative left, zero front, positive right."""

        if self.x == 0 and self.z == 0:
            return 0
        return round(math.degrees(math.atan2(self.x, self.z)))

    @property
    def elevation_degrees(self) -> int:
        """Vertical angle: negative below and positive above."""

        horizontal_distance = math.hypot(self.x, self.z)
        if self.y == 0 and horizontal_distance == 0:
            return 0
        return round(math.degrees(math.atan2(self.y, horizontal_distance)))
@dataclass(frozen=True, slots=True)
class VoiceSettings:
    """Settings for real-time voice pitch modification and formant/frequency filtering."""

    enabled: bool = False
    preset: str = "custom"
    pitch_semitones: float = 4.0
    highpass_cutoff: float = 120.0
    compatibility_mode: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.enabled, bool):
            raise TypeError("Estado do efeito de voz deve ser verdadeiro ou falso")
        if self.preset not in VALID_VOICE_PRESETS:
            raise ValueError(f"Preset de voz deve ser um de: {VALID_VOICE_PRESETS}")
        if isinstance(self.pitch_semitones, bool) or not isinstance(
            self.pitch_semitones, (int, float)
        ):
            raise TypeError("Ajuste de tom (pitch) deve ser um número")
        if not -12.0 <= float(self.pitch_semitones) <= 12.0:
            raise ValueError("Ajuste de tom deve estar entre -12.0 e 12.0 semitons")
        if isinstance(self.highpass_cutoff, bool) or not isinstance(
            self.highpass_cutoff, (int, float)
        ):
            raise TypeError("Frequência de corte do filtro deve ser um número")
        if not 20.0 <= float(self.highpass_cutoff) <= 500.0:
            raise ValueError("Frequência do filtro deve estar entre 20.0 e 500.0 Hz")
        if not isinstance(self.compatibility_mode, bool):
            raise TypeError("Modo de compatibilidade deve ser verdadeiro ou falso")


VALID_VOICE_PRESETS = (
    "female",
    "female_soft",
    "female_thin",
    "male",
    "elderly_woman",
    "elderly_man",
    "custom",
    "monster",
    "helium",
    "double",
    "harmony_third",
    "harmony_fifth",
    "harmony_octave",
)


VALID_CREATIVE_PRESETS = (
    "none",
    "telephone",
    "megaphone",
    "robot",
    "old_radio",
    "intercom",
    "space_helmet",
    "ghost",
    "underwater",
    "reverse",
    "glitch",
    "arcade",
    "walkie_police",
    "walkie_military",
    "walkie_toy",
    "tape",
    "vinyl",
    "vhs",
    "broken_speaker",
    "radio_interference",
    "stutter",
    "spectral_freeze",
    "granular",
    "octave_fuzz",
)
VALID_MODULATIONS = (
    "none",
    "flanger",
    "phaser",
    "tremolo",
    "chorus",
    "ring",
    "ping_pong",
    "doppler",
    "leslie",
    "stereo_widener",
    "haas",
)
VALID_AMBIENCES = (
    "none",
    "small_room",
    "auditorium",
    "cathedral",
    "cave",
    "bathroom",
    "mountain",
    "convolution_room",
    "convolution_hall",
)


@dataclass(frozen=True, slots=True)
class CreativeEffectSettings:
    """Settings for style presets (telephone, megaphone, robot) and stadium delay/echo."""

    preset: str = "none"
    modulation: str = "none"
    ambience: str = "none"
    delay_enabled: bool = False
    delay_level_percent: int = 30
    style_intensity_percent: int = 70
    modulation_intensity_percent: int = 60
    ambience_intensity_percent: int = 50
    roger_beep_enabled: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.preset, str) or self.preset not in VALID_CREATIVE_PRESETS:
            raise ValueError(f"Preset de efeito deve ser um de: {VALID_CREATIVE_PRESETS}")
        if self.modulation not in VALID_MODULATIONS:
            raise ValueError(f"Modulação deve ser uma de: {VALID_MODULATIONS}")
        if self.ambience not in VALID_AMBIENCES:
            raise ValueError(f"Ambiente deve ser um de: {VALID_AMBIENCES}")
        if not isinstance(self.delay_enabled, bool):
            raise TypeError("Estado do eco/delay deve ser verdadeiro ou falso")
        _validate_percent("Nível de eco", self.delay_level_percent)
        _validate_percent("Intensidade do estilo", self.style_intensity_percent)
        _validate_percent("Intensidade da modulação", self.modulation_intensity_percent)
        _validate_percent("Intensidade do ambiente", self.ambience_intensity_percent)
        if not isinstance(self.roger_beep_enabled, bool):
            raise TypeError("Estado do roger beep deve ser verdadeiro ou falso")

    @property
    def delay_seconds(self) -> float:
        return 0.15 + (0.35 * (self.delay_level_percent / 100.0))

    @property
    def delay_feedback(self) -> float:
        return 0.20 + (0.40 * (self.delay_level_percent / 100.0))

    @property
    def delay_mix(self) -> float:
        if not self.delay_enabled:
            return 0.0
        return 0.10 + (0.40 * (self.delay_level_percent / 100.0))


EQ_PEAK_Q: float = 1.2

EQ_PRESETS: dict[str, tuple[float, bool, float, float, float, float, float]] = {
    "Padrão": (0.0, False, 0.0, 0.0, 0.0, 0.0, 0.0),
    "Voz de Estúdio": (1.5, True, 4.0, -2.5, 2.0, 3.5, 2.5),
    "Microfone Fraco / Clareza": (2.5, True, 1.5, -3.0, 2.0, 3.5, 2.0),
    "Voz Encorpada / Rádio": (1.0, True, 5.0, -3.0, 1.5, 2.5, 0.5),
    "Voz Suave": (1.5, True, 3.5, -1.0, -1.5, -2.5, -4.5),
    "Anti-Ruído / Ambiente Ruidoso": (2.0, True, -2.0, -4.0, 3.5, 4.0, -5.5),
}
# Aliases para compatibilidade retroativa
EQ_PRESETS["Voz de Estúdio (Profissional)"] = EQ_PRESETS["Voz de Estúdio"]
EQ_PRESETS["Voz Encorpada (Rádio)"] = EQ_PRESETS["Voz Encorpada / Rádio"]


@dataclass(frozen=True, slots=True)
class ProAudioSettings:
    """Settings for broadcast dynamic compressor and studio voice equalizer."""

    compressor_enabled: bool = False
    eq_enabled: bool = False
    eq_highpass_enabled: bool = False
    eq_dehiss_enabled: bool = False
    eq_preset: str = "Padrão"
    eq_preamp_db: float = 0.0
    eq_low_db: float = 0.0
    eq_clarity_db: float = 0.0
    eq_mid_db: float = 0.0
    eq_presence_db: float = 0.0
    eq_high_db: float = 0.0
    noise_gate_enabled: bool = False
    deesser_enabled: bool = False
    expander_enabled: bool = False
    auto_gain_enabled: bool = False
    plosive_filter_enabled: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.compressor_enabled, bool):
            raise TypeError("Estado do compressor deve ser verdadeiro ou falso")
        if not isinstance(self.eq_enabled, bool):
            raise TypeError("Estado do equalizador deve ser verdadeiro ou falso")
        if not isinstance(self.eq_highpass_enabled, bool):
            raise TypeError("Estado do filtro anti-vibração deve ser verdadeiro ou falso")
        if not isinstance(self.eq_dehiss_enabled, bool):
            raise TypeError("Estado do filtro anti-chiado deve ser verdadeiro ou falso")
        if not isinstance(self.eq_preset, str):
            raise TypeError("Nome da predefinição do equalizador deve ser um texto")
        for name, value in (
            ("noise gate", self.noise_gate_enabled),
            ("de-esser", self.deesser_enabled),
            ("expander", self.expander_enabled),
            ("ganho automático", self.auto_gain_enabled),
            ("filtro de plosivas", self.plosive_filter_enabled),
        ):
            if not isinstance(value, bool):
                raise TypeError(f"Estado de {name} deve ser verdadeiro ou falso")
        for name, value in (
            ("Pré-amplificação / Ganho do equalizador", self.eq_preamp_db),
            ("Graves e Corpo (150 Hz)", self.eq_low_db),
            ("Clareza / Anti-Lata (450 Hz)", self.eq_clarity_db),
            ("Proximidade (1,5 kHz)", self.eq_mid_db),
            ("Articulação e Presença (3,2 kHz)", self.eq_presence_db),
            ("Brilho e Ar (8 kHz)", self.eq_high_db),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"Ajuste de {name} deve ser um número")
            if not -16.0 <= float(value) <= 16.0:
                raise ValueError(f"Ajuste de {name} deve estar entre -16.0 e 16.0 dB")


@dataclass(frozen=True, slots=True)
class SoundboardSettings:
    """Settings for soundboard volume level."""

    volume_percent: int = 80
    ducking_enabled: bool = False
    ducking_percent: int = 60

    def __post_init__(self) -> None:
        _validate_percent("Volume do soundboard", self.volume_percent)
        _validate_percent("Ducking do soundboard", self.ducking_percent)
        if not isinstance(self.ducking_enabled, bool):
            raise TypeError("Estado do ducking deve ser verdadeiro ou falso")


@dataclass(frozen=True, slots=True)
class PlaybackEffectsSettings:
    """Local-only processing for sounds played from the soundboard."""

    reverb_enabled: bool = False
    delay_enabled: bool = False
    stereo_width_percent: int = 100
    volume_percent: int = 100

    def __post_init__(self) -> None:
        if not isinstance(self.reverb_enabled, bool) or not isinstance(self.delay_enabled, bool):
            raise TypeError("Os estados dos efeitos locais devem ser verdadeiros ou falsos")
        _validate_percent("Largura estéreo local", self.stereo_width_percent)
        _validate_percent("Volume local dos efeitos", self.volume_percent)


VALID_RECORDING_FORMATS = ("mp3", "wav", "ogg")
VALID_RECORDING_BITRATES = (128, 160, 192, 256, 320)
VALID_RECORDING_MODES = ("both", "voice", "processes")


@dataclass(frozen=True, slots=True)
class RecordingSettings:
    """Settings for audio recording (format, bitrate, mode, folder, filename)."""

    format: str = "mp3"
    bitrate_kbps: int = 192
    mode: str = "both"
    custom_filename: str = ""
    folder: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.format, str) or self.format not in VALID_RECORDING_FORMATS:
            raise ValueError(f"Formato de gravação deve ser um de: {VALID_RECORDING_FORMATS}")
        if isinstance(self.bitrate_kbps, bool) or self.bitrate_kbps not in VALID_RECORDING_BITRATES:
            raise ValueError(f"Taxa de bits deve ser uma de: {VALID_RECORDING_BITRATES}")
        if not isinstance(self.mode, str) or self.mode not in VALID_RECORDING_MODES:
            raise ValueError(f"Modo de gravação deve ser um de: {VALID_RECORDING_MODES}")
        if not isinstance(self.custom_filename, str):
            raise TypeError("Nome do arquivo deve ser texto")
        if not isinstance(self.folder, str):
            raise TypeError("Pasta de gravação deve ser texto")
