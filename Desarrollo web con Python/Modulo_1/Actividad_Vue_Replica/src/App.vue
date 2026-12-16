
<script setup>
// Paso 1: importar cada componente que se quiera usar.
// El orden de los imports no importa.
import Heading from './components/Heading.vue'
import Information from './components/Information.vue'
import Copyright from './components/Copyright.vue'
</script>

<template>
  <h1>Coursera Vue.js Demo</h1>
  <!-- Paso 2: mostrarlos como etiquetas. Acá el orden SÍ importa. -->
  <Heading />
  <Information />
  <Copyright />
</template>

<style>
  /* Fondo "antique white" y texto casi negro. */
  body {
    color: #242424;
    background-color: antiquewhite;
  }
</style>
