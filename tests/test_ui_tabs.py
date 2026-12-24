from __future__ import annotations

import gc
import unittest
from dataclasses import replace
from unittest.mock import Mock, patch

from mini_mesa import ui
from mini_mesa.preferences import AppPreferences


class NotebookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = ui.wx.App.Get() or ui.wx.App(False)

    def setUp(self) -> None:
        self.engine = Mock()
        self.engine.is_running = True
        self.engine.sound_effects.return_value = []
        self.store = Mock()
        self.modal_patch = patch.object(ui.VolumeWarningDialog, "ShowModal", return_value=ui.wx.ID_OK)
        self.modal_patch.start()
        self.addCleanup(self.modal_patch.stop)
        self.store.load.return_value = AppPreferences(
            welcome_shown=True,
            last_seen_news_version=ui.__version__,
        )
        with (
            patch.object(ui.MainFrame, "_refresh_devices"),
            patch.object(ui, "SystemTrayIcon", return_value=None),
            patch.object(ui, "can_self_update", return_value=False),
        ):
            self.frame = ui.MainFrame(self.engine, self.store)
        self.frame._process_volume_confirmed = True
        self.frame._microphone_volume_confirmed = True
        self.frame.Layout()
        self.engine.reset_mock()

    def tearDown(self) -> None:
        if hasattr(self, "frame") and self.frame:
            self.frame.Destroy()
            self.frame = None
        self.app.ProcessPendingEvents()
        self.app.Yield(True)
        gc.collect()

    def key(self, key: int, *, ctrl=False, shift=False, alt=False) -> None:
        event = ui.wx.KeyEvent(ui.wx.EVT_CHAR_HOOK.typeId)
        event.SetKeyCode(key)
        event.SetControlDown(ctrl)
        event.SetShiftDown(shift)
        event.SetAltDown(alt)
        self.frame.GetEventHandler().ProcessEvent(event)

    def test_ctrl_tab_cycles_pages_without_touching_audio_or_preferences(self) -> None:
        book = self.frame.notebook
        self.assertEqual(
            [book.GetPageText(i) for i in range(book.GetPageCount())],
            ["Dispositivos (Ctrl+D)", "Voz e efeitos (Ctrl+V)", "Limpeza da voz (Ctrl+L)", "Áudio 3D (Ctrl+A)", "Painel de efeitos (Ctrl+E)", "Gravar (Ctrl+G)"],
        )
        for expected in (1, 2, 3, 4, 5, 0):
            self.key(ui.wx.WXK_TAB, ctrl=True)
            self.assertEqual(book.GetSelection(), expected)
            for index in range(book.GetPageCount()):
                self.assertEqual(book.GetPage(index).IsShown(), index == expected)
        self.key(ui.wx.WXK_TAB, ctrl=True, shift=True)
        self.assertEqual(book.GetSelection(), 5)
        self.assertEqual(self.engine.mock_calls, [])
        self.store.save.assert_not_called()

    def test_global_actions_stay_outside_the_pages(self) -> None:
        for control in (self.frame.toggle_button, self.frame.exit_button, self.frame.status):
            self.assertFalse(self.frame.notebook.IsDescendant(control))
            self.assertTrue(control.IsShown())

    def test_global_actions_fit_even_when_page_content_needs_scrolling(self) -> None:
        for size in ((620, 800), (480, 600)):
            self.frame.SetSize(size)
            self.frame.Layout()
            parent = self.frame.toggle_button.GetParent()
            parent.Layout()
            for control in (self.frame.notebook, self.frame.toggle_button, self.frame.status):
                rect = control.GetRect()
                self.assertGreater(rect.height, 0)
                self.assertLessEqual(rect.bottom, parent.GetClientSize().height)

    def test_toggle_button_label_reflects_active_and_inactive_state(self) -> None:
        # Initial stopped state
        self.assertEqual(self.frame.toggle_button.GetLabel(), "&Ativar mesa")
        self.assertEqual(self.frame.toggle_button.GetName(), "Ativar mesa")

        # Start mesa
        self.frame.engine.is_running = False
        with patch.object(self.frame, "_start_selected_route"):
            self.frame._on_toggle(ui.wx.CommandEvent())
        self.assertEqual(self.frame.toggle_button.GetLabel(), "Des&ativar mesa")
        self.assertEqual(self.frame.toggle_button.GetName(), "Desativar mesa")

        # Stop mesa
        self.frame.engine.is_running = True
        self.frame._on_toggle(ui.wx.CommandEvent())
        self.assertEqual(self.frame.toggle_button.GetLabel(), "&Ativar mesa")
        self.assertEqual(self.frame.toggle_button.GetName(), "Ativar mesa")

    def test_effect_markers_are_native_checkboxes_with_clean_static_labels(self) -> None:
        toggles = [
            (self.frame.reverb_checkbox, "&Reverb", "Reverb"),
            (self.frame.voice_checkbox, "&Modificador de voz", "Modificador de voz"),
            (self.frame.voice_compatibility, "Modo de &compatibilidade", "Modo de compatibilidade"),
            (self.frame.roger_beep_checkbox, "&Roger beep", "Roger beep"),
            (self.frame.delay_checkbox, "&Eco / Delay", "Eco / Delay"),
            (self.frame.eq_checkbox, "&Equalizador", "Equalizador"),
            (self.frame.eq_highpass_checkbox, "Filtro &passa-alta (80 Hz)", "Filtro passa-alta (80 Hz)"),
            (self.frame.eq_dehiss_checkbox, "Anti-&chiado (12 kHz)", "Anti-chiado (12 kHz)"),
            (self.frame.spatial_checkbox, "Áudio &3D", "Áudio 3D"),
            (self.frame.spatial_automatic, "Órbita a&utomática", "Órbita automática"),
            (self.frame.soundboard_panel.ducking, "&Atenuar vinhetas ao falar (Ducking)", "Atenuar vinhetas ao falar (Ducking)"),
        ]
        for control, expected_label, expected_name in toggles:
            with self.subTest(control=expected_name):
                self.assertIsInstance(control, ui.wx.CheckBox)
                self.assertEqual(control.GetLabel(), expected_label)
                self.assertEqual(control.GetName(), expected_name)
                control.SetValue(True)
                self.assertEqual(control.GetLabel(), expected_label)
                control.SetValue(False)
                self.assertEqual(control.GetLabel(), expected_label)

    def test_voice_cleanup_checklist_and_isolated_studio_equalizer(self) -> None:
        """Equalizer remains isolated while voice cleanup is gathered in a single CheckListBox with arrow navigation and accessible checkboxes."""
        cleanup_page = self.frame.notebook.GetPage(2)
        self.assertEqual(cleanup_page.GetName(), "Limpeza da voz (Ctrl+L)")

        # Equalizador permanece em sua própria caixa dedicada (eq_box) e solto/independente
        eq_box = self.frame.eq_box.GetStaticBox()
        self.assertEqual(eq_box.GetLabel(), "Equalizador de Voz (Estúdio)")
        self.assertIs(self.frame.eq_checkbox.GetParent(), eq_box)
        self.assertIs(self.frame.eq_preset_choice.GetParent(), eq_box)

        # Processadores e Limpeza da Voz agrupados em uma única caixa com CheckListBox
        cleanup_box = self.frame.cleanup_box.GetStaticBox()
        self.assertEqual(cleanup_box.GetLabel(), "Processadores e Limpeza da Voz")
        checklist = self.frame.cleanup_checklist
        self.assertIsInstance(checklist, ui.wx.CheckListBox)
        self.assertIs(checklist.GetParent(), cleanup_box)

        expected_items = [
            "Redutor de ruído",
            "Filtro anti-puff",
            "De-esser",
            "Noise gate",
            "Expander",
            "Compressor",
            "Ganho automático",
        ]
        self.assertEqual(
            [checklist.GetString(i) for i in range(checklist.GetCount())],
            expected_items,
        )

        # Acessibilidade: itens expostos como itens limpos (ROLE_SYSTEM_LISTITEM) sem "selecionado" ou posição ("1 de 7")
        acc = checklist.GetAccessible()
        self.assertIsNotNone(acc)
        status, role = acc.GetRole(1)
        self.assertEqual(status, ui.wx.ACC_OK)
        self.assertEqual(role, ui.wx.ROLE_SYSTEM_LISTITEM)
        self.assertEqual(acc.GetChildCount(), (ui.wx.ACC_OK, 0))
        self.assertEqual(acc.GetRole(0), (ui.wx.ACC_OK, ui.wx.ROLE_SYSTEM_CLIENT))

        # Não deve conter a flag ACC_STATE_SYSTEM_SELECTED (elimina o "selecionado")
        status, state_item1 = acc.GetState(1)
        self.assertEqual(status, ui.wx.ACC_OK)
        self.assertFalse(bool(state_item1 & ui.wx.ACC_STATE_SYSTEM_SELECTED))

        # Item 0 (Redutor de ruído) deve relatar UNAVAILABLE quando a mesa estiver rodando
        self.engine.is_running = True
        status, state_running = acc.GetState(1)
        self.assertTrue(bool(state_running & ui.wx.ACC_STATE_SYSTEM_UNAVAILABLE))
        self.engine.is_running = False

        # Proxies e persistência sincronizam perfeitamente
        self.frame.compressor_checkbox.SetValue(True)
        self.assertTrue(checklist.IsChecked(5))
        self.assertTrue(self.frame.compressor_checkbox.GetValue())
        status, state = acc.GetState(6)
        self.assertTrue(bool(state & ui.wx.ACC_STATE_SYSTEM_CHECKED))

        self.frame.compressor_checkbox.SetValue(False)
        self.assertFalse(checklist.IsChecked(5))
        self.assertFalse(self.frame.compressor_checkbox.GetValue())
        status, state = acc.GetState(6)
        self.assertFalse(bool(state & ui.wx.ACC_STATE_SYSTEM_CHECKED))

        # Controle de intensidade de ruído permanece na caixa de limpeza
        self.assertIs(self.frame.noise_reduction_level.GetParent(), cleanup_box)

    def test_cleanup_checklist_toggle_and_running_protection(self) -> None:
        checklist = self.frame.cleanup_checklist

        # Alternar compressor (índice 5) aciona atualização de áudio profissional e grava
        checklist.Check(5, True)
        event = ui.wx.CommandEvent(ui.wx.EVT_CHECKLISTBOX.typeId, checklist.GetId())
        event.SetInt(5)
        event.SetEventObject(checklist)
        checklist.GetEventHandler().ProcessEvent(event)
        self.assertTrue(self.frame.compressor_checkbox.GetValue())
        self.assertTrue(self.store.save.call_args.args[0].compressor_enabled)

        # Quando a mesa estiver rodando, tentar ligar o redutor de ruído (índice 0) é impedido
        self.engine.is_running = True
        self.frame.preferences = replace(self.frame.preferences, noise_reduction_enabled=False)
        checklist.Check(0, True)
        event0 = ui.wx.CommandEvent(ui.wx.EVT_CHECKLISTBOX.typeId, checklist.GetId())
        event0.SetInt(0)
        event0.SetEventObject(checklist)
        with patch.object(self.frame, "_show_error") as show_error:
            checklist.GetEventHandler().ProcessEvent(event0)
            show_error.assert_called_once()
        # Deve ter sido revertido para False
        self.assertFalse(checklist.IsChecked(0))

    def test_voice_cleanup_shortcut_alt_d_focuses_checklist(self) -> None:
        self.key(ord("D"), alt=True)
        self.assertEqual(self.frame.notebook.GetSelection(), 2)
        self.assertEqual(self.frame.cleanup_checklist.GetSelection(), 0)

    def test_effect_shortcut_reveals_page_and_updates_without_restart(self) -> None:
        self.frame.reverb_checkbox.SetValue(False)
        self.key(ord("E"), alt=True)
        self.assertEqual(self.frame.notebook.GetSelection(), 1)
        self.assertTrue(self.frame.reverb_checkbox.GetValue())
        self.assertTrue(self.frame.reverb_level.IsEnabled())
        self.assertEqual(self.frame.reverb_checkbox.GetLabel(), "&Reverb")
        self.engine.update_settings.assert_called_once()
        self.engine.start.assert_not_called()
        self.engine.stop.assert_not_called()
        self.assertTrue(self.store.save.call_args.args[0].reverb_enabled)
        self.key(ord("E"), alt=True)
        self.assertFalse(self.frame.reverb_checkbox.GetValue())
        self.assertFalse(self.frame.reverb_level.IsEnabled())

    def test_monitor_uses_a_stable_native_checkbox_label(self) -> None:
        checkbox = self.frame.monitor_checkbox
        self.assertIsInstance(checkbox, ui.wx.CheckBox)
        self.assertEqual(checkbox.GetLabel(), "&Ouvir retorno")
        self.assertEqual(checkbox.GetName(), "Ouvir retorno")
        checkbox.SetValue(True)
        self.assertEqual(checkbox.GetLabel(), "&Ouvir retorno")
        self.assertEqual(self.engine.mock_calls, [])

    def test_native_toggle_event_updates_state_and_audio(self) -> None:
        button = self.frame.eq_checkbox
        button.SetValue(True)
        event = ui.wx.CommandEvent(ui.wx.EVT_TOGGLEBUTTON.typeId, button.GetId())
        event.SetEventObject(button)
        button.GetEventHandler().ProcessEvent(event)
        self.assertTrue(self.frame.eq_low.IsEnabled())
        self.assertTrue(self.frame.eq_clarity.IsEnabled())
        self.assertTrue(self.frame.eq_mid.IsEnabled())
        self.assertTrue(self.frame.eq_presence.IsEnabled())
        self.assertTrue(self.frame.eq_high.IsEnabled())
        self.engine.update_pro_audio_settings.assert_called_once()
        self.engine.start.assert_not_called()
        self.engine.stop.assert_not_called()

    def test_studio_eq_accessible_names_and_value_formatting(self) -> None:
        sliders = (
            (self.frame.eq_preamp, "Pré-amplificação / Ganho do equalizador"),
            (self.frame.eq_low, "Graves e Corpo (150 Hz)"),
            (self.frame.eq_clarity, "Clareza / Anti-Lata (450 Hz)"),
            (self.frame.eq_mid, "Proximidade (1,5 kHz)"),
            (self.frame.eq_presence, "Articulação e Presença (3,2 kHz)"),
            (self.frame.eq_high, "Brilho e Ar (8 kHz)"),
        )
        for slider, expected_name in sliders:
            acc = slider.GetAccessible()
            self.assertEqual(acc.GetName(0), (ui.wx.ACC_OK, expected_name))
            # Test 0 dB
            slider.SetValue(0)
            self.assertEqual(acc.GetValue(0), (ui.wx.ACC_OK, "0 dB"))
            # Test positive dB
            slider.SetValue(3)
            self.assertEqual(acc.GetValue(0), (ui.wx.ACC_OK, "3 dB"))
            # Test negative dB
            slider.SetValue(-2)
            self.assertEqual(acc.GetValue(0), (ui.wx.ACC_OK, "menos 2 dB"))

    def test_volume_sliders_accessible_formatting(self) -> None:
        acc_mic = self.frame.microphone_volume.GetAccessible()
        self.frame.microphone_volume.SetValue(150)
        self.assertEqual(acc_mic.GetValue(0), (ui.wx.ACC_OK, "150 por cento"))
        self.frame.microphone_volume.SetValue(200)
        self.assertEqual(acc_mic.GetValue(0), (ui.wx.ACC_OK, "200 por cento"))

        acc_proc = self.frame.process_volume.GetAccessible()
        self.frame.process_volume.SetValue(100)
        self.assertEqual(acc_proc.GetValue(0), (ui.wx.ACC_OK, "100 por cento"))
        self.frame.process_volume.SetValue(200)
        self.assertEqual(acc_proc.GetValue(0), (ui.wx.ACC_OK, "200 por cento"))

    def test_microphone_gain_boost_and_slider_mapping(self) -> None:
        # Range 0 to 200, where 25 is 100% unity gain (1.0x), 50 is 2.0x, 100 is 4.0x, 200 is 8.0x boost (+18 dB)
        self.frame.microphone_volume.SetValue(0)
        self.assertEqual(self.frame._microphone_gain(), 0.0)

        self.frame.microphone_volume.SetValue(25)
        self.assertAlmostEqual(self.frame._microphone_gain(), 1.0)

        self.frame.microphone_volume.SetValue(50)
        self.assertAlmostEqual(self.frame._microphone_gain(), 2.0)

        self.frame.microphone_volume.SetValue(100)
        self.assertAlmostEqual(self.frame._microphone_gain(), 4.0)

        self.frame.microphone_volume.SetValue(200)
        self.assertAlmostEqual(self.frame._microphone_gain(), 8.0)

        # Mute should force 0.0 regardless of slider value
        self.frame._microphone_muted = True
        self.assertEqual(self.frame._microphone_gain(), 0.0)
        self.frame._microphone_muted = False
        self.assertAlmostEqual(self.frame._microphone_gain(), 8.0)

    def test_microphone_volume_slider_change_dispatches_gain_to_engine(self) -> None:
        self.frame.microphone_volume.SetValue(200)
        self.frame.process_volume.SetValue(100)
        self.frame._on_native_volume_changed(ui.wx.CommandEvent())
        self.engine.set_volumes.assert_called_with(8.0, 1.0)

    def test_studio_eq_preset_selection_moves_sliders_and_updates_labels(self) -> None:
        choice = self.frame.eq_preset_choice
        idx = choice.FindString("Voz Encorpada / Rádio")
        self.assertNotEqual(idx, ui.wx.NOT_FOUND)
        choice.SetSelection(idx)
        self.frame._on_eq_preset_changed(ui.wx.CommandEvent())

        self.assertTrue(self.frame.eq_highpass_checkbox.GetValue())
        self.assertEqual(self.frame.eq_preamp.GetValue(), 1)
        self.assertEqual(self.frame.eq_low.GetValue(), 5)
        self.assertEqual(self.frame.eq_clarity.GetValue(), -3)
        self.assertEqual(self.frame.eq_mid.GetValue(), 2)
        self.assertEqual(self.frame.eq_presence.GetValue(), 2)
        self.assertEqual(self.frame.eq_high.GetValue(), 0)

        self.assertEqual(self.frame.eq_preamp_val_label.GetLabel(), "+1 dB")
        self.assertEqual(self.frame.eq_low_val_label.GetLabel(), "+5 dB")
        self.assertEqual(self.frame.eq_clarity_val_label.GetLabel(), "-3 dB")
        self.assertEqual(self.frame.eq_mid_val_label.GetLabel(), "+2 dB")
        self.assertEqual(self.frame.eq_presence_val_label.GetLabel(), "+2 dB")
        self.assertEqual(self.frame.eq_high_val_label.GetLabel(), "0 dB")

    def test_studio_eq_manual_slider_change_switches_to_custom_preset(self) -> None:
        self.frame.eq_preset_choice.SetStringSelection("Padrão")
        self.frame.eq_low.SetValue(4)
        self.frame._on_eq_slider_changed(self.frame.eq_low)
        self.assertEqual(self.frame.eq_preset_choice.GetStringSelection(), "Personalizado")

    def test_studio_eq_reset_button_restores_flat_and_standard_preset(self) -> None:
        self.frame.eq_highpass_checkbox.SetValue(True)
        self.frame.eq_dehiss_checkbox.SetValue(True)
        self.frame.eq_preamp.SetValue(-3)
        self.frame.eq_low.SetValue(5)
        self.frame.eq_high.SetValue(-4)
        self.frame.eq_preset_choice.SetStringSelection("Personalizado")

        self.frame._on_eq_reset_clicked(ui.wx.CommandEvent())

        self.assertFalse(self.frame.eq_highpass_checkbox.GetValue())
        self.assertFalse(self.frame.eq_dehiss_checkbox.GetValue())
        self.assertEqual(self.frame.eq_preamp.GetValue(), 0)
        self.assertEqual(self.frame.eq_low.GetValue(), 0)
        self.assertEqual(self.frame.eq_clarity.GetValue(), 0)
        self.assertEqual(self.frame.eq_mid.GetValue(), 0)
        self.assertEqual(self.frame.eq_presence.GetValue(), 0)
        self.assertEqual(self.frame.eq_high.GetValue(), 0)
        self.assertEqual(self.frame.eq_preset_choice.GetStringSelection(), "Padrão")
        self.assertEqual(self.frame.eq_preamp_val_label.GetLabel(), "0 dB")
        self.assertEqual(self.frame.eq_low_val_label.GetLabel(), "0 dB")

    def test_studio_eq_visibility_rules(self) -> None:
        # 1. EQ disabled: preset combo, highpass checkbox and sliders are hidden
        self.frame.eq_checkbox.SetValue(False)
        self.frame._on_eq_enabled_toggled(ui.wx.CommandEvent())
        self.assertFalse(self.frame.eq_preset_choice.IsShown())
        self.assertFalse(self.frame.eq_highpass_checkbox.IsShown())
        self.assertFalse(self.frame.eq_dehiss_checkbox.IsShown())
        self.assertFalse(self.frame.box_preamp.IsShown())
        self.assertFalse(self.frame.box_graves.IsShown())
        self.assertFalse(self.frame.box_medios.IsShown())
        self.assertFalse(self.frame.box_agudos.IsShown())
        self.assertFalse(self.frame.eq_save_preset_button.IsShown())
        self.assertFalse(self.frame.eq_reset_button.IsShown())
        self.assertFalse(self.frame.eq_delete_preset_button.IsShown())

        # 2. EQ enabled with fixed preset: preset combo is shown, highpass checkbox and sliders are hidden
        self.frame.eq_checkbox.SetValue(True)
        self.frame.eq_preset_choice.SetStringSelection("Voz de Estúdio")
        self.frame._on_eq_preset_changed(ui.wx.CommandEvent())
        self.assertTrue(self.frame.eq_preset_choice.IsShown())
        self.assertFalse(self.frame.eq_highpass_checkbox.IsShown())
        self.assertFalse(self.frame.eq_dehiss_checkbox.IsShown())
        self.assertFalse(self.frame.box_preamp.IsShown())
        self.assertFalse(self.frame.box_graves.IsShown())
        self.assertFalse(self.frame.box_medios.IsShown())
        self.assertFalse(self.frame.box_agudos.IsShown())
        self.assertFalse(self.frame.eq_save_preset_button.IsShown())
        self.assertFalse(self.frame.eq_reset_button.IsShown())
        self.assertFalse(self.frame.eq_delete_preset_button.IsShown())

        # 3. EQ enabled with "Personalizado": preset combo, highpass checkbox and sliders are shown
        self.frame.eq_preset_choice.SetStringSelection("Personalizado")
        self.frame._on_eq_preset_changed(ui.wx.CommandEvent())
        self.assertTrue(self.frame.eq_preset_choice.IsShown())
        self.assertTrue(self.frame.eq_highpass_checkbox.IsShown())
        self.assertTrue(self.frame.eq_dehiss_checkbox.IsShown())
        self.assertTrue(self.frame.box_preamp.IsShown())
        self.assertTrue(self.frame.box_graves.IsShown())
        self.assertTrue(self.frame.box_medios.IsShown())
        self.assertTrue(self.frame.box_agudos.IsShown())
        self.assertTrue(self.frame.eq_save_preset_button.IsShown())
        self.assertTrue(self.frame.eq_reset_button.IsShown())
        self.assertFalse(self.frame.eq_delete_preset_button.IsShown())

        # 4. EQ enabled with custom preset: delete button is shown, sliders and save are hidden
        self.frame._custom_eq_presets["Meu Preset"] = (2.0, True, 1.0, 0.0, 2.0, 3.0, 1.0)
        self.frame._refresh_eq_preset_choices("Meu Preset")
        self.frame._on_eq_preset_changed(ui.wx.CommandEvent())
        self.assertTrue(self.frame.eq_delete_preset_button.IsShown())
        self.assertFalse(self.frame.eq_save_preset_button.IsShown())
        self.assertFalse(self.frame.box_preamp.IsShown())

    def test_voice_page_visibility_rules(self) -> None:
        # Reverb visibility
        self.frame.reverb_checkbox.SetValue(False)
        self.frame._update_reverb_controls()
        self.assertFalse(self.frame.reverb_level.IsShown())
        self.assertFalse(self.frame.reverb_level_label.IsShown())
        self.frame.reverb_checkbox.SetValue(True)
        self.frame._update_reverb_controls()
        self.assertTrue(self.frame.reverb_level.IsShown())
        self.assertTrue(self.frame.reverb_level_label.IsShown())

        # Voice pitch visibility
        self.frame.voice_checkbox.SetValue(False)
        self.frame._update_voice_controls()
        self.assertFalse(self.frame.voice_pitch.IsShown())
        self.assertFalse(self.frame.voice_pitch_label.IsShown())
        self.frame.voice_checkbox.SetValue(True)
        self.frame._update_voice_controls()
        self.assertTrue(self.frame.voice_pitch.IsShown())
        self.assertTrue(self.frame.voice_pitch_label.IsShown())

        # Creative effects visibility
        self.frame.creative_choice.SetSelection(0)
        self.frame.modulation_choice.SetSelection(0)
        self.frame.ambience_choice.SetSelection(0)
        self.frame.delay_checkbox.SetValue(False)
        self.frame._update_creative_controls()
        self.assertFalse(self.frame.style_intensity.IsShown())
        self.assertFalse(self.frame.modulation_intensity.IsShown())
        self.assertFalse(self.frame.ambience_intensity.IsShown())
        self.assertFalse(self.frame.delay_level.IsShown())

        self.frame.creative_choice.SetSelection(1)
        self.frame.delay_checkbox.SetValue(True)
        self.frame._update_creative_controls()
        self.assertTrue(self.frame.style_intensity.IsShown())
        self.assertTrue(self.frame.delay_level.IsShown())

    def test_studio_eq_custom_preset_save_and_select(self) -> None:
        self.frame.eq_checkbox.SetValue(True)
        self.frame.eq_preset_choice.SetStringSelection("Personalizado")
        self.frame.eq_highpass_checkbox.SetValue(True)
        self.frame.eq_preamp.SetValue(3)
        self.frame.eq_low.SetValue(5)
        self.frame.eq_clarity.SetValue(-2)
        self.frame.eq_mid.SetValue(4)
        self.frame.eq_presence.SetValue(1)
        self.frame.eq_high.SetValue(2)

        mock_dlg = Mock()
        mock_dlg.ShowModal.return_value = ui.wx.ID_OK
        mock_dlg.GetValue.return_value = "Voz Especial"
        mock_dlg.__enter__ = Mock(return_value=mock_dlg)
        mock_dlg.__exit__ = Mock(return_value=None)

        with patch("mini_mesa.ui.wx.TextEntryDialog", return_value=mock_dlg):
            self.frame._on_eq_save_preset_clicked(ui.wx.CommandEvent())

        self.assertIn("Voz Especial", self.frame._custom_eq_presets)
        self.assertEqual(
            self.frame._custom_eq_presets["Voz Especial"],
            (3.0, True, 5.0, -2.0, 4.0, 1.0, 2.0),
        )
        self.assertEqual(self.frame.eq_preset_choice.GetStringSelection(), "Voz Especial")
        self.assertIn("Voz Especial", self.frame._build_eq_preset_choices())
        self.store.save.assert_called()

    def test_studio_eq_custom_preset_save_validation(self) -> None:
        self.frame.eq_checkbox.SetValue(True)
        self.frame.eq_preset_choice.SetStringSelection("Personalizado")

        # 1. Empty name should show warning and not save
        mock_dlg = Mock()
        mock_dlg.ShowModal.return_value = ui.wx.ID_OK
        mock_dlg.GetValue.return_value = "   "
        mock_dlg.__enter__ = Mock(return_value=mock_dlg)
        mock_dlg.__exit__ = Mock(return_value=None)

        with patch("mini_mesa.ui.wx.TextEntryDialog", return_value=mock_dlg), patch(
            "mini_mesa.ui.wx.MessageBox"
        ) as mock_msg:
            self.frame._on_eq_save_preset_clicked(ui.wx.CommandEvent())
            mock_msg.assert_called_once()
            self.assertIn("em branco", mock_msg.call_args[0][0])

        # 2. Reserved factory name should show warning and not save
        for reserved in ("Padrão", "Voz de Estúdio", "Personalizado"):
            mock_dlg.GetValue.return_value = reserved
            with patch("mini_mesa.ui.wx.TextEntryDialog", return_value=mock_dlg), patch(
                "mini_mesa.ui.wx.MessageBox"
            ) as mock_msg:
                self.frame._on_eq_save_preset_clicked(ui.wx.CommandEvent())
                mock_msg.assert_called_once()
                self.assertIn("reservado", mock_msg.call_args[0][0])

        # 3. Existing preset with replace declined
        self.frame._custom_eq_presets["Já Existe"] = (0.0, False, 0.0, 0.0, 0.0, 0.0, 0.0)
        mock_dlg.GetValue.return_value = "Já Existe"
        with patch("mini_mesa.ui.wx.TextEntryDialog", return_value=mock_dlg), patch(
            "mini_mesa.ui.wx.MessageBox", return_value=ui.wx.NO
        ):
            self.frame._on_eq_save_preset_clicked(ui.wx.CommandEvent())
            self.assertEqual(
                self.frame._custom_eq_presets["Já Existe"],
                (0.0, False, 0.0, 0.0, 0.0, 0.0, 0.0),
            )

    def test_studio_eq_custom_preset_delete(self) -> None:
        self.frame._custom_eq_presets["teste 1"] = (2.0, True, 1.0, 0.0, 0.0, 0.0, 1.0)
        self.frame._refresh_eq_preset_choices("teste 1")
        self.frame._on_eq_preset_changed(ui.wx.CommandEvent())
        self.assertEqual(self.frame.eq_preset_choice.GetStringSelection(), "teste 1")

        # 1. Cancelar exclusão: preset deve ser mantido
        with patch("mini_mesa.ui.wx.MessageBox", return_value=ui.wx.NO):
            self.frame._on_eq_delete_preset_clicked(ui.wx.CommandEvent())
            self.assertIn("teste 1", self.frame._custom_eq_presets)

        # 2. Confirmar exclusão: redireciona para "Padrão", migra foco e restaura equalização plana
        with patch("mini_mesa.ui.wx.MessageBox", return_value=ui.wx.YES), \
             patch.object(self.frame, "_focus_control") as mock_focus:
            self.frame._on_eq_delete_preset_clicked(ui.wx.CommandEvent())
            self.assertNotIn("teste 1", self.frame._custom_eq_presets)
            self.assertEqual(self.frame.eq_preset_choice.GetStringSelection(), "Padrão")
            self.assertFalse(self.frame.eq_delete_preset_button.IsShown())
            self.assertEqual(self.frame.eq_preamp.GetValue(), 0)
            self.assertEqual(self.frame.eq_low.GetValue(), 0)
            self.assertEqual(self.frame.eq_clarity.GetValue(), 0)
            self.assertEqual(self.frame.eq_mid.GetValue(), 0)
            self.assertEqual(self.frame.eq_presence.GetValue(), 0)
            self.assertEqual(self.frame.eq_high.GetValue(), 0)
            self.assertFalse(self.frame.eq_highpass_checkbox.GetValue())
            mock_focus.assert_called_with(self.frame.eq_preset_choice)

    def test_studio_eq_custom_profile_full_lifecycle_save_switch_and_delete(self) -> None:
        self.frame.eq_checkbox.SetValue(True)
        self.frame.eq_highpass_checkbox.SetValue(True)
        self.frame.eq_preamp.SetValue(4)
        self.frame.eq_low.SetValue(5)
        self.frame.eq_clarity.SetValue(-3)
        self.frame.eq_mid.SetValue(2)
        self.frame.eq_presence.SetValue(3)
        self.frame.eq_high.SetValue(1)
        self.frame.eq_preset_choice.SetStringSelection("Personalizado")

        # 1. Salvar perfil como "teste 1"
        mock_dlg = Mock()
        mock_dlg.ShowModal.return_value = ui.wx.ID_OK
        mock_dlg.GetValue.return_value = "teste 1"
        mock_dlg.__enter__ = Mock(return_value=mock_dlg)
        mock_dlg.__exit__ = Mock(return_value=None)

        with patch("mini_mesa.ui.wx.TextEntryDialog", return_value=mock_dlg):
            self.frame._on_eq_save_preset_clicked(ui.wx.CommandEvent())

        self.assertIn("teste 1", self.frame._custom_eq_presets)
        self.assertEqual(
            self.frame._custom_eq_presets["teste 1"],
            (4.0, True, 5.0, -3.0, 2.0, 3.0, 1.0),
        )
        self.assertEqual(self.frame.eq_preset_choice.GetStringSelection(), "teste 1")
        self.assertIn("teste 1", self.frame._build_eq_preset_choices())

        # 2. Alternar para outro preset de fábrica ("Voz Suave")
        self.frame.eq_preset_choice.SetStringSelection("Voz Suave")
        self.frame._on_eq_preset_changed(ui.wx.CommandEvent())
        self.assertEqual(self.frame.eq_low.GetValue(), 4)
        self.assertEqual(self.frame.eq_high.GetValue(), -4)

        # 3. Retornar ao perfil personalizado recém-salvo ("teste 1")
        self.frame.eq_preset_choice.SetStringSelection("teste 1")
        self.frame._on_eq_preset_changed(ui.wx.CommandEvent())
        self.assertTrue(self.frame.eq_highpass_checkbox.GetValue())
        self.assertEqual(self.frame.eq_preamp.GetValue(), 4)
        self.assertEqual(self.frame.eq_low.GetValue(), 5)
        self.assertEqual(self.frame.eq_clarity.GetValue(), -3)
        self.assertEqual(self.frame.eq_mid.GetValue(), 2)
        self.assertEqual(self.frame.eq_presence.GetValue(), 3)
        self.assertEqual(self.frame.eq_high.GetValue(), 1)

        # 4. Excluir a predefinição "teste 1" -> cursor migra para "Padrão" e mantém equalização no padrão
        with patch("mini_mesa.ui.wx.MessageBox", return_value=ui.wx.YES), \
             patch.object(self.frame, "_focus_control") as mock_focus:
            self.frame._on_eq_delete_preset_clicked(ui.wx.CommandEvent())

        self.assertNotIn("teste 1", self.frame._custom_eq_presets)
        self.assertNotIn("teste 1", self.frame._build_eq_preset_choices())
        self.assertEqual(self.frame.eq_preset_choice.GetStringSelection(), "Padrão")
        self.assertEqual(self.frame.eq_preamp.GetValue(), 0)
        self.assertEqual(self.frame.eq_low.GetValue(), 0)
        self.assertEqual(self.frame.eq_clarity.GetValue(), 0)
        self.assertEqual(self.frame.eq_mid.GetValue(), 0)
        self.assertEqual(self.frame.eq_presence.GetValue(), 0)
        self.assertEqual(self.frame.eq_high.GetValue(), 0)
        self.assertFalse(self.frame.eq_highpass_checkbox.GetValue())
        mock_focus.assert_called_with(self.frame.eq_preset_choice)
        self.store.save.assert_called()

    def test_studio_eq_keyboard_navigation_keys(self) -> None:
        slider = self.frame.eq_mid
        slider.SetValue(0)

        class FakeKeyEvent:
            def __init__(self, key: int) -> None:
                self.key = key
                self.skipped = False

            def GetKeyCode(self) -> int:
                return self.key

            def Skip(self) -> None:
                self.skipped = True

        # PageUp: +3 dB
        self.frame._on_eq_slider_key_down(slider, FakeKeyEvent(ui.wx.WXK_PAGEUP))
        self.assertEqual(slider.GetValue(), 3)

        # PageDown: -3 dB
        self.frame._on_eq_slider_key_down(slider, FakeKeyEvent(ui.wx.WXK_PAGEDOWN))
        self.assertEqual(slider.GetValue(), 0)

        # Home: -16 dB
        self.frame._on_eq_slider_key_down(slider, FakeKeyEvent(ui.wx.WXK_HOME))
        self.assertEqual(slider.GetValue(), -16)

        # End: +16 dB
        self.frame._on_eq_slider_key_down(slider, FakeKeyEvent(ui.wx.WXK_END))
        self.assertEqual(slider.GetValue(), 16)

        # Arrow down: -1 dB
        self.frame._on_eq_slider_key_down(slider, FakeKeyEvent(ui.wx.WXK_DOWN))
        self.assertEqual(slider.GetValue(), 15)

        # Arrow up: +1 dB
        self.frame._on_eq_slider_key_down(slider, FakeKeyEvent(ui.wx.WXK_UP))
        self.assertEqual(slider.GetValue(), 16)

    def test_volume_sliders_keyboard_navigation_keys(self) -> None:
        mic_slider = self.frame.microphone_volume
        proc_slider = self.frame.process_volume

        class FakeKeyEvent:
            def __init__(self, key: int) -> None:
                self.key = key
                self.skipped = False

            def GetKeyCode(self) -> int:
                return self.key

            def Skip(self) -> None:
                self.skipped = True

        # Test line size and page size configuration
        self.assertEqual(mic_slider.GetLineSize(), 5)
        self.assertEqual(mic_slider.GetPageSize(), 25)
        self.assertEqual(proc_slider.GetLineSize(), 5)
        self.assertEqual(proc_slider.GetPageSize(), 25)

        # Microphone volume navigation: step is 5, page step is 25
        mic_slider.SetValue(100)
        proc_slider.SetValue(100)

        # Arrow Up: +5%
        self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_UP))
        self.assertEqual(mic_slider.GetValue(), 105)

        # Arrow Right: +5%
        self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_RIGHT))
        self.assertEqual(mic_slider.GetValue(), 110)

        # Numpad Up: +5%
        self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_NUMPAD_UP))
        self.assertEqual(mic_slider.GetValue(), 115)

        # Arrow Down: -5%
        self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_DOWN))
        self.assertEqual(mic_slider.GetValue(), 110)

        # Arrow Left: -5%
        self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_LEFT))
        self.assertEqual(mic_slider.GetValue(), 105)

        # Numpad Down: -5%
        self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_NUMPAD_DOWN))
        self.assertEqual(mic_slider.GetValue(), 100)

        # PageUp: +25%
        self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_PAGEUP))
        self.assertEqual(mic_slider.GetValue(), 125)

        # PageDown: -25%
        self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_PAGEDOWN))
        self.assertEqual(mic_slider.GetValue(), 100)

        # End: max (200%)
        self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_END))
        self.assertEqual(mic_slider.GetValue(), 200)

        # Up at max clamps at 200%
        self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_UP))
        self.assertEqual(mic_slider.GetValue(), 200)

        # Home: min (0%)
        self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_HOME))
        self.assertEqual(mic_slider.GetValue(), 0)

        # Down at min clamps at 0%
        self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_DOWN))
        self.assertEqual(mic_slider.GetValue(), 0)

        # Unhandled key calls Skip
        unhandled = FakeKeyEvent(ui.wx.WXK_TAB)
        self.frame._on_volume_slider_key_down(mic_slider, unhandled)
        self.assertTrue(unhandled.skipped)

        # Process volume navigation: Arrow Up increases by 5, Down decreases by 5
        proc_slider.SetValue(100)
        self.frame._on_volume_slider_key_down(proc_slider, FakeKeyEvent(ui.wx.WXK_UP))
        self.assertEqual(proc_slider.GetValue(), 105)
        self.frame._on_volume_slider_key_down(proc_slider, FakeKeyEvent(ui.wx.WXK_DOWN))
        self.assertEqual(proc_slider.GetValue(), 100)

        # Soundboard volume slider navigation: step is 5
        sb = self.frame.soundboard_panel
        self.assertEqual(sb.volume.GetLineSize(), 5)
        self.assertEqual(sb.volume.GetPageSize(), 25)
        sb.volume.SetValue(80)

        sb._on_volume_key_down(FakeKeyEvent(ui.wx.WXK_UP))
        self.assertEqual(sb.volume.GetValue(), 85)

        sb._on_volume_key_down(FakeKeyEvent(ui.wx.WXK_DOWN))
        self.assertEqual(sb.volume.GetValue(), 80)

        sb._on_volume_key_down(FakeKeyEvent(ui.wx.WXK_PAGEUP))
        self.assertEqual(sb.volume.GetValue(), 100)

        sb._on_volume_key_down(FakeKeyEvent(ui.wx.WXK_HOME))
        self.assertEqual(sb.volume.GetValue(), 0)

        sb._on_volume_key_down(FakeKeyEvent(ui.wx.WXK_END))
        self.assertEqual(sb.volume.GetValue(), 100)

        sb_unhandled = FakeKeyEvent(ui.wx.WXK_TAB)
        sb._on_volume_key_down(sb_unhandled)
        self.assertTrue(sb_unhandled.skipped)

    def test_without_tray_minimize_keeps_window_accessible(self) -> None:
        self.frame.Show()
        self.app.Yield()
        with patch.object(self.frame, "Hide") as hide:
            self.frame.Iconize(True)
            self.app.Yield()
            self.app.ProcessPendingEvents()
            self.assertTrue(self.frame.IsShown())
            hide.assert_not_called()
        self.frame.restore_from_tray()
        self.app.Yield()
        self.assertTrue(self.frame.IsShown())
        self.assertFalse(self.frame.IsIconized())
        self.engine.stop.assert_not_called()

    def test_window_toggle_shortcut_action_minimizes_and_restores_without_audio_changes(self) -> None:
        self.frame.Show()
        self.app.Yield()

        self.frame.toggle_window_visibility()
        self.app.Yield()
        self.assertTrue(self.frame.IsIconized())

        self.frame.toggle_window_visibility()
        self.app.Yield()
        self.assertTrue(self.frame.IsShown())
        self.assertFalse(self.frame.IsIconized())
        self.assertEqual(self.engine.mock_calls, [])

    def test_hotkey_settings_persist_window_toggle_and_windows_startup(self) -> None:
        dialog = Mock()
        dialog.ShowModal.return_value = ui.wx.ID_OK
        dialog.values = (False, "control", "alt", True, "control_alt", "Q", True)
        dialog.extra_shortcuts = (True, "control_alt", "S", True, "alt", "A")
        with (
            patch.object(ui, "HotkeySettingsDialog", return_value=dialog),
            patch.object(self.frame, "_apply_global_hotkeys", return_value=True),
            patch.object(ui, "configure_startup") as configure_startup,
        ):
            self.frame._on_hotkey_settings(None)

        self.assertTrue(self.frame.preferences.window_toggle_shortcut_enabled)
        self.assertEqual(self.frame.preferences.window_toggle_shortcut_modifier, "control_alt")
        self.assertEqual(self.frame.preferences.window_toggle_shortcut_key, "Q")
        self.assertTrue(self.frame.preferences.mic_mute_shortcut_enabled)
        self.assertEqual(self.frame.preferences.mic_mute_shortcut_key, "S")
        self.assertTrue(self.frame.preferences.table_toggle_shortcut_enabled)
        self.assertEqual(self.frame.preferences.table_toggle_shortcut_modifier, "alt")
        self.assertTrue(self.frame.preferences.launch_at_startup)
        configure_startup.assert_called_once_with(True)
        self.store.save.assert_called_once_with(self.frame.preferences)

    def test_hotkey_settings_refuse_two_shortcuts_with_the_same_combination(self) -> None:
        dialog = Mock()
        dialog.ShowModal.return_value = ui.wx.ID_OK
        dialog.values = (False, "control", "alt", True, "control_alt", "Q", False)
        dialog.extra_shortcuts = (True, "control_alt", "Q", False, "alt", "A")
        with (
            patch.object(ui, "HotkeySettingsDialog", return_value=dialog),
            patch.object(self.frame, "_apply_global_hotkeys", return_value=True) as apply,
            patch.object(self.frame, "_show_error") as show_error,
        ):
            self.frame._on_hotkey_settings(None)

        show_error.assert_called_once()
        apply.assert_not_called()
        self.assertFalse(self.frame.preferences.mic_mute_shortcut_enabled)
        self.store.save.assert_not_called()

    def test_mute_shortcut_silences_and_restores_the_microphone_without_stopping_the_mixer(self) -> None:
        self.frame.microphone_volume.SetValue(50)
        self.frame.process_volume.SetValue(100)
        with patch.object(self.frame, "_play_feedback") as feedback:
            self.frame.toggle_microphone_mute()
            self.engine.set_volumes.assert_called_with(0.0, 1.0)
            self.assertTrue(self.frame.mute_checkbox.GetValue())
            feedback.assert_called_with("mute", force=True)

            self.frame.toggle_microphone_mute()
            self.engine.set_volumes.assert_called_with(2.0, 1.0)
            self.assertFalse(self.frame.mute_checkbox.GetValue())
            feedback.assert_called_with("unmute", force=True)
        self.engine.stop.assert_not_called()

    def test_mute_survives_moving_the_volume_slider_and_restarting_the_mixer(self) -> None:
        self.frame.toggle_microphone_mute()
        self.engine.set_volumes.reset_mock()
        self.frame.microphone_volume.SetValue(80)
        self.frame._on_native_volume_changed(ui.wx.CommandEvent())
        self.engine.set_volumes.assert_called_with(0.0, self.frame.process_volume.GetValue() / 100.0)

    def test_table_shortcut_toggles_the_mixer_and_answers_with_a_sound(self) -> None:
        with (
            patch.object(self.frame, "_play_feedback") as feedback,
            patch.object(self.frame, "_on_toggle") as toggle,
        ):
            toggle.side_effect = lambda _event: setattr(self.engine, "is_running", False)
            self.frame.toggle_table_from_shortcut()
            toggle.assert_called_once_with(None)
            feedback.assert_called_once_with("stop", force=True)

    def test_minimize_hides_and_notifies_then_restore_stays_visible(self) -> None:
        tray = Mock(is_available=True)
        self.frame._tray_icon = tray
        try:
            self.frame.Show()
            self.app.Yield()
            self.frame.Iconize(True)
            self.app.Yield()
            self.app.ProcessPendingEvents()
            self.assertFalse(self.frame.IsShown())
            tray.notify_minimized.assert_called_once_with()
            generation = self.frame._minimize_generation
            self.frame.restore_from_tray()
            self.frame._hide_to_tray(generation)
            self.app.Yield()
            self.app.ProcessPendingEvents()
            self.assertTrue(self.frame.IsShown())
            self.assertFalse(self.frame.IsIconized())
            self.frame.Iconize(True)
            self.app.Yield()
            self.app.ProcessPendingEvents()
            self.assertFalse(self.frame.IsShown())
            self.assertEqual(tray.notify_minimized.call_count, 2)
            self.engine.stop.assert_not_called()
        finally:
            self.frame._tray_icon = None

    def test_restore_cancels_pending_hide_before_it_runs(self) -> None:
        self.frame._tray_icon = Mock(is_available=True)
        try:
            self.frame.Show()
            self.app.Yield()
            with patch.object(ui.wx, "CallAfter") as pending:
                self.frame.Iconize(True)
                self.app.Yield()
            hide_calls = [call for call in pending.call_args_list
                          if call.args[0] == self.frame._hide_to_tray]
            self.assertTrue(hide_calls)
            self.frame.restore_from_tray()
            for call in hide_calls:
                call.args[0](*call.args[1:])
            self.app.Yield()
            self.assertTrue(self.frame.IsShown())
            self.assertFalse(self.frame.IsIconized())
            self.frame._tray_icon.notify_minimized.assert_not_called()
        finally:
            self.frame._tray_icon = None

    def test_notification_explains_how_to_restore_without_changing_audio(self) -> None:
        tray = Mock(is_available=True)
        ui.SystemTrayIcon.notify_minimized(tray)
        title, message, *_ = tray.ShowBalloon.call_args.args
        self.assertEqual(title, "Mini Mesa minimizada")
        self.assertEqual(message, "A Mini Mesa está minimizada. Você pode restaurá-la pela bandeja do sistema.")
        tray.ShowBalloon.side_effect = ui.wx.wxAssertionError("notifications unavailable")
        ui.SystemTrayIcon.notify_minimized(tray)
        self.assertEqual(self.engine.mock_calls, [])

    def test_tray_open_menu_restores_hidden_window(self) -> None:
        self.frame.Show()
        self.frame.Iconize(True)
        self.frame.Hide()
        icon = ui.SystemTrayIcon(self.frame)
        try:
            icon.ProcessEvent(ui.wx.CommandEvent(ui.wx.EVT_MENU.typeId, int(icon._restore_id)))
            self.app.Yield()
            self.app.ProcessPendingEvents()
            self.assertTrue(self.frame.IsShown())
            self.assertFalse(self.frame.IsIconized())
        finally:
            icon.RemoveIcon()
            icon.Destroy()

    def test_start_always_routes_effects_to_selected_headphones(self) -> None:
        self.frame.input_choice.Set(["Microfone"])
        self.frame.input_choice.SetSelection(0)
        self.frame.output_choice.Set(["Cabo virtual"])
        self.frame.output_choice.SetSelection(0)
        self.frame.monitor_choice.Set(["Fones"])
        self.frame.monitor_choice.SetSelection(0)
        self.frame.monitor_checkbox.SetValue(False)
        self.frame._start_selected_route()
        self.engine.set_volumes.assert_called_once_with(4.0, 1.0)
        self.engine.start.assert_called_once_with(
            "Microfone", "Cabo virtual", None, effects_output="Fones"
        )
        self.assertTrue(self.frame.monitor_choice.IsEnabled())

    def test_failed_effects_device_change_restores_previous_headphones(self) -> None:
        self.frame.monitor_choice.Set(["Fones antigos", "Fones novos"])
        self.frame.monitor_choice.SetSelection(1)
        self.engine.update_monitor.side_effect = RuntimeError("device busy")
        with patch.object(self.frame, "_show_error"):
            self.frame._update_running_monitor(None, "Fones antigos")
        self.assertEqual(self.frame.monitor_choice.GetStringSelection(), "Fones antigos")
        self.assertFalse(self.frame.monitor_checkbox.GetValue())
        self.assertTrue(self.frame.monitor_choice.IsEnabled())

    def test_monitor_choice_visibility_matches_monitor_checkbox_state(self) -> None:
        self.frame.monitor_checkbox.SetValue(False)
        self.frame._update_monitor_choice_visibility()
        self.assertFalse(self.frame.monitor_choice.IsShown())
        self.assertFalse(self.frame.monitor_label.IsShown())

        self.frame.monitor_checkbox.SetValue(True)
        self.frame._update_monitor_choice_visibility()
        self.assertTrue(self.frame.monitor_choice.IsShown())
        self.assertTrue(self.frame.monitor_label.IsShown())

        self.frame.monitor_checkbox.SetValue(False)
        self.frame._update_monitor_choice_visibility()
        self.assertFalse(self.frame.monitor_choice.IsShown())
        self.assertFalse(self.frame.monitor_label.IsShown())

    def test_news_appear_once_per_version_and_remain_saved_with_other_preferences(self) -> None:
        self.frame.preferences = replace(self.frame.preferences, last_seen_news_version="1.0.0")
        with patch.object(ui, "ReleaseNotesDialog") as dialog, patch.object(ui, "can_self_update", return_value=False):
            self.frame._show_startup_information()
            self.frame._show_startup_information()
            dialog.return_value.ShowModal.assert_called_once()
            dialog.return_value.Destroy.assert_called_once()
        self.frame._save_preferences()
        self.assertEqual(self.store.save.call_args.args[0].last_seen_news_version, ui.__version__)

    def test_news_can_be_reopened_manually(self) -> None:
        with patch.object(ui, "ReleaseNotesDialog") as dialog:
            self.frame._on_release_notes(None)
            dialog.return_value.ShowModal.assert_called_once()

    def test_missing_news_do_not_mark_version_as_seen(self) -> None:
        self.frame.preferences = replace(self.frame.preferences, last_seen_news_version="1.0.0")
        with patch.object(ui, "load_release_notes", side_effect=FileNotFoundError()), patch.object(self.frame, "_show_error") as error:
            self.frame._on_release_notes(None)
            error.assert_called_once()
        self.assertEqual(self.frame.preferences.last_seen_news_version, "1.0.0")

    def test_news_save_failure_allows_retry(self) -> None:
        self.frame.preferences = replace(self.frame.preferences, last_seen_news_version="1.0.0")
        self.store.save.side_effect = OSError("disk full")
        with patch.object(ui, "ReleaseNotesDialog"):
            self.frame._on_release_notes(None)
        self.assertEqual(self.frame.preferences.last_seen_news_version, "1.0.0")

    def test_news_dialog_has_native_readable_text_and_escape(self) -> None:
        text = ui.load_release_notes()
        dialog = ui.ReleaseNotesDialog(self.frame, text)
        try:
            self.assertIn(ui.__version__, dialog.news_text.GetName())
            self.assertEqual(dialog.news_text.GetValue(), text)
            self.assertFalse(dialog.news_text.IsEditable())
            self.assertEqual(dialog.GetEscapeId(), ui.wx.ID_OK)
        finally:
            dialog.Destroy()

    def test_soundboard_menu_reveals_embedded_controls(self) -> None:
        self.frame._on_open_soundboard(None)
        self.assertEqual(self.frame.notebook.GetSelection(), 4)
        self.assertTrue(self.frame.soundboard_panel.IsShown())
        self.assertEqual(self.engine.mock_calls, [])


    def test_invalid_presets_do_not_crash_with_stopiteration(self) -> None:
        """Fallback to index 0 when unknown or legacy presets are present in preferences."""
        prefs = replace(
            self.frame.preferences,
            voice_preset="preset_fantasma",
            creative_effect_preset="estilo_fantasma",
            modulation_effect="mod_fantasma",
            ambience_preset="ambiente_fantasma",
        )
        with patch.object(self.frame, "_refresh_devices"):
            self.frame._apply_loaded_preferences(prefs)
        self.assertEqual(self.frame.voice_preset_choice.GetSelection(), 0)
        self.assertEqual(self.frame.creative_choice.GetSelection(), 0)
        self.assertEqual(self.frame.modulation_choice.GetSelection(), 0)
        self.assertEqual(self.frame.ambience_choice.GetSelection(), 0)

    def test_factory_preset_initializes_slider_values_on_screen(self) -> None:
        """Factory presets populate sliders on screen with preset values (not 0 dB)."""
        prefs = replace(self.frame.preferences, eq_preset="Voz de Estúdio")
        with patch.object(self.frame, "_refresh_devices"):
            self.frame._apply_loaded_preferences(prefs)
        self.assertEqual(self.frame.eq_preset_choice.GetStringSelection(), "Voz de Estúdio")
        self.assertEqual(self.frame.eq_preamp.GetValue(), 2)
        self.assertTrue(self.frame.eq_highpass_checkbox.GetValue())
        self.assertEqual(self.frame.eq_low.GetValue(), 4)
        self.assertEqual(self.frame.eq_clarity.GetValue(), -2)
        self.assertEqual(self.frame.eq_mid.GetValue(), 2)
        self.assertEqual(self.frame.eq_presence.GetValue(), 4)
        self.assertEqual(self.frame.eq_high.GetValue(), 2)

    def test_pro_audio_settings_bypasses_filters_when_eq_disabled(self) -> None:
        """When equalizer is unchecked, highpass and dehiss are bypassed in pro audio settings."""
        self.frame.eq_checkbox.SetValue(False)
        self.frame.eq_highpass_checkbox.SetValue(True)
        self.frame.eq_dehiss_checkbox.SetValue(True)
        settings = self.frame._current_pro_audio_settings()
        self.assertFalse(settings.eq_enabled)
        self.assertFalse(settings.eq_highpass_enabled)
        self.assertFalse(settings.eq_dehiss_enabled)

    def test_pro_audio_changed_announces_correct_control(self) -> None:
        """_on_pro_audio_changed does not hijack status text with checklist selection."""
        self.frame.engine.is_running = False
        self.frame.cleanup_checklist.SetSelection(1)  # Gate de ruído

        # Disparar evento no eq_checkbox anuncia o equalizador, não a checklist
        self.frame.eq_checkbox.SetValue(True)
        ev_eq = ui.wx.CommandEvent(ui.wx.EVT_BUTTON.typeId, self.frame.eq_checkbox.GetId())
        ev_eq.SetEventObject(self.frame.eq_checkbox)
        with patch.object(self.frame, "SetStatusText") as set_status:
            self.frame._on_pro_audio_changed(ev_eq)
            set_status.assert_called_with("Equalizador ativado.")

        # Disparar evento na checklist anuncia o item específico do evento
        self.frame.cleanup_checklist.Check(2, True)
        ev_check = ui.wx.CommandEvent(ui.wx.EVT_CHECKLISTBOX.typeId, self.frame.cleanup_checklist.GetId())
        ev_check.SetInt(2)
        ev_check.SetEventObject(self.frame.cleanup_checklist)
        with patch.object(self.frame, "SetStatusText") as set_status:
            self.frame._on_pro_audio_changed(ev_check)
            set_status.assert_called_with("De-esser marcado.")

    def test_safe_choice_lookups_with_not_found_selection(self) -> None:
        """Choice controls with NOT_FOUND selection (-1) default safely to first item."""
        self.frame.voice_preset_choice.SetSelection(ui.wx.NOT_FOUND)
        self.frame.creative_choice.SetSelection(ui.wx.NOT_FOUND)
        self.frame.modulation_choice.SetSelection(ui.wx.NOT_FOUND)
        self.frame.ambience_choice.SetSelection(ui.wx.NOT_FOUND)

        prefs = self.frame._current_preferences()
        self.assertEqual(prefs.voice_preset, ui._VOICE_PRESETS[0][0])
        self.assertEqual(prefs.creative_effect_preset, ui._STYLE_PRESETS[0][0])

        voice_settings = self.frame._current_voice_settings()
        self.assertEqual(voice_settings.preset, ui._VOICE_PRESETS[0][0])

        rec_panel = self.frame.recording_panel
        rec_panel.format_choice.SetSelection(ui.wx.NOT_FOUND)
        rec_panel.bitrate_choice.SetSelection(ui.wx.NOT_FOUND)
        rec_panel.mode_choice.SetSelection(ui.wx.NOT_FOUND)
        rec_settings = rec_panel._current_settings()
        self.assertEqual(rec_settings.format, "mp3")
        self.assertEqual(rec_settings.bitrate_kbps, 128)
        self.assertEqual(rec_settings.mode, "both")

    def test_equalizer_buttons_order_after_sliders(self) -> None:
        """Restaurar button comes first after sliders, followed by Salvar button as last."""
        eq_box = self.frame.eq_box
        children = [item.GetWindow() or item.GetSizer() for item in eq_box.GetChildren()]
        self.assertIs(children[-2], self.frame.eq_reset_button)
        self.assertIs(children[-1], self.frame.eq_save_preset_button)
        agudos_idx = children.index(self.frame.agudos_box)
        reset_idx = children.index(self.frame.eq_reset_button)
        save_idx = children.index(self.frame.eq_save_preset_button)
        self.assertLess(agudos_idx, reset_idx)
        self.assertLess(reset_idx, save_idx)

    def test_volume_warning_dialog_controls_and_keyboard(self) -> None:
        dlg = ui.VolumeWarningDialog(
            self.frame,
            title="Aviso de volume dos programas",
            message="Mensagem de teste",
            awareness_label="Aumentar o volume dos programas (estou ciente e salvar no disco)",
        )
        try:
            self.assertEqual(dlg.GetTitle(), "Aviso de volume dos programas")
            self.assertEqual(dlg.choices[0], "Deixar no volume 100")
            self.assertEqual(
                dlg.choices[1],
                "Aumentar o volume dos programas (estou ciente e salvar no disco)",
            )
            # Default state: both checkboxes must start UNCHECKED
            self.assertFalse(dlg.keep_100_checkbox.GetValue())
            self.assertFalse(dlg.increase_checkbox.GetValue())
            self.assertEqual(dlg.keep_100_checkbox.GetLabel(), "Deixar no volume 100")
            self.assertEqual(
                dlg.increase_checkbox.GetLabel(),
                "Aumentar o volume dos programas (estou ciente e salvar no disco)",
            )

            # Confirmation button exists without mnemonics, and reset button is removed
            self.assertTrue(hasattr(dlg, "confirm_button"))
            self.assertEqual(dlg.confirm_button.GetLabel(), "Confirmar")
            self.assertFalse(hasattr(dlg, "reset_button"))

            class FakeKeyEvent:
                def __init__(
                    self, key: int, event_object: object = None, shift: bool = False
                ) -> None:
                    self.key = key
                    self.event_object = event_object
                    self.shift = shift
                    self.skipped = False

                def GetKeyCode(self) -> int:
                    return self.key

                def GetEventObject(self) -> object:
                    return self.event_object

                def ShiftDown(self) -> bool:
                    return self.shift

                def Skip(self) -> None:
                    self.skipped = True

            # Mutual exclusion between checkboxes
            dlg.keep_100_checkbox.SetValue(True)
            dlg._on_keep_100_toggled(ui.wx.CommandEvent())
            self.assertTrue(dlg.keep_100_checkbox.GetValue())
            self.assertFalse(dlg.increase_checkbox.GetValue())

            dlg.increase_checkbox.SetValue(True)
            dlg._on_increase_toggled(ui.wx.CommandEvent())
            self.assertFalse(dlg.keep_100_checkbox.GetValue())
            self.assertTrue(dlg.increase_checkbox.GetValue())

            # When neither is checked, confirm button alerts and does not close modal
            dlg.increase_checkbox.SetValue(False)
            dlg.keep_100_checkbox.SetValue(False)
            with patch.object(dlg, "EndModal") as mock_end, patch("mini_mesa.ui.wx.MessageBox") as mock_box:
                dlg._on_confirm_button(None)
                mock_end.assert_not_called()
                mock_box.assert_called_once()

            # Confirm with increase_checkbox checked -> wx.ID_OK
            dlg.increase_checkbox.SetValue(True)
            with patch.object(dlg, "EndModal") as mock_end:
                dlg._on_confirm_button(None)
                mock_end.assert_called_once_with(ui.wx.ID_OK)

            # Confirm with keep_100_checkbox checked -> wx.ID_CANCEL
            dlg.increase_checkbox.SetValue(False)
            dlg.keep_100_checkbox.SetValue(True)
            with patch.object(dlg, "EndModal") as mock_end:
                dlg._on_confirm_button(None)
                mock_end.assert_called_once_with(ui.wx.ID_CANCEL)

            # Enter key on checkbox triggers confirmation
            dlg.keep_100_checkbox.SetValue(False)
            dlg.increase_checkbox.SetValue(True)
            with patch.object(dlg, "EndModal") as mock_end:
                dlg._on_checkbox_key_down(FakeKeyEvent(ui.wx.WXK_RETURN, dlg.increase_checkbox))
                mock_end.assert_called_once_with(ui.wx.ID_OK)

            # Reset button clicked -> wx.ID_CANCEL
            with patch.object(dlg, "EndModal") as mock_end:
                dlg._on_reset_button(None)
                mock_end.assert_called_once_with(ui.wx.ID_CANCEL)

            # Arrow navigation moves focus between checkboxes
            with patch.object(dlg.increase_checkbox, "SetFocus") as mock_focus:
                dlg._on_checkbox_key_down(FakeKeyEvent(ui.wx.WXK_DOWN, dlg.keep_100_checkbox))
                mock_focus.assert_called_once()

            with patch.object(dlg.keep_100_checkbox, "SetFocus") as mock_focus:
                dlg._on_checkbox_key_down(FakeKeyEvent(ui.wx.WXK_UP, dlg.increase_checkbox))
                mock_focus.assert_called_once()

            # Tab on checkboxes does NOT navigate between them; it goes directly to confirm_button
            with patch.object(dlg.confirm_button, "SetFocus") as mock_focus:
                dlg._on_checkbox_key_down(FakeKeyEvent(ui.wx.WXK_TAB, dlg.keep_100_checkbox))
                mock_focus.assert_called_once()

            with patch.object(dlg.confirm_button, "SetFocus") as mock_focus:
                dlg._on_checkbox_key_down(FakeKeyEvent(ui.wx.WXK_TAB, dlg.increase_checkbox))
                mock_focus.assert_called_once()
        finally:
            dlg.Destroy()

    def test_process_volume_warning_confirmation_and_reset(self) -> None:
        proc_slider = self.frame.process_volume
        proc_slider.SetValue(100)
        self.frame._process_volume_confirmed = False

        class FakeKeyEvent:
            def __init__(self, key: int) -> None:
                self.key = key
                self.skipped = False

            def GetKeyCode(self) -> int:
                return self.key

            def Skip(self) -> None:
                self.skipped = True

        # 1. Reset option chosen -> returns to 100
        with patch.object(ui.VolumeWarningDialog, "ShowModal", return_value=ui.wx.ID_CANCEL) as mock_modal:
            self.frame._on_volume_slider_key_down(proc_slider, FakeKeyEvent(ui.wx.WXK_UP))
            self.assertEqual(mock_modal.call_count, 1)
            self.assertEqual(proc_slider.GetValue(), 100)
            self.assertFalse(self.frame._process_volume_confirmed)

        # 2. Increment again -> dialog opens again
        with patch.object(ui.VolumeWarningDialog, "ShowModal", return_value=ui.wx.ID_OK) as mock_modal:
            self.frame._on_volume_slider_key_down(proc_slider, FakeKeyEvent(ui.wx.WXK_UP))
            self.assertEqual(mock_modal.call_count, 1)
            self.assertEqual(proc_slider.GetValue(), 105)
            self.assertTrue(self.frame._process_volume_confirmed)

            # Preference is recorded in current_preferences
            current_prefs = self.frame._current_preferences()
            self.assertTrue(current_prefs.process_volume_warning_shown)

            # Next step to 110: no dialog
            self.frame._on_volume_slider_key_down(proc_slider, FakeKeyEvent(ui.wx.WXK_UP))
            self.assertEqual(proc_slider.GetValue(), 110)
            self.assertEqual(mock_modal.call_count, 1)

            # Returning to <= 100 does NOT clear the confirmed preference (persists to disk)
            self.frame._on_volume_slider_key_down(proc_slider, FakeKeyEvent(ui.wx.WXK_DOWN))
            self.assertEqual(proc_slider.GetValue(), 105)
            self.frame._on_volume_slider_key_down(proc_slider, FakeKeyEvent(ui.wx.WXK_DOWN))
            self.assertEqual(proc_slider.GetValue(), 100)
            self.assertTrue(self.frame._process_volume_confirmed)

        # 3. Crossing to 105 again does NOT open dialog since already confirmed and saved
        with patch.object(ui.VolumeWarningDialog, "ShowModal", return_value=ui.wx.ID_OK) as mock_modal:
            self.frame._on_volume_slider_key_down(proc_slider, FakeKeyEvent(ui.wx.WXK_UP))
            self.assertEqual(mock_modal.call_count, 0)
            self.assertEqual(proc_slider.GetValue(), 105)
            self.assertTrue(self.frame._process_volume_confirmed)

    def test_microphone_volume_warning_confirmation_and_reset(self) -> None:
        mic_slider = self.frame.microphone_volume
        mic_slider.SetValue(100)
        self.frame._microphone_volume_confirmed = False

        class FakeKeyEvent:
            def __init__(self, key: int) -> None:
                self.key = key
                self.skipped = False

            def GetKeyCode(self) -> int:
                return self.key

            def Skip(self) -> None:
                self.skipped = True

        # 1. Reset option chosen -> returns to 100
        with patch.object(ui.VolumeWarningDialog, "ShowModal", return_value=ui.wx.ID_CANCEL) as mock_modal:
            self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_UP))
            self.assertEqual(mock_modal.call_count, 1)
            self.assertEqual(mic_slider.GetValue(), 100)
            self.assertFalse(self.frame._microphone_volume_confirmed)

        # 2. Increment again -> dialog opens again
        with patch.object(ui.VolumeWarningDialog, "ShowModal", return_value=ui.wx.ID_OK) as mock_modal:
            self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_UP))
            self.assertEqual(mock_modal.call_count, 1)
            self.assertEqual(mic_slider.GetValue(), 105)
            self.assertTrue(self.frame._microphone_volume_confirmed)

            # Preference is recorded in current_preferences
            current_prefs = self.frame._current_preferences()
            self.assertTrue(current_prefs.microphone_volume_warning_shown)

            # Next step to 110: no dialog
            self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_UP))
            self.assertEqual(mic_slider.GetValue(), 110)
            self.assertEqual(mock_modal.call_count, 1)

            # Returning to <= 100 does NOT clear the confirmed preference (persists to disk)
            self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_DOWN))
            self.assertEqual(mic_slider.GetValue(), 105)
            self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_DOWN))
            self.assertEqual(mic_slider.GetValue(), 100)
            self.assertTrue(self.frame._microphone_volume_confirmed)

        # 3. Crossing to 105 again does NOT open dialog since already confirmed and saved
        with patch.object(ui.VolumeWarningDialog, "ShowModal", return_value=ui.wx.ID_OK) as mock_modal:
            self.frame._on_volume_slider_key_down(mic_slider, FakeKeyEvent(ui.wx.WXK_UP))
            self.assertEqual(mock_modal.call_count, 0)
            self.assertEqual(mic_slider.GetValue(), 105)
            self.assertTrue(self.frame._microphone_volume_confirmed)

    def test_volume_warning_triggered_only_at_105(self) -> None:
        proc_slider = self.frame.process_volume
        proc_slider.SetValue(100)
        self.frame._process_volume_confirmed = False

        class FakeKeyEvent:
            def __init__(self, key: int) -> None:
                self.key = key
                self.skipped = False

            def GetKeyCode(self) -> int:
                return self.key

            def Skip(self) -> None:
                self.skipped = True

        with patch.object(ui.VolumeWarningDialog, "ShowModal", return_value=ui.wx.ID_OK) as mock_modal:
            # Arrow up moves to 105 -> triggers modal
            self.frame._on_volume_slider_key_down(proc_slider, FakeKeyEvent(ui.wx.WXK_UP))
            self.assertEqual(proc_slider.GetValue(), 105)
            self.assertEqual(mock_modal.call_count, 1)
            self.assertTrue(self.frame._process_volume_confirmed)


if __name__ == "__main__":
    unittest.main()
