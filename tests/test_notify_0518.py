"""Regression cases for production routing, direct inputs and rechecks."""
import asyncio
import unittest
from unittest.mock import AsyncMock, patch

import test_custom_alarm_integration as support

entry = support.entry
runtime = support.runtime


class NotifyChanges(unittest.IsolatedAsyncioTestCase):
    setUp = support.CustomAlarmIntegration.setUp
    asyncTearDown = support.CustomAlarmIntegration.asyncTearDown
    manage = support.CustomAlarmIntegration.manage

    async def test_recheck_keeps_live_delivery(self):
        await self.manage("device_test_begin", {"id": "phone"})
        self.assertEqual(self.engine.model.recipients(self.kind), [self.device])
        self.assertTrue(self.device["test_session"])

    async def test_failed_restore_requires_explicit_choice(self):
        data = self.engine.model.data
        data["leases"]["phone"] = dict(restore_pending=True, volume=2, ringer="silent")
        data["devices"]["other"] = dict(self.device, id="other")
        with self.assertRaises(runtime.HomeAssistantError):
            await self.manage("user_remove", {"id": "user"})
        self.assertEqual(len(data["devices"]), 2)
        await self.manage("user_remove", {"id": "user", "manual_restore": True})
        self.assertFalse(data["devices"] or data["leases"] or data["users"])
        self.assertEqual(data["journal"][0]["details"]["volume"], 2)

    async def test_live_audio_cannot_be_removed_by_manual_restore(self):
        self.engine.model.data["leases"]["phone"] = dict(incident_id="live")
        with self.assertRaises(runtime.HomeAssistantError):
            await self.manage("device_remove", {"id": "phone", "manual_restore": True})
        self.assertIn("phone", self.engine.model.data["devices"])

    async def test_unrelated_device_survives_removal(self):
        data = self.engine.model.data
        data["devices"]["other"] = dict(self.device, id="other")
        await self.manage("device_remove", {"id": "phone"})
        self.assertEqual(list(data["devices"]), ["other"])
        self.assertIn("user", data["users"])

    async def test_disabled_device_never_starts_setup(self):
        del self.engine.schedule_category_setup
        self.device["enabled"] = False
        self.engine.schedule_category_setup()
        self.assertFalse(self.engine.setup_running)

    async def test_aborted_probe_is_not_a_pass(self):
        data = self.engine.model.data
        self.device["test_session"] = "run"
        data["incidents"]["test"] = dict(type="FIRE", status="ended",
            test_device="phone", test_session="run", aborted=True)
        self.assertEqual(entry.completed_device_tests(data, self.device), set())

    async def test_assigned_tests_only(self):
        user = self.engine.model.data["users"]["user"]
        for types, required in [(["INFO"], set()), (["FIRE", "INFO"], {"FIRE"}),
                                ([self.kind], {self.kind})]:
            user["types"] = types
            self.assertEqual(entry.required_tests(self.engine, self.device), required)

    async def test_parallel_inputs_and_rearming(self):
        self.engine.cycle = AsyncMock()
        signal = {"type":"FIRE", "active": True, "source_id":"smoke"}
        await asyncio.gather(self.engine.dispatch(signal), self.engine.dispatch(signal))
        await self.engine.dispatch({"type":"INTRUSION", "active":True})
        alarms = self.engine.model.active()
        self.assertEqual(len(alarms), 2)
        self.assertEqual(self.engine.cycle.call_count, 2)
        self.engine.model.end_source(alarms[0]["id"], "smoke", "user")
        await self.engine.dispatch(signal)
        self.assertEqual(len(self.engine.model.active()), 1)
        await self.engine.dispatch(dict(signal, active=False))
        await self.engine.dispatch(signal)
        self.assertEqual(len(self.engine.model.active()), 2)

    async def test_false_does_not_close_fire(self):
        self.engine.cycle = AsyncMock()
        await self.engine.dispatch({"type":"FIRE", "active":True})
        await self.engine.dispatch({"type":"FIRE", "active":False})
        alarm, = self.engine.model.active()
        self.assertFalse(alarm["sources"]["manual"]["signal_active"])

    async def test_boolean_info_fires_once_per_edge(self):
        self.engine.simple_message = AsyncMock()
        for level in (True, True, False, False, True):
            await self.engine.dispatch({"type":"INFO", "active":level})
        self.assertEqual(self.engine.simple_message.await_count, 2)
        self.assertFalse(self.engine.model.active())

    async def test_missing_sensors_preserve_speech(self):
        self.engine.notify = AsyncMock(return_value=None)
        self.engine.command = AsyncMock(return_value=True)
        i = support.CustomAlarmIntegration.incident(self)
        with patch.object(runtime.asyncio, "sleep", new_callable=AsyncMock):
            job = await self.engine.play_device(self.device, i)
            await job
        self.engine.notify.assert_awaited_once()
        self.assertFalse(self.engine.notify.await_args.kwargs["loud"])
        self.engine.command.assert_awaited_once()
        self.assertEqual(self.engine.command.await_args.args[1], "TTS")

    def test_speech_estimation_uses_resolved_text(self):
        self.assertGreater(runtime.estimate_speech_seconds("Achtung Feuer im Erdgeschoss. " * 10),
                           runtime.estimate_speech_seconds("Achtung Feuer."))

    def test_manual_duration_override_is_respected(self):
        self.assertTrue(self.engine.model.profile("FIRE")["auto_speech"])
        self.engine.model.upsert_alarm_type({"id":"FIRE", "speech_seconds":4})
        self.assertEqual(self.engine.speech_seconds(self.device, "FIRE", "Text " * 100), 4)

    async def test_visual_alert_bypasses_busy_audio_transport(self):
        alert = asyncio.Event()
        async def record(d, incident, loud):
            if not loud:
                alert.set()
        self.engine.notify = record
        i = support.CustomAlarmIntegration.incident(self)
        async with self.engine.transport:
            task = asyncio.create_task(self.engine.cycle(i["id"]))
            await asyncio.wait_for(alert.wait(), 1)
            i["status"] = "ended"
        await task

    async def test_unknown_sensors_keep_speaking_across_repeats(self):
        self.engine.notify = AsyncMock(return_value=None)
        self.engine.command = AsyncMock(return_value=True)
        i = support.CustomAlarmIntegration.incident(self)
        with patch.object(runtime.asyncio, "sleep", new_callable=AsyncMock):
            for _ in range(2):
                job = await self.engine.play_device(self.device, i)
                await job
        self.assertEqual(self.engine.command.await_count, 2)
