from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from mini_mesa.preferences import AppPreferences, PreferencesStore


class PreferencesStoreTests(unittest.TestCase):
    def test_preferences_round_trip_as_utf8_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "preferences.json"
            store = PreferencesStore(path)
            expected = AppPreferences(
                welcome_shown=True,
                input_device="Microfone Áudio",
                output_device="CABLE Input",
                monitor_enabled=True,
                monitor_device="Fones",
                reverb_enabled=False,
                reverb_level=72,
                noise_reduction_enabled=True,
                spatial_enabled=True,
                spatial_x=-80,
                spatial_y=25,
                spatial_z=-40,
                spatial_automatic=True,
                spatial_speed=60,
                sound_page_names=("Memes",) + tuple(
                    f"Página {number}" for number in range(2, 11)
                ),
                global_shortcuts_enabled=True,
                global_effect_modifier="control_alt",
                global_page_modifier="alt_shift",
                window_toggle_shortcut_enabled=True,
                window_toggle_shortcut_modifier="control_shift",
                window_toggle_shortcut_key="Q",
                mic_mute_shortcut_enabled=True,
                mic_mute_shortcut_modifier="alt_shift",
                mic_mute_shortcut_key="K",
                table_toggle_shortcut_enabled=True,
                table_toggle_shortcut_modifier="control",
                table_toggle_shortcut_key="7",
                launch_at_startup=True,
                feedback_sounds_enabled=True,
            )

            store.save(expected)

            self.assertEqual(store.load(), expected)
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved["schema_version"], 12)
            self.assertEqual(saved["input_device"], "Microfone Áudio")
            self.assertEqual(saved["sound_page_names"][0], "Memes")

    def test_invalid_file_falls_back_to_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "preferences.json"
            path.write_text("{isto não é json", encoding="utf-8")

            self.assertEqual(PreferencesStore(path).load(), AppPreferences())

    def test_legacy_test_directory_is_migrated_without_losing_preferences(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            current = root / "Mini Mesa de Som" / "preferences.json"
            legacy = root / "Mini Mesa de Som Teste" / "preferences.json"
            legacy.parent.mkdir(parents=True)
            legacy.write_text(
                json.dumps({"input_device": "Microfone antigo", "reverb_level": 61}),
                encoding="utf-8",
            )
            store = PreferencesStore(current, legacy_paths=(legacy,))

            preferences = store.load()

            self.assertEqual(preferences.input_device, "Microfone antigo")
            self.assertEqual(preferences.reverb_level, 61)
            self.assertTrue(current.is_file())
            self.assertEqual(PreferencesStore(current).load(), preferences)

    def test_invalid_fields_do_not_poison_valid_preferences(self) -> None:
        preferences = AppPreferences.from_dict(
            {
                "input_device": "Zeus X",
                "welcome_shown": "talvez",
                "monitor_enabled": "sim",
                "reverb_enabled": False,
                "reverb_level": 500,
                "noise_reduction_enabled": True,
                "spatial_enabled": True,
                "spatial_x": 900,
                "spatial_y": -40,
                "spatial_z": "frente",
                "spatial_automatic": True,
                "spatial_speed": 900,
            }
        )

        self.assertEqual(preferences.input_device, "Zeus X")
        self.assertFalse(preferences.welcome_shown)
        self.assertFalse(preferences.monitor_enabled)
        self.assertFalse(preferences.reverb_enabled)
        self.assertEqual(preferences.reverb_level, 25)
        self.assertTrue(preferences.noise_reduction_enabled)
        self.assertTrue(preferences.spatial_enabled)
        self.assertEqual(preferences.spatial_x, 0)
        self.assertEqual(preferences.spatial_y, -40)
        self.assertEqual(preferences.spatial_z, 100)
        self.assertTrue(preferences.spatial_automatic)
        self.assertEqual(preferences.spatial_speed, 35)

    def test_microphone_volume_is_limited_to_two_hundred_percent(self) -> None:
        preferences_invalid = AppPreferences.from_dict(
            {"microphone_volume_percent": 300, "process_volume_percent": 300}
        )
        self.assertEqual(preferences_invalid.microphone_volume_percent, 100)
        self.assertEqual(preferences_invalid.process_volume_percent, 100)

        preferences_200 = AppPreferences.from_dict(
            {"microphone_volume_percent": 200, "process_volume_percent": 200}
        )
        self.assertEqual(preferences_200.microphone_volume_percent, 200)
        self.assertEqual(preferences_200.process_volume_percent, 200)

    def test_volume_warning_preferences_persistence(self) -> None:
        default_prefs = AppPreferences()
        self.assertFalse(default_prefs.process_volume_warning_shown)
        self.assertFalse(default_prefs.microphone_volume_warning_shown)

        prefs_dict = {
            "process_volume_warning_shown": True,
            "microphone_volume_warning_shown": True,
        }
        loaded = AppPreferences.from_dict(prefs_dict)
        self.assertTrue(loaded.process_volume_warning_shown)
        self.assertTrue(loaded.microphone_volume_warning_shown)

        with tempfile.TemporaryDirectory() as temp_dir:
            store = PreferencesStore(Path(temp_dir) / "preferences.json")
            store.save(loaded)
            reloaded = store.load()
            self.assertTrue(reloaded.process_volume_warning_shown)
            self.assertTrue(reloaded.microphone_volume_warning_shown)

    def test_horizontal_angle_from_schema_four_migrates_to_xyz(self) -> None:
        preferences = AppPreferences.from_dict(
            {"spatial_enabled": True, "spatial_angle": -90}
        )

        self.assertEqual(preferences.spatial_x, -100)
        self.assertEqual(preferences.spatial_y, 0)
        self.assertEqual(preferences.spatial_z, 0)

    def test_invalid_accessibility_preferences_fall_back_safely(self) -> None:
        preferences = AppPreferences.from_dict({
            "sound_page_names": ["somente uma"],
            "global_shortcuts_enabled": "sim",
            "global_effect_modifier": "windows",
            "global_page_modifier": "control",
            "feedback_sounds_enabled": 1,
        })
        self.assertEqual(preferences.sound_page_names[0], "Página 1")
        self.assertFalse(preferences.global_shortcuts_enabled)
        self.assertEqual(preferences.global_effect_modifier, "control")
        self.assertEqual(preferences.global_page_modifier, "alt")
        self.assertFalse(preferences.feedback_sounds_enabled)

    def test_invalid_window_shortcut_and_startup_preferences_fall_back_safely(self) -> None:
        preferences = AppPreferences.from_dict({
            "window_toggle_shortcut_enabled": "sim",
            "window_toggle_shortcut_modifier": "windows",
            "window_toggle_shortcut_key": "F1",
            "launch_at_startup": 1,
        })

        self.assertFalse(preferences.window_toggle_shortcut_enabled)
        self.assertEqual(preferences.window_toggle_shortcut_modifier, "control_alt")
        self.assertEqual(preferences.window_toggle_shortcut_key, "M")
        self.assertFalse(preferences.launch_at_startup)

    def test_invalid_mute_and_table_shortcuts_fall_back_safely(self) -> None:
        preferences = AppPreferences.from_dict({
            "mic_mute_shortcut_enabled": "sim",
            "mic_mute_shortcut_modifier": "windows",
            "mic_mute_shortcut_key": "F1",
            "table_toggle_shortcut_enabled": 1,
            "table_toggle_shortcut_modifier": 3,
            "table_toggle_shortcut_key": "",
        })

        self.assertFalse(preferences.mic_mute_shortcut_enabled)
        self.assertEqual(preferences.mic_mute_shortcut_modifier, "control_alt")
        self.assertEqual(preferences.mic_mute_shortcut_key, "S")
        self.assertFalse(preferences.table_toggle_shortcut_enabled)
        self.assertEqual(preferences.table_toggle_shortcut_modifier, "control_alt")
        self.assertEqual(preferences.table_toggle_shortcut_key, "A")

    def test_legacy_voice_pitch_migrates_to_the_matching_preset(self) -> None:
        preferences = AppPreferences.from_dict(
            {"voice_enabled": True, "voice_pitch_semitones": -4.0}
        )

        self.assertEqual(preferences.voice_preset, "male")

    def test_removed_voice_presets_migrate_to_disabled_neutral_voice(self) -> None:
        for preset in ("autotune", "vocoder"):
            preferences = AppPreferences.from_dict({
                "voice_enabled": True, "voice_preset": preset,
                "voice_pitch_semitones": 4.0, "autotune_mode": "trap",
                "autotune_scale": "minor", "autotune_key": 9,
                "eq_enabled": True, "eq_low_db": 3.0,
            })
            self.assertFalse(preferences.voice_enabled)
            self.assertEqual(preferences.voice_preset, "custom")
            self.assertEqual(preferences.voice_pitch_semitones, 0.0)
            self.assertTrue(preferences.eq_enabled)
            self.assertEqual(preferences.eq_low_db, 3.0)
            self.assertFalse(hasattr(preferences, "autotune_mode"))


    def test_legacy_configuration_without_studio_eq_loads_defaults(self) -> None:
        raw_legacy = {
            "schema_version": 11,
            "eq_enabled": True,
            "eq_low_db": 2.0,
            "eq_mid_db": -1.0,
            "eq_high_db": 3.0,
            # Notice absence of eq_highpass_enabled, eq_preset, eq_clarity_db, eq_presence_db
        }
        preferences = AppPreferences.from_dict(raw_legacy)
        self.assertTrue(preferences.eq_enabled)
        self.assertFalse(preferences.eq_highpass_enabled)
        self.assertTrue(preferences.eq_dehiss_enabled)
        self.assertEqual(preferences.eq_preset, "Padrão")
        self.assertEqual(preferences.eq_low_db, 2.0)
        self.assertEqual(preferences.eq_clarity_db, 0.0)
        self.assertEqual(preferences.eq_mid_db, -1.0)
        self.assertEqual(preferences.eq_presence_db, 0.0)
        self.assertEqual(preferences.eq_high_db, 3.0)

    def test_studio_eq_out_of_bounds_values_fall_back_to_defaults(self) -> None:
        raw_invalid = {
            "eq_highpass_enabled": "not_bool",
            "eq_dehiss_enabled": "not_bool",
            "eq_low_db": 25.0,
            "eq_clarity_db": -50.0,
            "eq_mid_db": "invalid",
            "eq_presence_db": None,
            "eq_high_db": 99.0,
        }
        preferences = AppPreferences.from_dict(raw_invalid)
        self.assertFalse(preferences.eq_highpass_enabled)
        self.assertTrue(preferences.eq_dehiss_enabled)
        self.assertEqual(preferences.eq_low_db, 0.0)
        self.assertEqual(preferences.eq_clarity_db, 0.0)
        self.assertEqual(preferences.eq_mid_db, 0.0)
        self.assertEqual(preferences.eq_presence_db, 0.0)
        self.assertEqual(preferences.eq_high_db, 0.0)

    def test_custom_eq_presets_serialization_and_deserialization(self) -> None:
        custom_presets = {
            "Minha Voz": (3.0, True, 2.0, -1.0, 4.0, 3.0, 1.0),
            "Podcast": (1.0, False, -2.0, 0.0, 1.5, 2.0, -1.0),
        }
        preferences = AppPreferences(custom_eq_presets=custom_presets)
        with tempfile.TemporaryDirectory() as directory:
            store = PreferencesStore(Path(directory) / "preferences.json")
            store.save(preferences)

            loaded = store.load()
            self.assertEqual(loaded.custom_eq_presets, custom_presets)

    def test_custom_eq_presets_validation_and_clamping(self) -> None:
        data = {
            "custom_eq_presets": {
                "Válido": [2.0, True, -4.0, 1.0, 3.0, -2.0, 5.0],
                "Clamping": [20.0, False, -25.0, 18.0, -30.0, 17.0, -19.0],
                "TamanhoInválido": [1.0, True, 2.0],
                "TipoInválido": "não_é_uma_lista",
                "": [1.0, True, 0.0, 0.0, 0.0, 0.0, 0.0],
                "InválidoElementos": [1.0, True, "abc", 0.0, 0.0, 0.0, 0.0],
            }
        }
        prefs = AppPreferences.from_dict(data)
        self.assertIn("Válido", prefs.custom_eq_presets)
        self.assertEqual(
            prefs.custom_eq_presets["Válido"],
            (2.0, True, -4.0, 1.0, 3.0, -2.0, 5.0),
        )
        self.assertIn("Clamping", prefs.custom_eq_presets)
        self.assertEqual(
            prefs.custom_eq_presets["Clamping"],
            (16.0, False, -16.0, 16.0, -16.0, 16.0, -16.0),
        )
        self.assertNotIn("TamanhoInválido", prefs.custom_eq_presets)
        self.assertNotIn("TipoInválido", prefs.custom_eq_presets)
        self.assertNotIn("", prefs.custom_eq_presets)
        self.assertNotIn("InválidoElementos", prefs.custom_eq_presets)

    def test_custom_eq_profile_save_and_delete_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = PreferencesStore(Path(directory) / "preferences.json")

            # 1. Salvar perfis de equalização personalizados
            profiles = {
                "Perfil Podcast": (2.0, True, 4.0, -2.0, 1.5, 3.0, 1.0),
                "Perfil Transmissão": (3.5, True, -1.0, -3.0, 2.0, 4.0, 2.0),
            }
            prefs = AppPreferences(custom_eq_presets=dict(profiles))
            store.save(prefs)

            # Recarrega do disco e verifica persistência de ambos os perfis
            loaded = store.load()
            self.assertEqual(loaded.custom_eq_presets, profiles)

            # 2. Excluir o perfil "Perfil Podcast"
            remaining = dict(loaded.custom_eq_presets)
            del remaining["Perfil Podcast"]
            store.save(AppPreferences(custom_eq_presets=remaining))

            # Recarrega do disco e confirma exclusão definitiva do perfil
            reloaded = store.load()
            self.assertNotIn("Perfil Podcast", reloaded.custom_eq_presets)
            self.assertIn("Perfil Transmissão", reloaded.custom_eq_presets)
            self.assertEqual(
                reloaded.custom_eq_presets["Perfil Transmissão"],
                profiles["Perfil Transmissão"],
            )


if __name__ == "__main__":
    unittest.main()
