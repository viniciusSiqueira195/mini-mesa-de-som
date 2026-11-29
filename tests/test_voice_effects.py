from __future__ import annotations

import unittest

from mini_mesa.preferences import AppPreferences
from mini_mesa.settings import (
    CreativeEffectSettings,
    EQ_PRESETS,
    ProAudioSettings,
    VALID_AMBIENCES,
    VALID_CREATIVE_PRESETS,
    VALID_MODULATIONS,
    VALID_VOICE_PRESETS,
    VoiceSettings,
)


class VoiceSettingsTests(unittest.TestCase):
    def test_defaults_are_valid(self) -> None:
        settings = VoiceSettings()
        self.assertFalse(settings.enabled)
        self.assertEqual(settings.pitch_semitones, 4.0)
        self.assertEqual(settings.highpass_cutoff, 120.0)

    def test_custom_values_accepted(self) -> None:
        settings = VoiceSettings(enabled=True, pitch_semitones=6.0, highpass_cutoff=150.0)
        self.assertTrue(settings.enabled)
        self.assertEqual(settings.pitch_semitones, 6.0)
        self.assertEqual(settings.highpass_cutoff, 150.0)

    def test_pitch_semitones_range_validation(self) -> None:
        with self.assertRaises(ValueError):
            VoiceSettings(pitch_semitones=13.0)

        with self.assertRaises(ValueError):
            VoiceSettings(pitch_semitones=-13.0)

    def test_compatibility_mode_must_be_boolean(self) -> None:
        with self.assertRaises(TypeError):
            VoiceSettings(compatibility_mode="yes")  # type: ignore[arg-type]

    def test_invalid_types_rejected(self) -> None:
        with self.assertRaises(TypeError):
            VoiceSettings(enabled="yes")  # type: ignore[arg-type]

        with self.assertRaises(TypeError):
            VoiceSettings(pitch_semitones="high")  # type: ignore[arg-type]

    def test_removed_voice_presets_are_rejected(self) -> None:
        for preset in ("autotune", "vocoder"):
            with self.assertRaises(ValueError):
                VoiceSettings(enabled=True, preset=preset)


class CreativeEffectSettingsTests(unittest.TestCase):
    def test_defaults_and_presets(self) -> None:
        settings = CreativeEffectSettings()
        self.assertEqual(settings.preset, "none")
        self.assertFalse(settings.delay_enabled)
        self.assertEqual(settings.delay_mix, 0.0)

    def test_telephone_preset_and_delay(self) -> None:
        settings = CreativeEffectSettings(
            preset="telephone", delay_enabled=True, delay_level_percent=50
        )
        self.assertEqual(settings.preset, "telephone")
        self.assertTrue(settings.delay_enabled)
        self.assertAlmostEqual(settings.delay_seconds, 0.325)
        self.assertAlmostEqual(settings.delay_feedback, 0.40)
        self.assertAlmostEqual(settings.delay_mix, 0.30)

    def test_effect_intensities_and_radio_beeps(self) -> None:
        settings = CreativeEffectSettings(
            style_intensity_percent=80,
            modulation_intensity_percent=40,
            ambience_intensity_percent=65,
            roger_beep_enabled=True,
        )
        self.assertEqual(settings.style_intensity_percent, 80)
        self.assertTrue(settings.roger_beep_enabled)
        with self.assertRaises(ValueError):
            CreativeEffectSettings(style_intensity_percent=101)

    def test_invalid_preset_rejected(self) -> None:
        with self.assertRaises(ValueError):
            CreativeEffectSettings(preset="invalid_preset")

    def test_all_style_modulation_and_ambience_values_are_valid(self) -> None:
        for preset in VALID_CREATIVE_PRESETS:
            self.assertEqual(CreativeEffectSettings(preset=preset).preset, preset)
        for modulation in VALID_MODULATIONS:
            self.assertEqual(
                CreativeEffectSettings(modulation=modulation).modulation,
                modulation,
            )
        for ambience in VALID_AMBIENCES:
            self.assertEqual(
                CreativeEffectSettings(ambience=ambience).ambience,
                ambience,
            )

    def test_all_voice_presets_are_valid(self) -> None:
        for preset in VALID_VOICE_PRESETS:
            self.assertEqual(VoiceSettings(preset=preset).preset, preset)


class ProAudioSettingsTests(unittest.TestCase):
    def test_pro_audio_defaults(self) -> None:
        settings = ProAudioSettings()
        self.assertFalse(settings.compressor_enabled)
        self.assertFalse(settings.noise_gate_enabled)
        self.assertFalse(settings.deesser_enabled)
        self.assertFalse(settings.expander_enabled)
        self.assertFalse(settings.auto_gain_enabled)
        self.assertFalse(settings.plosive_filter_enabled)

    def test_microphone_processors_accept_boolean_toggles(self) -> None:
        settings = ProAudioSettings(
            compressor_enabled=True,
            noise_gate_enabled=True,
            deesser_enabled=True,
            expander_enabled=True,
            auto_gain_enabled=True,
            plosive_filter_enabled=True,
        )
        self.assertTrue(settings.compressor_enabled)
        self.assertTrue(settings.noise_gate_enabled)
        self.assertTrue(settings.deesser_enabled)
        self.assertTrue(settings.expander_enabled)
        self.assertTrue(settings.auto_gain_enabled)
        self.assertTrue(settings.plosive_filter_enabled)

    def test_microphone_processors_reject_non_boolean_values(self) -> None:
        for field_name in (
            "compressor_enabled",
            "noise_gate_enabled",
            "deesser_enabled",
            "expander_enabled",
            "auto_gain_enabled",
            "plosive_filter_enabled",
        ):
            with self.assertRaises(TypeError):
                ProAudioSettings(**{field_name: "sim"})  # type: ignore[arg-type]


class EqualizerSettingsTests(unittest.TestCase):
    """Unit tests specifically covering equalization settings and presets validation."""

    def test_defaults(self) -> None:
        settings = ProAudioSettings()
        self.assertFalse(settings.eq_enabled)
        self.assertFalse(settings.eq_highpass_enabled)
        self.assertFalse(settings.eq_dehiss_enabled)
        self.assertEqual(settings.eq_preset, "Padrão")
        self.assertEqual(settings.eq_preamp_db, 0.0)
        self.assertEqual(settings.eq_low_db, 0.0)
        self.assertEqual(settings.eq_clarity_db, 0.0)
        self.assertEqual(settings.eq_mid_db, 0.0)
        self.assertEqual(settings.eq_presence_db, 0.0)
        self.assertEqual(settings.eq_high_db, 0.0)

    def test_custom_eq_values(self) -> None:
        settings = ProAudioSettings(
            eq_enabled=True,
            eq_highpass_enabled=True,
            eq_dehiss_enabled=True,
            eq_preset="Voz Encorpada (Rádio)",
            eq_preamp_db=2.5,
            eq_low_db=3.0,
            eq_clarity_db=-2.0,
            eq_mid_db=0.0,
            eq_presence_db=1.0,
            eq_high_db=1.0,
        )
        self.assertTrue(settings.eq_enabled)
        self.assertTrue(settings.eq_highpass_enabled)
        self.assertTrue(settings.eq_dehiss_enabled)
        self.assertEqual(settings.eq_preset, "Voz Encorpada (Rádio)")
        self.assertEqual(settings.eq_preamp_db, 2.5)
        self.assertEqual(settings.eq_low_db, 3.0)
        self.assertEqual(settings.eq_clarity_db, -2.0)
        self.assertEqual(settings.eq_mid_db, 0.0)
        self.assertEqual(settings.eq_presence_db, 1.0)
        self.assertEqual(settings.eq_high_db, 1.0)

    def test_eq_presets_values(self) -> None:
        self.assertEqual(EQ_PRESETS["Padrão"], (0.0, False, 0.0, 0.0, 0.0, 0.0, 0.0))
        self.assertEqual(
            EQ_PRESETS["Voz de Estúdio"], (1.5, True, 4.0, -2.5, 2.0, 3.5, 2.5)
        )
        self.assertEqual(
            EQ_PRESETS["Microfone Fraco / Clareza"], (2.5, True, 1.5, -3.0, 2.0, 3.5, 2.0)
        )
        self.assertEqual(
            EQ_PRESETS["Voz Encorpada / Rádio"], (1.0, True, 5.0, -3.0, 1.5, 2.5, 0.5)
        )
        self.assertEqual(EQ_PRESETS["Voz Suave"], (1.5, True, 3.5, -1.0, -1.5, -2.5, -4.5))
        self.assertEqual(
            EQ_PRESETS["Anti-Ruído / Ambiente Ruidoso"], (2.0, True, -2.0, -4.0, 3.5, 4.0, -5.5)
        )
        self.assertEqual(
            EQ_PRESETS["Voz de Estúdio (Profissional)"], EQ_PRESETS["Voz de Estúdio"]
        )
        self.assertEqual(
            EQ_PRESETS["Voz Encorpada (Rádio)"], EQ_PRESETS["Voz Encorpada / Rádio"]
        )

    def test_eq_range_validation(self) -> None:
        for band in (
            "eq_preamp_db",
            "eq_low_db",
            "eq_clarity_db",
            "eq_mid_db",
            "eq_presence_db",
            "eq_high_db",
        ):
            with self.assertRaises(ValueError):
                ProAudioSettings(**{band: 17.0})
            with self.assertRaises(ValueError):
                ProAudioSettings(**{band: -17.0})
            with self.assertRaises(TypeError):
                ProAudioSettings(**{band: "5.0"})
            settings_min = ProAudioSettings(**{band: -16.0})
            settings_max = ProAudioSettings(**{band: 16.0})
            self.assertEqual(getattr(settings_min, band), -16.0)
            self.assertEqual(getattr(settings_max, band), 16.0)

    def test_eq_enabled_must_be_boolean(self) -> None:
        with self.assertRaises(TypeError):
            ProAudioSettings(eq_enabled="yes")  # type: ignore[arg-type]

    def test_highpass_must_be_boolean(self) -> None:
        with self.assertRaises(TypeError):
            ProAudioSettings(eq_highpass_enabled="yes")  # type: ignore[arg-type]

    def test_dehiss_must_be_boolean(self) -> None:
        with self.assertRaises(TypeError):
            ProAudioSettings(eq_dehiss_enabled="yes")  # type: ignore[arg-type]

    def test_preset_must_be_string(self) -> None:
        with self.assertRaises(TypeError):
            ProAudioSettings(eq_preset=123)  # type: ignore[arg-type]


class PreferencesVoiceTests(unittest.TestCase):
    def test_voice_preferences_deserialization(self) -> None:
        raw = {
            "voice_enabled": True,
            "voice_preset": "monster",
            "voice_pitch_semitones": 5.0,
            "voice_compatibility_mode": True,
            "creative_effect_preset": "megaphone",
            "modulation_effect": "phaser",
            "ambience_preset": "cave",
            "delay_enabled": True,
            "delay_level_percent": 60,
            "compressor_enabled": True,
            "eq_enabled": True,
            "eq_highpass_enabled": True,
            "eq_preset": "Microfone Fraco / Clareza",
            "eq_low_db": 1.0,
            "eq_clarity_db": -3.0,
            "eq_mid_db": 0.0,
            "eq_presence_db": 3.0,
            "eq_high_db": 2.0,
        }
        prefs = AppPreferences.from_dict(raw)
        self.assertTrue(prefs.voice_enabled)
        self.assertEqual(prefs.voice_preset, "monster")
        self.assertEqual(prefs.voice_pitch_semitones, 5.0)
        self.assertTrue(prefs.voice_compatibility_mode)
        self.assertEqual(prefs.creative_effect_preset, "megaphone")
        self.assertEqual(prefs.modulation_effect, "phaser")
        self.assertEqual(prefs.ambience_preset, "cave")
        self.assertTrue(prefs.delay_enabled)
        self.assertEqual(prefs.delay_level_percent, 60)
        self.assertTrue(prefs.compressor_enabled)
        self.assertTrue(prefs.eq_enabled)
        self.assertTrue(prefs.eq_highpass_enabled)
        self.assertEqual(prefs.eq_preset, "Microfone Fraco / Clareza")
        self.assertEqual(prefs.eq_low_db, 1.0)
        self.assertEqual(prefs.eq_clarity_db, -3.0)
        self.assertEqual(prefs.eq_mid_db, 0.0)
        self.assertEqual(prefs.eq_presence_db, 3.0)
        self.assertEqual(prefs.eq_high_db, 2.0)

    def test_voice_preferences_fallback_on_invalid(self) -> None:
        raw = {
            "voice_enabled": "invalid",
            "voice_preset": "invalid",
            "voice_pitch_semitones": 999.0,
            "creative_effect_preset": "invalid",
            "delay_level_percent": -10,
            "compressor_enabled": "not_bool",
            "eq_low_db": 99.0,
        }
        prefs = AppPreferences.from_dict(raw)
        self.assertFalse(prefs.voice_enabled)
        self.assertEqual(prefs.voice_preset, "female")
        self.assertEqual(prefs.voice_pitch_semitones, 4.0)
        self.assertEqual(prefs.creative_effect_preset, "none")
        self.assertEqual(prefs.delay_level_percent, 30)
        self.assertFalse(prefs.compressor_enabled)
        self.assertEqual(prefs.eq_low_db, 0.0)


    def test_elderly_presets_and_legacy_aliases(self) -> None:
        self.assertIn("elderly_woman", VALID_VOICE_PRESETS)
        self.assertIn("elderly_man", VALID_VOICE_PRESETS)
        settings_woman = VoiceSettings(enabled=True, preset="elderly_woman")
        self.assertEqual(settings_woman.preset, "elderly_woman")
        settings_man = VoiceSettings(enabled=True, preset="elderly_man")
        self.assertEqual(settings_man.preset, "elderly_man")

        # Test legacy preferences aliases
        prefs_fem = AppPreferences.from_dict({"voice_preset": "feminine"})
        self.assertEqual(prefs_fem.voice_preset, "female_soft")
        prefs_masc = AppPreferences.from_dict({"voice_preset": "masculine"})
        self.assertEqual(prefs_masc.voice_preset, "male")
        prefs_nat = AppPreferences.from_dict({"voice_preset": "natural"})
        self.assertEqual(prefs_nat.voice_preset, "custom")
        prefs_elder = AppPreferences.from_dict({"voice_preset": "elderly_woman"})
        self.assertEqual(prefs_elder.voice_preset, "elderly_woman")


if __name__ == "__main__":
    unittest.main()
