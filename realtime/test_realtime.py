#!/usr/bin/env python3
"""Tests del puente realtime (v3) — stdlib, sin claves, sin red externa.

Uso: python3 realtime/test_realtime.py
     (o: python3 -m unittest discover -s realtime -v)

Todos los tests usan los MOCKS LOCALES de realtime.py (127.0.0.1, puertos
efimeros) y los constructores puros. Ninguno llama a OpenAI / xAI /
Inworld de verdad. Los servidores mock se paran en tearDown y los
puertos quedan libres.
"""
from __future__ import annotations

import base64
import json
import os
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import realtime as rt

# Sin claves durante los tests: el puente debe elegir mock o fallar con
# MissingKeyError, nunca llamar al proveedor real.
for _k in ("OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY"):
    os.environ.pop(_k, None)


class TestConstructoresPuros(unittest.TestCase):
    def test_stt_session_update_exacto(self):
        u = rt.build_stt_session_update()
        self.assertEqual(u["type"], "session.update")
        s = u["session"]
        self.assertEqual(s["type"], "transcription")
        self.assertEqual(s["include"], ["item.input_audio_transcription.logprobs"])
        inp = s["audio"]["input"]
        self.assertEqual(inp["format"], {"type": "audio/pcm", "rate": 24000})
        self.assertEqual(inp["noise_reduction"], {"type": "near_field"})
        self.assertEqual(inp["transcription"],
                         {"model": "gpt-4o-transcribe", "language": "en"})
        self.assertEqual(inp["turn_detection"],
                         {"type": "server_vad", "threshold": 0.7,
                          "prefix_padding_ms": 350, "silence_duration_ms": 600})

    def test_stt_session_update_con_prompt(self):
        u = rt.build_stt_session_update(language="es", prompt="nombres propios")
        tr = u["session"]["audio"]["input"]["transcription"]
        self.assertEqual(tr, {"model": "gpt-4o-transcribe", "language": "es",
                              "prompt": "nombres propios"})

    def test_xai_session_update_exacto(self):
        u = rt.build_xai_session_update(instructions="INSTRUCCIONES")
        s = u["session"]
        self.assertEqual(s["instructions"], "INSTRUCCIONES")
        self.assertEqual(s["reasoning"], {"effort": "high"})
        self.assertNotIn("resumption", s)
        self.assertEqual(s["voice"], "perseus")
        self.assertIsNone(s["turn_detection"])
        self.assertEqual(s["audio"]["input"]["format"],
                         {"type": "audio/pcm", "rate": 48000})
        self.assertEqual(s["audio"]["input"]["transcription"],
                         {"model": "grok-transcribe", "language_hint": "en"})
        self.assertEqual(s["audio"]["output"],
                         {"format": {"type": "audio/pcm", "rate": 24000},
                          "speed": 1.1})

    def test_xai_session_update_sin_reasoning_y_con_resumption(self):
        u = rt.build_xai_session_update(reasoning_effort="off",
                                        resumption_enabled=True, voice="rex")
        s = u["session"]
        self.assertNotIn("reasoning", s)
        self.assertEqual(s["resumption"], {"enabled": True})
        self.assertEqual(s["voice"], "rex")

    def test_xai_session_signature_dedup(self):
        a = rt.build_xai_session_update(instructions="X")
        b = rt.build_xai_session_update(instructions="X")
        c = rt.build_xai_session_update(instructions="Y")
        self.assertEqual(rt.session_signature(a), rt.session_signature(b))
        self.assertNotEqual(rt.session_signature(a), rt.session_signature(c))

    def test_tts_request_defaults_y_clamp(self):
        r = rt.build_tts_request("hola")
        self.assertEqual(r["voiceId"], "Mark")
        self.assertEqual(r["modelId"], "inworld-tts-1.5-mini")
        self.assertEqual(r["audioConfig"]["audioEncoding"], "LINEAR16")
        self.assertEqual(r["audioConfig"]["sampleRateHertz"], 48000)
        self.assertEqual(r["audioConfig"]["temperature"], 0.7)
        self.assertEqual(r["audioConfig"]["speakingRate"], 1.0)
        # clamp 0.5-1.5 (main.js:38337)
        self.assertEqual(rt.build_tts_request("x", speaking_rate=9)["audioConfig"]["speakingRate"], 1.5)
        self.assertEqual(rt.build_tts_request("x", speaking_rate=0.1)["audioConfig"]["speakingRate"], 0.5)

    def test_wav_header_parse_y_roundtrip(self):
        pcm = rt.sine_pcm16(440, 0.1, 48000)
        wav = rt.make_wav_pcm16(pcm, 48000)
        hdr = rt.parse_wav_header(wav)
        self.assertIsNotNone(hdr)
        self.assertEqual(hdr["sampleRateHz"], 48000)
        self.assertEqual(hdr["pcmOffset"], 44)
        self.assertEqual(hdr["pcmBytes"], len(pcm))
        self.assertEqual(wav[44:], pcm)
        self.assertIsNone(rt.parse_wav_header(b"no es wav"))
        self.assertIsNone(rt.parse_wav_header(b"RIFF" + b"\x00" * 10))

    def test_float32_a_pcm16_b64_port_w3(self):
        # w3(): 0.0 -> 0, 1.0 -> 32767, -1.0 -> -32768, little-endian
        b64 = rt.float32_to_pcm16_b64([[0.0, 1.0, -1.0, 0.5]])
        raw = base64.b64decode(b64)
        self.assertEqual(struct.unpack("<4h", raw), (0, 32767, -32768, 16383))
        self.assertEqual(rt.b64_pcm16(rt.pcm16_b64(b"\x01\x02")), b"\x01\x02")

    def test_protocolos_y_uso(self):
        self.assertEqual(rt.build_xai_protocols("EK123"),
                         ["xai-client-secret.EK123"])
        self.assertEqual(rt.build_free_voice_protocols("K"),
                         ["realtime", "openai-insecure-api-key.K"])
        self.assertEqual(rt.voice_turn_usage_seconds(24000), 1.0)
        self.assertEqual(rt.voice_turn_usage_seconds(12000), 0.5)
        self.assertEqual(rt.voice_turn_usage_seconds(12345), 0.51)

    def test_ndjson_audio_content(self):
        wav = rt.make_wav_pcm16(b"\x00\x00" * 10, 48000)
        line = json.dumps({"result": {"audioContent": base64.b64encode(wav).decode()}})
        self.assertEqual(rt.ndjson_audio_content(line),
                         base64.b64encode(wav).decode())
        self.assertIsNone(rt.ndjson_audio_content("no json"))
        self.assertIsNone(rt.ndjson_audio_content('{"result":{}}'))

    def test_key_status_solo_booleanos(self):
        st = rt.key_status()
        self.assertEqual(set(st), {"OPENAI_API_KEY", "INWORLD_API_KEY", "XAI_API_KEY"})
        self.assertTrue(all(isinstance(v, bool) for v in st.values()))
        self.assertFalse(any(st.values()))  # tests sin claves


class TestSinClave(unittest.TestCase):
    def test_stt_sin_clave_ni_mock(self):
        with self.assertRaises(rt.MissingKeyError) as cm:
            rt.RealtimeBridge().stt_connect()
        self.assertEqual(str(cm.exception), "Missing OPENAI_API_KEY")

    def test_xai_sin_clave_ni_mock(self):
        with self.assertRaises(rt.MissingKeyError):
            rt.RealtimeBridge().xai_connect()

    def test_tts_sin_clave_ni_mock(self):
        with self.assertRaises(rt.MissingKeyError) as cm:
            list(rt.RealtimeBridge().tts_speak("hola"))
        self.assertEqual(str(cm.exception), "Missing INWORLD_API_KEY")

    def test_tts_sin_texto(self):
        with self.assertRaises(ValueError):
            list(rt.RealtimeBridge().tts_speak("   "))


class TestMocks(unittest.TestCase):
    """Mocks locales: handshake, audio PCM, transcripcion, NDJSON, xAI."""

    def setUp(self):
        self.servers = []

    def tearDown(self):
        for srv in self.servers:
            try:
                srv.stop()
            except Exception:
                pass
            try:
                srv.shutdown()
            except Exception:
                pass
            try:
                srv.server_close()
            except Exception:
                pass

    def _mock(self, channel):
        srv, url = rt.start_mock_server(channel)
        self.servers.append(srv)
        return url

    def test_mock_stt_handshake_y_transcripcion(self):
        url = self._mock("stt")
        bridge = rt.RealtimeBridge(mock_stt_url=url)
        audio = rt.sine_pcm16(440, 0.5, rt.STT_SAMPLE_RATE)
        res = bridge.stt_transcribe(audio)
        self.assertEqual(res["transcript"], rt.MOCK_TRANSCRIPT)
        self.assertTrue(res["mock"])
        self.assertTrue(res["delta_recibido"])

    def test_mock_stt_sesion_updated_ecoa_config(self):
        url = self._mock("stt")
        ws, is_mock = rt.RealtimeBridge(mock_stt_url=url).stt_connect()
        self.assertTrue(is_mock)
        try:
            _, payload = ws.recv(timeout=5)
            created = json.loads(payload.decode())
            self.assertEqual(created["type"], "session.created")
            self.assertTrue(created["mock"])
            _, payload = ws.recv(timeout=5)
            updated = json.loads(payload.decode())
            self.assertEqual(updated["type"], "session.updated")
            self.assertEqual(updated["session"]["audio"]["input"]
                             ["transcription"]["model"], "gpt-4o-transcribe")
        finally:
            ws.close()

    def test_mock_stt_clear_reinicia_buffer(self):
        url = self._mock("stt")
        ws, _ = rt.RealtimeBridge(mock_stt_url=url).stt_connect()
        try:
            ws.recv(timeout=5)
            ws.recv(timeout=5)
            ws.send_json({"type": "input_audio_buffer.clear"})
            ws.send_json({"type": "input_audio_buffer.append",
                          "audio": rt.pcm16_b64(b"\x00\x00" * 100)})
            ws.send_json({"type": "input_audio_buffer.commit"})
            got = []
            for _ in range(3):
                _, payload = ws.recv(timeout=5)
                got.append(json.loads(payload.decode())["type"])
            self.assertIn("input_audio_buffer.committed", got)
            self.assertIn("conversation.item.input_audio_transcription.completed", got)
        finally:
            ws.close()

    def test_mock_xai_handshake_subprotocolo_y_sesion(self):
        url = self._mock("xai")
        bridge = rt.RealtimeBridge(mock_xai_url=url)
        ws, is_mock = bridge.xai_connect(ephemeral_key="EK-prueba")
        self.assertTrue(is_mock)
        self.assertEqual(ws.negotiated_protocol, "xai-client-secret.EK-prueba")
        try:
            ev = bridge.xai_session_update(ws, instructions="test")
            self.assertEqual(ev["type"], "session.updated")
            self.assertEqual(ev["session"]["voice"], "perseus")
        finally:
            ws.close()

    def test_mock_xai_response_create_audio_y_transcript(self):
        url = self._mock("xai")
        res = rt.RealtimeBridge(mock_xai_url=url).xai_response_create("di hola")
        self.assertEqual(res["transcript"], rt.MOCK_XAI_TRANSCRIPT)
        self.assertTrue(res["mock"])
        self.assertIn("response.created", res["events"])
        self.assertIn("response.output_audio.delta", res["events"])
        self.assertIn("response.output_audio_transcript.done", res["events"])
        self.assertIn("response.done", res["events"])
        # 0.2 s de seno a 24 kHz PCM16 = 9600 B
        self.assertEqual(len(res["audio_pcm"]), int(0.2 * 24000) * 2)

    def test_mock_xai_commit_transcribe_entrada(self):
        url = self._mock("xai")
        bridge = rt.RealtimeBridge(mock_xai_url=url)
        ws, _ = bridge.xai_connect()
        try:
            bridge.xai_session_update(ws)
            ws.send_json({"type": "input_audio_buffer.append",
                          "audio": rt.pcm16_b64(rt.sine_pcm16(440, 0.1, 48000))})
            ws.send_json({"type": "input_audio_buffer.commit"})
            _, payload = ws.recv(timeout=5)
            ev = json.loads(payload.decode())
            self.assertEqual(ev["type"],
                             "conversation.item.input_audio_transcription.completed")
            self.assertEqual(ev["transcript"], rt.MOCK_TRANSCRIPT)
        finally:
            ws.close()

    def test_mock_tts_ndjson_dos_chunks_48k(self):
        url = self._mock("tts")
        res = rt.RealtimeBridge(mock_tts_url=url).tts_speak_collect("hola mock")
        self.assertTrue(res["mock"])
        self.assertEqual(res["chunks"], 2)
        self.assertEqual(res["sample_rate_hz"], 48000)
        # 2 chunks x 0.1 s a 48 kHz PCM16 = 19200 B
        self.assertEqual(len(res["pcm"]), 2 * int(0.1 * 48000) * 2)

    def test_mock_tts_auth_es_basic_no_bearer(self):
        # main.js:38212 — Authorization: Basic <key>; el contrato v8
        # decia Bearer (incorrecto). El puente debe enviar Basic.
        url = self._mock("tts")
        rt.MockTTSHandler.last_auth = None
        rt.RealtimeBridge(mock_tts_url=url).tts_speak_collect("hola")
        self.assertIsNotNone(rt.MockTTSHandler.last_auth)
        self.assertTrue(rt.MockTTSHandler.last_auth.startswith("Basic "),
                        rt.MockTTSHandler.last_auth)
        self.assertFalse(rt.MockTTSHandler.last_auth.startswith("Bearer "))

    def test_mock_tts_sin_auth_401(self):
        import http.client
        import urllib.parse
        url = self._mock("tts")
        parts = urllib.parse.urlparse(url)
        conn = http.client.HTTPConnection(parts.hostname, parts.port, timeout=5)
        body = json.dumps(rt.build_tts_request("hola"))
        conn.request("POST", "/tts/v1/voice:stream", body=body,
                     headers={"Content-Type": "application/json",
                              "Content-Length": str(len(body))})
        resp = conn.getresponse()
        self.assertEqual(resp.status, 401)
        conn.close()

    def test_mock_free_voice_subprotocolos_y_uso(self):
        url = self._mock("stt")
        audio = rt.sine_pcm16(440, 0.5, rt.FREE_VOICE_RATE)
        res = rt.RealtimeBridge().free_voice_transcribe(audio, key="K-mock",
                                                        mock_url=url)
        self.assertEqual(res["transcript"], rt.MOCK_TRANSCRIPT)
        self.assertTrue(res["mock"])
        self.assertEqual(res["usage_seconds"], 0.5)

    def test_ws_client_ping_pong_contra_mock(self):
        # El mock responde pong al ping del cliente; el recv siguiente
        # debe seguir funcionando (el pong se descarta dentro de recv).
        url = self._mock("stt")
        ws = rt.WSClient(url)
        ws.connect()
        try:
            ws.ping()
            ws.send_json({"type": "input_audio_buffer.clear"})
            _, payload = ws.recv(timeout=5)
            ev = json.loads(payload.decode())
            self.assertEqual(ev["type"], "session.created")
        finally:
            ws.close()


class TestMintXAI(unittest.TestCase):
    # v6 (xai-efimera-v6.md): mint_xai_ephemeral_key acuña la efímera en
    # POST {XAI_CLIENT_SECRETS_URL} con {"expires_after": {"seconds": 300}}
    # y Bearer <XAI_API_KEY>. Sin session ni anchor (docs.x.ai). El
    # upstream real se sustituye por un mock local; la clave es FALSA.
    def setUp(self):
        import threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        self.visto = {}

        class MockXAI(BaseHTTPRequestHandler):
            visto = self.visto

            def do_POST(self):
                n = int(self.headers.get("Content-Length", "0"))
                MockXAI.visto["auth"] = self.headers.get("Authorization")
                MockXAI.visto["body"] = self.rfile.read(n).decode("utf-8")
                MockXAI.visto["path"] = self.path
                raw = json.dumps({"value": "xai-realtime-test-value",
                                  "expires_at": 1792130400}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def log_message(self, *a):
                pass

        self.mock = ThreadingHTTPServer(("127.0.0.1", 0), MockXAI)
        threading.Thread(target=self.mock.serve_forever, daemon=True).start()
        self._url_orig = rt.XAI_CLIENT_SECRETS_URL
        rt.XAI_CLIENT_SECRETS_URL = (
            f"http://127.0.0.1:{self.mock.server_address[1]}"
            "/v1/realtime/client_secrets")
        os.environ["XAI_API_KEY"] = "fake-test-xai-key-12345"

    def tearDown(self):
        self.mock.shutdown()
        self.mock.server_close()
        rt.XAI_CLIENT_SECRETS_URL = self._url_orig
        os.environ.pop("XAI_API_KEY", None)

    def test_mint_body_exacta_y_bearer(self):
        obj = rt.mint_xai_ephemeral_key()
        self.assertEqual(obj["value"], "xai-realtime-test-value")
        self.assertEqual(obj["expires_at"], 1792130400)
        self.assertEqual(self.visto["path"], "/v1/realtime/client_secrets")
        self.assertEqual(self.visto["auth"], "Bearer fake-test-xai-key-12345")
        # Body EXACTO: solo expires_after.seconds=300, sin session ni anchor.
        self.assertEqual(json.loads(self.visto["body"]),
                         {"expires_after": {"seconds": 300}})

    def test_mint_sin_clave_falla(self):
        os.environ.pop("XAI_API_KEY", None)
        with self.assertRaises(rt.MissingKeyError):
            rt.mint_xai_ephemeral_key()


if __name__ == "__main__":
    unittest.main(verbosity=2)
