<script>
  // Variable reactiva bgColor, con valor inicial false.
  export default {
    data() {
      return {
        bgColor: false
      };
    }
  }
</script>

<template>
  <h2>¡Demo de Vue completada!</h2>

  <!-- v-bind:class aplica la clase vueBg solo cuando bgColor es true -->
  <div v-bind:class="{ vueBg: bgColor }" class="main-info">
    <p>
      Vue.js es un framework progresivo de JavaScript, popular por su curva de aprendizaje accesible y su flexibilidad. Su arquitectura basada en componentes permite construir interfaces de usuario de forma eficiente y mantenible, tanto para un widget interactivo pequeño como para una aplicación de página única completa.
      <br/>
      Con una sintaxis intuitiva, documentación extensa y una comunidad activa, es una excelente opción para desarrolladores de todos los niveles.
    </p>
    <!-- v-on:click invierte bgColor: alterna entre fondo antique white y violeta claro -->
    <button v-on:click="bgColor = !bgColor">Alternar color de fondo</button>
  </div>
</template>

<style scoped>
  .main-info {
    border: 3px solid;
  }

  .vueBg {
    background-color: #CBC3E3;
  }
</style>
