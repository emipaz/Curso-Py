# Réplica de la actividad Vue.js (Módulo 1, Desarrollo web)

Proyecto Vue 3 + Vite con tres componentes (`Heading`, `Information`, `Copyright`) importados desde `App.vue`.

Esta guía asume que **no tenés nada instalado** (ni Node ni npm) y que partís de cero.

---

## 1. Requisitos

- Un sistema operativo Windows 10/11, macOS o Linux.
- Conexión a Internet (para descargar Node y las dependencias).
- Un editor de código (recomendado: [Visual Studio Code](https://code.visualstudio.com/)).
- Un navegador web (Chrome, Edge, Firefox...).

## 2. Instalar Node.js (incluye npm)

Vue y Vite corren sobre Node.js, y **npm** (el gestor de paquetes) viene incluido con él.
Se necesita Node **18 o superior** (recomendado: la versión **LTS**).

### Windows

**Opción A, instalador (la más simple):**
1. Entrá a https://nodejs.org y descargá la versión **LTS**.
2. Ejecutá el instalador `.msi` y aceptá las opciones por defecto (dejá marcado "Add to PATH").
3. **Cerrá y volvé a abrir** la terminal (o VS Code) para que tome el cambio.

**Opción B, por terminal con winget:**
```powershell
winget install OpenJS.NodeJS.LTS
```

### macOS

Con el instalador de https://nodejs.org (LTS), o con Homebrew:
```bash
brew install node
```

### Linux (Debian/Ubuntu)

```bash
sudo apt update
sudo apt install nodejs npm
```
Si la versión que instala es menor a 18, usá [nvm](https://github.com/nvm-sh/nvm) o el instalador de nodejs.org.

### Verificar la instalación

Abrí una terminal nueva y ejecutá:

```bash
node -v
npm -v
```

Deberías ver dos versiones, por ejemplo `v22.18.0` y `11.19.1`.
Si dice *"node no se reconoce como un comando"*, cerrá y reabrí la terminal; si sigue igual, reiniciá la PC o revisá que Node esté en el PATH.

> **Windows / PowerShell:** si `npm` da un error de "la ejecución de scripts está deshabilitada", ejecutá una sola vez:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```
> o usá `cmd` / Git Bash en lugar de PowerShell.

## 3. Obtener el proyecto

Ubicate en la carpeta `Actividad_Vue_Replica` (la que contiene `package.json`).

- **Si ya tenés el repo:** abrí la carpeta en VS Code (`Archivo > Abrir carpeta`).
- **Si te pasaron un zip:** extraelo en una carpeta fácil de encontrar (por ejemplo el Escritorio) y abrila en VS Code.

Abrí una terminal **dentro de esa carpeta**. En VS Code: `Terminal > Nueva terminal`. Comprobá que estás en el lugar correcto:

```bash
# Windows (PowerShell)
dir package.json
# macOS / Linux
ls package.json
```
Tiene que aparecer `package.json`. Si dice que no existe, estás en la carpeta equivocada: usá `cd` para entrar a `Actividad_Vue_Replica`.

## 4. Instalar las dependencias

```bash
npm install
```

Qué hace: lee `package.json` y descarga Vue, Vite y el plugin de Vue en una carpeta nueva `node_modules/`. Necesita Internet y puede tardar un minuto.
Pueden aparecer avisos (`npm warn ...`) y un mensaje sobre `npm audit`; son normales y no impiden continuar. Lo que importa es que **no termine con `npm error`**.

## 5. Ejecutar el servidor de desarrollo

```bash
npm run dev
```

Verás algo así:

```
  VITE v5.x.x  ready in 300 ms

  ➜  Local:   http://localhost:5173/
```

Abrí http://localhost:5173 en el navegador (o `Ctrl + clic` sobre el link en la terminal).

Debería verse una página con fondo "antique white" que dice **Coursera Vue.js Demo**, con:

1. **¡Bienvenido a Vue!**: una barra con dos enlaces.
2. **¡Demo de Vue completada!**: un cuadro con texto y el botón **Alternar color de fondo**. Al hacer clic, el fondo del cuadro cambia a violeta claro; otro clic lo devuelve a blanco antiguo.
3. Al pie, el mensaje de **Copyright**.

Mientras el servidor esté corriendo, cada vez que guardes un archivo la página se actualiza sola.
Para detenerlo, presioná `Ctrl + C` en la terminal.

> Si el puerto 5173 está ocupado, Vite usa el siguiente (5174, etc.). Fijate en la URL que muestra la terminal.

## 6. Experimentar (lo que pide la actividad)

Con el servidor corriendo, probá estos cambios y mirá cómo reacciona la página:

| Paso | Archivo | Qué hacer | Resultado esperado |
|------|---------|-----------|--------------------|
| 1 | `src/App.vue` | Quitá un componente: borrá su `import` (en `<script setup>`) **y** su etiqueta (en `<template>`). | El componente desaparece de la página. |
| 2 | `src/App.vue` | Volvé a agregarlo: `import Heading from './components/Heading.vue'` y `<Heading />`. | Reaparece. Las mayúsculas deben coincidir. |
| 3 | `src/App.vue` | Cambiá el orden de las etiquetas en `<template>`. | Cambia el orden en pantalla. El orden de los `import` no importa. |
| 4 | `src/components/Copyright.vue` | Cambiá el nombre después de "Copyright 2025". | El pie de página muestra tu nombre. |
| 5 | `src/components/Information.vue` | Leé `data()` (`bgColor`), `v-bind:class` y `v-on:click`. | Entendés cómo el botón alterna la clase `vueBg`. |

Si borrás un componente, **no** hace falta borrar el archivo `.vue`: alcanza con quitar el `import` y la etiqueta.

## 7. Generar la versión de producción (opcional)

```bash
npm run build      # genera la carpeta dist/ con los archivos finales
npm run preview    # sirve esa carpeta para probarla (http://localhost:4173)
```

## Estructura del proyecto

```
Actividad_Vue_Replica/
├── index.html              # HTML base con <div id="app">
├── package.json            # dependencias y scripts (dev, build, preview)
├── vite.config.js          # configuración de Vite + plugin de Vue
└── src/
    ├── main.js             # arranca la app: createApp(App).mount('#app')
    ├── App.vue             # componente principal, importa los demás
    ├── style.css
    └── components/
        ├── Heading.vue     # título y barra de navegación
        ├── Information.vue # texto + botón que alterna el color de fondo
        └── Copyright.vue   # pie de página
```

Cada archivo `.vue` tiene tres áreas: `<script>` (lógica), `<template>` (HTML) y `<style>` (CSS).

## Problemas frecuentes

| Síntoma | Causa / solución |
|---------|------------------|
| `node` / `npm` "no se reconoce" | Node no está instalado o la terminal se abrió antes de instalarlo. Reabrí la terminal; si persiste, reiniciá. |
| `npm error enoent ... package.json` | Estás en la carpeta equivocada. Entrá a `Actividad_Vue_Replica` con `cd`. |
| `'vite' no se reconoce` | Falta ejecutar `npm install`. |
| Error de scripts deshabilitados en PowerShell | Ver el recuadro de la sección 2 (`Set-ExecutionPolicy`). |
| La página no carga | Verificá que `npm run dev` siga corriendo y que uses la URL que muestra la terminal. |
| Pantalla en blanco tras editar | Mirá la terminal y la consola del navegador (`F12`): suele ser un error de sintaxis o un nombre de componente mal escrito. |
| Quiero empezar de cero | Borrá la carpeta `node_modules/` y ejecutá `npm install` otra vez. |
