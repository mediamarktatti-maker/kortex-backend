# RESULTADOS.md — tests del clon Dexter v3

Fecha: 2026-12-07 21:09:56 UTC
Comando: `python3 tests/run_tests.py  (equivale a: python3 -m unittest discover -s tests -v + realtime + auth)`
Servidor: `server.py` real en puerto efimero, BD temporal (se borra al final).

**Resultado: 133/133 PASS, 0 FAIL**

## Resumen por test

- test_01_health_forma_observada (test_server.ClonTest.test_01_health_forma_observada) ... ok
- test_02_access_status_replay_48b (test_server.ClonTest.test_02_access_status_replay_48b) ... ok
- test_03_access_status_locked (test_server.ClonTest.test_03_access_status_locked) ... ok
- test_04_access_status_sin_device_id (test_server.ClonTest.test_04_access_status_sin_device_id) ... ok
- test_05_access_status_device_id_31 (test_server.ClonTest.test_05_access_status_device_id_31) ... ok
- test_06_access_status_cuerpo_no_json (test_server.ClonTest.test_06_access_status_cuerpo_no_json) ... ok
- test_07_options_preflight_204 (test_server.ClonTest.test_07_options_preflight_204) ... ok
- test_08_get_access_status_405 (test_server.ClonTest.test_08_get_access_status_405) ... ok
- test_09_get_me_observado_200_user_null (test_server.ClonTest.test_09_get_me_observado_200_user_null) ... ok
- test_10_ruta_desconocida_404 (test_server.ClonTest.test_10_ruta_desconocida_404) ... ok
- test_11_health_dos_veces_72b_uptime_no_decrece (test_server.ClonTest.test_11_health_dos_veces_72b_uptime_no_decrece) ... ok
- test_12_access_status_cabeceras_observadas (test_server.ClonTest.test_12_access_status_cabeceras_observadas) ... ok
- test_13_router_308 (test_server.ClonTest.test_13_router_308) ... ok
- test_15_endpoints_no_locales_documentados (test_server.ClonTest.test_15_endpoints_no_locales_documentados) ... ok
- test_16_persistencia_con_reinicio (test_server.ClonTest.test_16_persistencia_con_reinicio) ... ok
- test_17_sse_con_ticket (test_server.ClonTest.test_17_sse_con_ticket) ... ok
- test_18_billing_planes_y_trial (test_server.ClonTest.test_18_billing_planes_y_trial) ... ok
- test_19_updater_manifiesto_y_archivo (test_server.ClonTest.test_19_updater_manifiesto_y_archivo) ... ok
- test_20_telemetria_intake (test_server.ClonTest.test_20_telemetria_intake) ... ok
- test_21_voz_501_sin_claves (test_server.ClonTest.test_21_voz_501_sin_claves) ... ok
- test_22_onnx_501_sin_onnxruntime (test_server.ClonTest.test_22_onnx_501_sin_onnxruntime) ... ok
- test_23_onnxruntime_existe_en_venv_forense (test_server.ClonTest.test_23_onnxruntime_existe_en_venv_forense) ... ok
- test_24_esquema_sqlite (test_server.ClonTest.test_24_esquema_sqlite) ... ok
- test_25_dev_login (test_server.ClonTest.test_25_dev_login) ... ok
- test_26_ui_updates_cuerpo_exacto_22b (test_server.ClonTest.test_26_ui_updates_cuerpo_exacto_22b) ... ok
- test_27_templates_reales_204 (test_server.ClonTest.test_27_templates_reales_204) ... ok
- test_28_nuevos_endpoints_ota (test_server.ClonTest.test_28_nuevos_endpoints_ota) ... ok
- test_29_matriz_observada_200_404_500 (test_server.ClonTest.test_29_matriz_observada_200_404_500) ... ok
- test_30_validacion_zod_observada (test_server.ClonTest.test_30_validacion_zod_observada) ... ok
- test_31_widgets_health_puerta_404_v33 (test_server.ClonTest.test_31_widgets_health_puerta_404_v33) ... ok
- test_32_ui_updates_stored_es_numero_de_eventos (test_server.ClonTest.test_32_ui_updates_stored_es_numero_de_eventos) ... ok
- test_33_updater_manifiesto_sobre_firmado (test_server.ClonTest.test_33_updater_manifiesto_sobre_firmado) ... ok
- test_34_voz_sin_clave_501 (test_server.ClonTest.test_34_voz_sin_clave_501) ... ok
- test_35_strict_auth_401_exactos (test_server.ClonTest.test_35_strict_auth_401_exactos) ... ok
- test_36_health_plantilla_exacta_72b (test_server.ClonTest.test_36_health_plantilla_exacta_72b) ... ok
- test_37_ui_updates_otros_eventos_reales (test_server.ClonTest.test_37_ui_updates_otros_eventos_reales) ... ok
- test_38_b109_xai_efimera_real_con_mock (test_server.ClonTest.test_38_b109_xai_efimera_real_con_mock) ... ok
- test_39_cabeceras_x_api_version_y_request_id (test_server.ClonTest.test_39_cabeceras_x_api_version_y_request_id) ... ok
- test_40_strict_401_bytes_exactos_b90 (test_server.ClonTest.test_40_strict_401_bytes_exactos_b90) ... ok
- test_41_latest_yml_reales (test_server.ClonTest.test_41_latest_yml_reales) ... ok
- test_42_x_ratelimit_v8 (test_server.ClonTest.test_42_x_ratelimit_v8) ... ok
- test_43_replay_v11_parches_p1_p5 (test_server.ClonTest.test_43_replay_v11_parches_p1_p5) ... ok
- test_44_keepalive_sin_desync_v13 (test_server.ClonTest.test_44_keepalive_sin_desync_v13) ... ok
- test_45_chunked_sin_desync_v14 (test_server.ClonTest.test_45_chunked_sin_desync_v14) ... ok
- test_46_puerta_x_api_key_v17 (test_server.ClonTest.test_46_puerta_x_api_key_v17) ... ok
- test_47_auto_blur_sin_implementar_v19 (test_server.ClonTest.test_47_auto_blur_sin_implementar_v19) ... ok
- test_48_b269_c07_sin_implementar_v20 (test_server.ClonTest.test_48_b269_c07_sin_implementar_v20) ... ok
- test_49_b178_screen_watch_v21 (test_server.ClonTest.test_49_b178_screen_watch_v21) ... ok
- test_50_barrido_cierre_v22 (test_server.ClonTest.test_50_barrido_cierre_v22) ... ok
- test_51_barrido_cierre_v23 (test_server.ClonTest.test_51_barrido_cierre_v23) ... ok
- test_52_criterios_sesion_v24 (test_server.ClonTest.test_52_criterios_sesion_v24) ... ok
- test_53_silencio_189_dur195_y_lm_v25 (test_server.ClonTest.test_53_silencio_189_dur195_y_lm_v25) ... ok
- test_54_silencio_189_dur195_v26_y_k07_efimero (test_server.ClonTest.test_54_silencio_189_dur195_v26_y_k07_efimero) ... ok
- test_55_silencio_189_dur195_v27_y_k07_efimero (test_server.ClonTest.test_55_silencio_189_dur195_v27_y_k07_efimero) ... ok
- test_56_silencio_189_dur195_v28_y_k07_efimero (test_server.ClonTest.test_56_silencio_189_dur195_v28_y_k07_efimero) ... ok
- test_57_silencio_189_dur195_v29_y_k07_efimero (test_server.ClonTest.test_57_silencio_189_dur195_v29_y_k07_efimero) ... ok
- test_58_silencio_189_dur195_v30_y_device_id_nuevo (test_server.ClonTest.test_58_silencio_189_dur195_v30_y_device_id_nuevo) ... ok
- test_59_silencio_189_dur195_v31_y_device_id_se_mantiene (test_server.ClonTest.test_59_silencio_189_dur195_v31_y_device_id_se_mantiene) ... ok
- test_60_silencio_189_dur195_v32_y_device_id_se_mantiene (test_server.ClonTest.test_60_silencio_189_dur195_v32_y_device_id_se_mantiene) ... ok
- test_61_silencio_189_dur195_v33_y_release_fc04fdd_y_widgets (test_server.ClonTest.test_61_silencio_189_dur195_v33_y_release_fc04fdd_y_widgets) ... ok
- test_62_silencio_189_dur195_v34_y_k07_y_authorization (test_server.ClonTest.test_62_silencio_189_dur195_v34_y_k07_y_authorization) ... ok
- test_63_silencio_189_dur195_v35_y_device_id_cambia_y_k07 (test_server.ClonTest.test_63_silencio_189_dur195_v35_y_device_id_cambia_y_k07) ... ok
- test_64_silencio_189_dur195_v36_y_device_id_se_mantiene_y_k07_y_x_clerk_cell (test_server.ClonTest.test_64_silencio_189_dur195_v36_y_device_id_se_mantiene_y_k07_y_x_clerk_cell) ... ok
- test_65_silencio_189_dur195_v37_y_device_id_se_mantiene_y_k07_y_captura_pro (test_server.ClonTest.test_65_silencio_189_dur195_v37_y_device_id_se_mantiene_y_k07_y_captura_pro) ... ok
- test_66_captura_pro_cuerpos_reales_y_puerta_auth (test_server.ClonTest.test_66_captura_pro_cuerpos_reales_y_puerta_auth) ... ok
- test_67_silencio_189_dur195_v38_y_k07_y_x_clerk_cell_y_release_y_directo (test_server.ClonTest.test_67_silencio_189_dur195_v38_y_k07_y_x_clerk_cell_y_release_y_directo) ... ok
- test_68_directo_y_mi_uso_cuerpos_reales (test_server.ClonTest.test_68_directo_y_mi_uso_cuerpos_reales) ... ok
- test_69_callbacks_oauth_implementados_501_sin_clave (test_server.ClonTest.test_69_callbacks_oauth_implementados_501_sin_clave) ... ok
- test_70_kortex_cableado_y_clerk_completo_v41 (test_server.ClonTest.test_70_kortex_cableado_y_clerk_completo_v41) ... ok
- test_71_tts_inworld_stream_a_audio_v43 (test_server.ClonTest.test_71_tts_inworld_stream_a_audio_v43) ... ok
- test_72_audio_content_type_v43 (test_server.ClonTest.test_72_audio_content_type_v43) ... ok
- test_73_voz_501_menciona_puter_sin_claves (test_server.ClonTest.test_73_voz_501_menciona_puter_sin_claves) ... ok
- test_74_puter_bridge_stt_y_vision_con_mock (test_server.ClonTest.test_74_puter_bridge_stt_y_vision_con_mock) ... ok
- test_75_puter_en_info_sin_claves (test_server.ClonTest.test_75_puter_en_info_sin_claves) ... ok
- test_76_realtime_sin_puente_puter_con_token (test_server.ClonTest.test_76_realtime_sin_puente_puter_con_token) ... ok
- test_77_realtime_b109_sin_token_puter (test_server.ClonTest.test_77_realtime_b109_sin_token_puter) ... ok
- test_78_openai_sin_creditos_429_via_clon (test_server.ClonTest.test_78_openai_sin_creditos_429_via_clon) ... ok
- test_79_xai_sin_creditos_403_via_clon (test_server.ClonTest.test_79_xai_sin_creditos_403_via_clon) ... ok
- test_80_oauth_discord_start_url_real_y_state (test_server.ClonTest.test_80_oauth_discord_start_url_real_y_state) ... ok
- test_81_oauth_twitch_login_url_real_y_state (test_server.ClonTest.test_81_oauth_twitch_login_url_real_y_state) ... ok
- test_float32_a_pcm16_b64_port_w3 (test_realtime.TestConstructoresPuros.test_float32_a_pcm16_b64_port_w3) ... ok
- test_key_status_solo_booleanos (test_realtime.TestConstructoresPuros.test_key_status_solo_booleanos) ... ok
- test_ndjson_audio_content (test_realtime.TestConstructoresPuros.test_ndjson_audio_content) ... ok
- test_protocolos_y_uso (test_realtime.TestConstructoresPuros.test_protocolos_y_uso) ... ok
- test_stt_session_update_con_prompt (test_realtime.TestConstructoresPuros.test_stt_session_update_con_prompt) ... ok
- test_stt_session_update_exacto (test_realtime.TestConstructoresPuros.test_stt_session_update_exacto) ... ok
- test_tts_request_defaults_y_clamp (test_realtime.TestConstructoresPuros.test_tts_request_defaults_y_clamp) ... ok
- test_wav_header_parse_y_roundtrip (test_realtime.TestConstructoresPuros.test_wav_header_parse_y_roundtrip) ... ok
- test_xai_session_signature_dedup (test_realtime.TestConstructoresPuros.test_xai_session_signature_dedup) ... ok
- test_xai_session_update_exacto (test_realtime.TestConstructoresPuros.test_xai_session_update_exacto) ... ok
- test_xai_session_update_sin_reasoning_y_con_resumption (test_realtime.TestConstructoresPuros.test_xai_session_update_sin_reasoning_y_con_resumption) ... ok
- test_mint_body_exacta_y_bearer (test_realtime.TestMintXAI.test_mint_body_exacta_y_bearer) ... ok
- test_mint_sin_clave_falla (test_realtime.TestMintXAI.test_mint_sin_clave_falla) ... ok
- test_mock_free_voice_subprotocolos_y_uso (test_realtime.TestMocks.test_mock_free_voice_subprotocolos_y_uso) ... ok
- test_mock_stt_clear_reinicia_buffer (test_realtime.TestMocks.test_mock_stt_clear_reinicia_buffer) ... ok
- test_mock_stt_handshake_y_transcripcion (test_realtime.TestMocks.test_mock_stt_handshake_y_transcripcion) ... ok
- test_mock_stt_sesion_updated_ecoa_config (test_realtime.TestMocks.test_mock_stt_sesion_updated_ecoa_config) ... ok
- test_mock_tts_auth_es_basic_no_bearer (test_realtime.TestMocks.test_mock_tts_auth_es_basic_no_bearer) ... ok
- test_mock_tts_ndjson_dos_chunks_48k (test_realtime.TestMocks.test_mock_tts_ndjson_dos_chunks_48k) ... ok
- test_mock_tts_sin_auth_401 (test_realtime.TestMocks.test_mock_tts_sin_auth_401) ... ok
- test_mock_xai_commit_transcribe_entrada (test_realtime.TestMocks.test_mock_xai_commit_transcribe_entrada) ... ok
- test_mock_xai_handshake_subprotocolo_y_sesion (test_realtime.TestMocks.test_mock_xai_handshake_subprotocolo_y_sesion) ... ok
- test_mock_xai_response_create_audio_y_transcript (test_realtime.TestMocks.test_mock_xai_response_create_audio_y_transcript) ... ok
- test_ws_client_ping_pong_contra_mock (test_realtime.TestMocks.test_ws_client_ping_pong_contra_mock) ... ok
- test_stt_sin_clave_ni_mock (test_realtime.TestSinClave.test_stt_sin_clave_ni_mock) ... ok
- test_tts_sin_clave_ni_mock (test_realtime.TestSinClave.test_tts_sin_clave_ni_mock) ... ok
- test_tts_sin_texto (test_realtime.TestSinClave.test_tts_sin_texto) ... ok
- test_xai_sin_clave_ni_mock (test_realtime.TestSinClave.test_xai_sin_clave_ni_mock) ... ok
- test_extraer_bearer (test_auth_strict.TestBearer.test_extraer_bearer) ... ok
- test_carga_clave_observada (test_auth_strict.TestJwksObservado.test_carga_clave_observada) ... ok
- test_token_con_kid_observado_y_firma_falsa_rechazado (test_auth_strict.TestJwksObservado.test_token_con_kid_observado_y_firma_falsa_rechazado) ... ok
- test_con_flag_sin_token_401_observado (test_auth_strict.TestStrictAuthCheck.test_con_flag_sin_token_401_observado) ... ok
- test_con_flag_token_invalido_401 (test_auth_strict.TestStrictAuthCheck.test_con_flag_token_invalido_401) ... ok
- test_con_flag_token_valido_pasa (test_auth_strict.TestStrictAuthCheck.test_con_flag_token_valido_pasa) ... ok
- test_con_flag_variante_por_endpoint (test_auth_strict.TestStrictAuthCheck.test_con_flag_variante_por_endpoint) ... ok
- test_endpoint_fuera_de_tabla_no_se_toca (test_auth_strict.TestStrictAuthCheck.test_endpoint_fuera_de_tabla_no_se_toca) ... ok
- test_flag_distinto_de_1_no_actua (test_auth_strict.TestStrictAuthCheck.test_flag_distinto_de_1_no_actua) ... ok
- test_sin_flag_no_actua (test_auth_strict.TestStrictAuthCheck.test_sin_flag_no_actua) ... ok
- test_ejemplos_puntuales (test_auth_strict.TestTabla401.test_ejemplos_puntuales) ... ok
- test_tabla_158_ids (test_auth_strict.TestTabla401.test_tabla_158_ids) ... ok
- test_variantes_reparto (test_auth_strict.TestTabla401.test_variantes_reparto) ... ok
- test_alg_hs256_rechazado (test_auth_strict.TestVerificarJwt.test_alg_hs256_rechazado) ... ok
- test_alg_none_rechazado (test_auth_strict.TestVerificarJwt.test_alg_none_rechazado) ... ok
- test_issuer_distinto (test_auth_strict.TestVerificarJwt.test_issuer_distinto) ... ok
- test_kid_desconocido (test_auth_strict.TestVerificarJwt.test_kid_desconocido) ... ok
- test_malformado (test_auth_strict.TestVerificarJwt.test_malformado) ... ok
- test_nbf_futuro (test_auth_strict.TestVerificarJwt.test_nbf_futuro) ... ok
- test_payload_alterado_firma_invalida (test_auth_strict.TestVerificarJwt.test_payload_alterado_firma_invalida) ... ok
- test_sin_exp (test_auth_strict.TestVerificarJwt.test_sin_exp) ... ok
- test_sin_token (test_auth_strict.TestVerificarJwt.test_sin_token) ... ok
- test_token_expirado (test_auth_strict.TestVerificarJwt.test_token_expirado) ... ok
- test_token_valido (test_auth_strict.TestVerificarJwt.test_token_valido) ... ok

## Checks de endpoints (dentro de test_14)

- 284/284 requests a endpoints locales (285 locales - 1 SSE, probado en test_17): ninguno cae en el catch-all NestJS ni devuelve 405 inesperado.
- 308/308 endpoints presentes en el router (`/__clon/router`, test_13).
- v3 nuevo: sobre OTA firmado en `/updater/renderer/manifest.json` (65.621 B, sha256 8015aa08..., test_33); ui-updates `stored` = nº de eventos (test_32); B97 voice-turn 501 sin clave (test_34); STRICT_AUTH con 401 exactos (test_35, servidor aparte con STRICT_AUTH=1).
- Suites aparte: realtime 28 tests (mocks locales, sin claves ni red externa) + STRICT_AUTH 24 tests (JWT RS256 con claves de prueba).

## Limites de estas pruebas

- Verifican el **clon**, no el backend real: 143/308 respuestas son RECONSTRUIDAS (estado inferido en endpoints-estado.json v89); 165/308 tienen base observada (matriz 200/400/404/500 con cuerpos exactos, access/status 48 B, ui-updates 22 B, templates 204, /health con release fc04fdd). Los valores de respuesta de los endpoints no observados en servidor son RECONSTRUIDOS y van marcados asi.
- Sin claves de OpenAI/Inworld/xAI ni cuenta Clerk: los endpoints de voz responden 501 `sin_clave_configurada` (test_21, test_34) y ONNX 501 sin onnxruntime en el python del sistema (test_22); el venv forense con onnxruntime se verifica aparte (test_23).
- El SSE es un stream finito de demostracion (connected/heartbeat/ejemplo/fin).

## Salida completa de unittest

```
test_01_health_forma_observada (test_server.ClonTest.test_01_health_forma_observada) ... ok
test_02_access_status_replay_48b (test_server.ClonTest.test_02_access_status_replay_48b) ... ok
test_03_access_status_locked (test_server.ClonTest.test_03_access_status_locked) ... ok
test_04_access_status_sin_device_id (test_server.ClonTest.test_04_access_status_sin_device_id) ... ok
test_05_access_status_device_id_31 (test_server.ClonTest.test_05_access_status_device_id_31) ... ok
test_06_access_status_cuerpo_no_json (test_server.ClonTest.test_06_access_status_cuerpo_no_json) ... ok
test_07_options_preflight_204 (test_server.ClonTest.test_07_options_preflight_204) ... ok
test_08_get_access_status_405 (test_server.ClonTest.test_08_get_access_status_405) ... ok
test_09_get_me_observado_200_user_null (test_server.ClonTest.test_09_get_me_observado_200_user_null) ... ok
test_10_ruta_desconocida_404 (test_server.ClonTest.test_10_ruta_desconocida_404) ... ok
test_11_health_dos_veces_72b_uptime_no_decrece (test_server.ClonTest.test_11_health_dos_veces_72b_uptime_no_decrece) ... ok
test_12_access_status_cabeceras_observadas (test_server.ClonTest.test_12_access_status_cabeceras_observadas) ... ok
test_13_router_308 (test_server.ClonTest.test_13_router_308) ... ok
test_14_todos_los_endpoints_locales_responden (test_server.ClonTest.test_14_todos_los_endpoints_locales_responden)
Un request por cada endpoint local (285): ninguno debe caer ... ok
test_15_endpoints_no_locales_documentados (test_server.ClonTest.test_15_endpoints_no_locales_documentados) ... ok
test_16_persistencia_con_reinicio (test_server.ClonTest.test_16_persistencia_con_reinicio) ... ok
test_17_sse_con_ticket (test_server.ClonTest.test_17_sse_con_ticket) ... ok
test_18_billing_planes_y_trial (test_server.ClonTest.test_18_billing_planes_y_trial) ... ok
test_19_updater_manifiesto_y_archivo (test_server.ClonTest.test_19_updater_manifiesto_y_archivo) ... ok
test_20_telemetria_intake (test_server.ClonTest.test_20_telemetria_intake) ... ok
test_21_voz_501_sin_claves (test_server.ClonTest.test_21_voz_501_sin_claves) ... ok
test_22_onnx_501_sin_onnxruntime (test_server.ClonTest.test_22_onnx_501_sin_onnxruntime) ... ok
test_23_onnxruntime_existe_en_venv_forense (test_server.ClonTest.test_23_onnxruntime_existe_en_venv_forense) ... ok
test_24_esquema_sqlite (test_server.ClonTest.test_24_esquema_sqlite) ... ok
test_25_dev_login (test_server.ClonTest.test_25_dev_login) ... ok
test_26_ui_updates_cuerpo_exacto_22b (test_server.ClonTest.test_26_ui_updates_cuerpo_exacto_22b) ... ok
test_27_templates_reales_204 (test_server.ClonTest.test_27_templates_reales_204) ... ok
test_28_nuevos_endpoints_ota (test_server.ClonTest.test_28_nuevos_endpoints_ota) ... ok
test_29_matriz_observada_200_404_500 (test_server.ClonTest.test_29_matriz_observada_200_404_500) ... ok
test_30_validacion_zod_observada (test_server.ClonTest.test_30_validacion_zod_observada) ... ok
test_31_widgets_health_puerta_404_v33 (test_server.ClonTest.test_31_widgets_health_puerta_404_v33) ... ok
test_32_ui_updates_stored_es_numero_de_eventos (test_server.ClonTest.test_32_ui_updates_stored_es_numero_de_eventos) ... ok
test_33_updater_manifiesto_sobre_firmado (test_server.ClonTest.test_33_updater_manifiesto_sobre_firmado) ... ok
test_34_voz_sin_clave_501 (test_server.ClonTest.test_34_voz_sin_clave_501) ... ok
test_35_strict_auth_401_exactos (test_server.ClonTest.test_35_strict_auth_401_exactos) ... ok
test_36_health_plantilla_exacta_72b (test_server.ClonTest.test_36_health_plantilla_exacta_72b) ... ok
test_37_ui_updates_otros_eventos_reales (test_server.ClonTest.test_37_ui_updates_otros_eventos_reales) ... ok
test_38_b109_xai_efimera_real_con_mock (test_server.ClonTest.test_38_b109_xai_efimera_real_con_mock) ... ok
test_39_cabeceras_x_api_version_y_request_id (test_server.ClonTest.test_39_cabeceras_x_api_version_y_request_id) ... ok
test_40_strict_401_bytes_exactos_b90 (test_server.ClonTest.test_40_strict_401_bytes_exactos_b90) ... ok
test_41_latest_yml_reales (test_server.ClonTest.test_41_latest_yml_reales) ... ok
test_42_x_ratelimit_v8 (test_server.ClonTest.test_42_x_ratelimit_v8) ... ok
test_43_replay_v11_parches_p1_p5 (test_server.ClonTest.test_43_replay_v11_parches_p1_p5) ... ok
test_44_keepalive_sin_desync_v13 (test_server.ClonTest.test_44_keepalive_sin_desync_v13) ... ok
test_45_chunked_sin_desync_v14 (test_server.ClonTest.test_45_chunked_sin_desync_v14) ... ok
test_46_puerta_x_api_key_v17 (test_server.ClonTest.test_46_puerta_x_api_key_v17) ... ok
test_47_auto_blur_sin_implementar_v19 (test_server.ClonTest.test_47_auto_blur_sin_implementar_v19) ... ok
test_48_b269_c07_sin_implementar_v20 (test_server.ClonTest.test_48_b269_c07_sin_implementar_v20) ... ok
test_49_b178_screen_watch_v21 (test_server.ClonTest.test_49_b178_screen_watch_v21) ... ok
test_50_barrido_cierre_v22 (test_server.ClonTest.test_50_barrido_cierre_v22) ... ok
test_51_barrido_cierre_v23 (test_server.ClonTest.test_51_barrido_cierre_v23) ... ok
test_52_criterios_sesion_v24 (test_server.ClonTest.test_52_criterios_sesion_v24) ... ok
test_53_silencio_189_dur195_y_lm_v25 (test_server.ClonTest.test_53_silencio_189_dur195_y_lm_v25) ... ok
test_54_silencio_189_dur195_v26_y_k07_efimero (test_server.ClonTest.test_54_silencio_189_dur195_v26_y_k07_efimero) ... ok
test_55_silencio_189_dur195_v27_y_k07_efimero (test_server.ClonTest.test_55_silencio_189_dur195_v27_y_k07_efimero) ... ok
test_56_silencio_189_dur195_v28_y_k07_efimero (test_server.ClonTest.test_56_silencio_189_dur195_v28_y_k07_efimero) ... ok
test_57_silencio_189_dur195_v29_y_k07_efimero (test_server.ClonTest.test_57_silencio_189_dur195_v29_y_k07_efimero) ... ok
test_58_silencio_189_dur195_v30_y_device_id_nuevo (test_server.ClonTest.test_58_silencio_189_dur195_v30_y_device_id_nuevo) ... ok
test_59_silencio_189_dur195_v31_y_device_id_se_mantiene (test_server.ClonTest.test_59_silencio_189_dur195_v31_y_device_id_se_mantiene) ... ok
test_60_silencio_189_dur195_v32_y_device_id_se_mantiene (test_server.ClonTest.test_60_silencio_189_dur195_v32_y_device_id_se_mantiene) ... ok
test_61_silencio_189_dur195_v33_y_release_fc04fdd_y_widgets (test_server.ClonTest.test_61_silencio_189_dur195_v33_y_release_fc04fdd_y_widgets) ... ok
test_62_silencio_189_dur195_v34_y_k07_y_authorization (test_server.ClonTest.test_62_silencio_189_dur195_v34_y_k07_y_authorization) ... ok
test_63_silencio_189_dur195_v35_y_device_id_cambia_y_k07 (test_server.ClonTest.test_63_silencio_189_dur195_v35_y_device_id_cambia_y_k07) ... ok
test_64_silencio_189_dur195_v36_y_device_id_se_mantiene_y_k07_y_x_clerk_cell (test_server.ClonTest.test_64_silencio_189_dur195_v36_y_device_id_se_mantiene_y_k07_y_x_clerk_cell) ... ok
test_65_silencio_189_dur195_v37_y_device_id_se_mantiene_y_k07_y_captura_pro (test_server.ClonTest.test_65_silencio_189_dur195_v37_y_device_id_se_mantiene_y_k07_y_captura_pro) ... ok
test_66_captura_pro_cuerpos_reales_y_puerta_auth (test_server.ClonTest.test_66_captura_pro_cuerpos_reales_y_puerta_auth) ... ok
test_67_silencio_189_dur195_v38_y_k07_y_x_clerk_cell_y_release_y_directo (test_server.ClonTest.test_67_silencio_189_dur195_v38_y_k07_y_x_clerk_cell_y_release_y_directo) ... ok
test_68_directo_y_mi_uso_cuerpos_reales (test_server.ClonTest.test_68_directo_y_mi_uso_cuerpos_reales) ... ok
test_69_callbacks_oauth_implementados_501_sin_clave (test_server.ClonTest.test_69_callbacks_oauth_implementados_501_sin_clave) ... ok
test_70_kortex_cableado_y_clerk_completo_v41 (test_server.ClonTest.test_70_kortex_cableado_y_clerk_completo_v41) ... ok
test_71_tts_inworld_stream_a_audio_v43 (test_server.ClonTest.test_71_tts_inworld_stream_a_audio_v43) ... ok
test_72_audio_content_type_v43 (test_server.ClonTest.test_72_audio_content_type_v43) ... ok
test_73_voz_501_menciona_puter_sin_claves (test_server.ClonTest.test_73_voz_501_menciona_puter_sin_claves) ... ok
test_74_puter_bridge_stt_y_vision_con_mock (test_server.ClonTest.test_74_puter_bridge_stt_y_vision_con_mock) ... ok
test_75_puter_en_info_sin_claves (test_server.ClonTest.test_75_puter_en_info_sin_claves) ... ok
test_76_realtime_sin_puente_puter_con_token (test_server.ClonTest.test_76_realtime_sin_puente_puter_con_token) ... ok
test_77_realtime_b109_sin_token_puter (test_server.ClonTest.test_77_realtime_b109_sin_token_puter) ... ok
test_78_openai_sin_creditos_429_via_clon (test_server.ClonTest.test_78_openai_sin_creditos_429_via_clon) ... ok
test_79_xai_sin_creditos_403_via_clon (test_server.ClonTest.test_79_xai_sin_creditos_403_via_clon) ... ok
test_80_oauth_discord_start_url_real_y_state (test_server.ClonTest.test_80_oauth_discord_start_url_real_y_state) ... ok
test_81_oauth_twitch_login_url_real_y_state (test_server.ClonTest.test_81_oauth_twitch_login_url_real_y_state) ... ok
test_float32_a_pcm16_b64_port_w3 (test_realtime.TestConstructoresPuros.test_float32_a_pcm16_b64_port_w3) ... ok
test_key_status_solo_booleanos (test_realtime.TestConstructoresPuros.test_key_status_solo_booleanos) ... ok
test_ndjson_audio_content (test_realtime.TestConstructoresPuros.test_ndjson_audio_content) ... ok
test_protocolos_y_uso (test_realtime.TestConstructoresPuros.test_protocolos_y_uso) ... ok
test_stt_session_update_con_prompt (test_realtime.TestConstructoresPuros.test_stt_session_update_con_prompt) ... ok
test_stt_session_update_exacto (test_realtime.TestConstructoresPuros.test_stt_session_update_exacto) ... ok
test_tts_request_defaults_y_clamp (test_realtime.TestConstructoresPuros.test_tts_request_defaults_y_clamp) ... ok
test_wav_header_parse_y_roundtrip (test_realtime.TestConstructoresPuros.test_wav_header_parse_y_roundtrip) ... ok
test_xai_session_signature_dedup (test_realtime.TestConstructoresPuros.test_xai_session_signature_dedup) ... ok
test_xai_session_update_exacto (test_realtime.TestConstructoresPuros.test_xai_session_update_exacto) ... ok
test_xai_session_update_sin_reasoning_y_con_resumption (test_realtime.TestConstructoresPuros.test_xai_session_update_sin_reasoning_y_con_resumption) ... ok
test_mint_body_exacta_y_bearer (test_realtime.TestMintXAI.test_mint_body_exacta_y_bearer) ... ok
test_mint_sin_clave_falla (test_realtime.TestMintXAI.test_mint_sin_clave_falla) ... ok
test_mock_free_voice_subprotocolos_y_uso (test_realtime.TestMocks.test_mock_free_voice_subprotocolos_y_uso) ... ok
test_mock_stt_clear_reinicia_buffer (test_realtime.TestMocks.test_mock_stt_clear_reinicia_buffer) ... ok
test_mock_stt_handshake_y_transcripcion (test_realtime.TestMocks.test_mock_stt_handshake_y_transcripcion) ... ok
test_mock_stt_sesion_updated_ecoa_config (test_realtime.TestMocks.test_mock_stt_sesion_updated_ecoa_config) ... ok
test_mock_tts_auth_es_basic_no_bearer (test_realtime.TestMocks.test_mock_tts_auth_es_basic_no_bearer) ... ok
test_mock_tts_ndjson_dos_chunks_48k (test_realtime.TestMocks.test_mock_tts_ndjson_dos_chunks_48k) ... ok
test_mock_tts_sin_auth_401 (test_realtime.TestMocks.test_mock_tts_sin_auth_401) ... ok
test_mock_xai_commit_transcribe_entrada (test_realtime.TestMocks.test_mock_xai_commit_transcribe_entrada) ... ok
test_mock_xai_handshake_subprotocolo_y_sesion (test_realtime.TestMocks.test_mock_xai_handshake_subprotocolo_y_sesion) ... ok
test_mock_xai_response_create_audio_y_transcript (test_realtime.TestMocks.test_mock_xai_response_create_audio_y_transcript) ... ok
test_ws_client_ping_pong_contra_mock (test_realtime.TestMocks.test_ws_client_ping_pong_contra_mock) ... ok
test_stt_sin_clave_ni_mock (test_realtime.TestSinClave.test_stt_sin_clave_ni_mock) ... ok
test_tts_sin_clave_ni_mock (test_realtime.TestSinClave.test_tts_sin_clave_ni_mock) ... ok
test_tts_sin_texto (test_realtime.TestSinClave.test_tts_sin_texto) ... ok
test_xai_sin_clave_ni_mock (test_realtime.TestSinClave.test_xai_sin_clave_ni_mock) ... ok
test_extraer_bearer (test_auth_strict.TestBearer.test_extraer_bearer) ... ok
test_carga_clave_observada (test_auth_strict.TestJwksObservado.test_carga_clave_observada) ... ok
test_token_con_kid_observado_y_firma_falsa_rechazado (test_auth_strict.TestJwksObservado.test_token_con_kid_observado_y_firma_falsa_rechazado) ... ok
test_con_flag_sin_token_401_observado (test_auth_strict.TestStrictAuthCheck.test_con_flag_sin_token_401_observado) ... ok
test_con_flag_token_invalido_401 (test_auth_strict.TestStrictAuthCheck.test_con_flag_token_invalido_401) ... ok
test_con_flag_token_valido_pasa (test_auth_strict.TestStrictAuthCheck.test_con_flag_token_valido_pasa) ... ok
test_con_flag_variante_por_endpoint (test_auth_strict.TestStrictAuthCheck.test_con_flag_variante_por_endpoint) ... ok
test_endpoint_fuera_de_tabla_no_se_toca (test_auth_strict.TestStrictAuthCheck.test_endpoint_fuera_de_tabla_no_se_toca) ... ok
test_flag_distinto_de_1_no_actua (test_auth_strict.TestStrictAuthCheck.test_flag_distinto_de_1_no_actua) ... ok
test_sin_flag_no_actua (test_auth_strict.TestStrictAuthCheck.test_sin_flag_no_actua) ... ok
test_ejemplos_puntuales (test_auth_strict.TestTabla401.test_ejemplos_puntuales) ... ok
test_tabla_158_ids (test_auth_strict.TestTabla401.test_tabla_158_ids) ... ok
test_variantes_reparto (test_auth_strict.TestTabla401.test_variantes_reparto) ... ok
test_alg_hs256_rechazado (test_auth_strict.TestVerificarJwt.test_alg_hs256_rechazado) ... ok
test_alg_none_rechazado (test_auth_strict.TestVerificarJwt.test_alg_none_rechazado) ... ok
test_issuer_distinto (test_auth_strict.TestVerificarJwt.test_issuer_distinto) ... ok
test_kid_desconocido (test_auth_strict.TestVerificarJwt.test_kid_desconocido) ... ok
test_malformado (test_auth_strict.TestVerificarJwt.test_malformado) ... ok
test_nbf_futuro (test_auth_strict.TestVerificarJwt.test_nbf_futuro) ... ok
test_payload_alterado_firma_invalida (test_auth_strict.TestVerificarJwt.test_payload_alterado_firma_invalida) ... ok
test_sin_exp (test_auth_strict.TestVerificarJwt.test_sin_exp) ... ok
test_sin_token (test_auth_strict.TestVerificarJwt.test_sin_token) ... ok
test_token_expirado (test_auth_strict.TestVerificarJwt.test_token_expirado) ... ok
test_token_valido (test_auth_strict.TestVerificarJwt.test_token_valido) ... ok

----------------------------------------------------------------------
Ran 133 tests in 108.997s

OK
```
