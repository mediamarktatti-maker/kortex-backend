# AutoBlur: `enabled` en frío = `false` (v21)

**RECONSTRUIDO, no el backend real.** Cierra la pista abierta de v20 §7:
el default en frío del flag `enabled` de AutoBlur.

## Literal (cliente 3.5.4, `main.js` L53528–53532)

```js
const t4 = {
  enabled: !1,
  sensitivity: "standard",
  style: "boxes",
  removeScenesOnDisable: !0,
```

- Default en frío: **`enabled: false`**. El `settings.json` persistido
  manda sobre `t4` (si existe, se lee al arrancar); solo el usuario lo
  enciende (toggle → IPC `autoblur:set-enabled`).
- Coherente con lo observado: 0 intentos de AutoBlur en frío en las
  sesiones packed v19, v20 y v21 (0 `auto-blur`/`autoblur` en
  `electron.log`, 0 `/v1/auto-blur/*` en los logs del clon).

## NO VERIFICADO

El contenido de un `settings.json` persistido real (con AutoBlur
encendido por el usuario): exigiría el perfil de un usuario real con
la función activada. Sin él, el clon mantiene B265–B268 como
`sin_implementar` (404 NestJS, la rama que el cliente maneja).
