# 1. Introducción a TDD

## ¿Qué es TDD?

TDD (*Test-Driven Development*, Desarrollo Guiado por Pruebas) es una técnica de desarrollo donde **escribís el test antes que el código de producción**. El test define el comportamiento esperado; el código se escribe después, únicamente para satisfacer ese test.

No es "escribir tests". Es usar los tests como herramienta de diseño.

## El ciclo Red-Green-Refactor

TDD se basa en un ciclo corto que se repite constantemente:

```
┌─────────────┐
│  1. RED     │  Escribís un test que falla (porque el código
│  (falla)    │  todavía no existe o no hace lo que debería)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  2. GREEN   │  Escribís el código MÍNIMO necesario para que
│  (pasa)     │  el test pase. Sin elegancia, sin optimizar.
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ 3. REFACTOR │  Ahora que el test protege el comportamiento,
│  (mejorás)  │  limpiás el código sin romper nada.
└──────┬──────┘
       │
       └──────► vuelve a 1 (nuevo test, nuevo requisito)
```

### 1. Red — escribir un test que falla

Escribís el test para una funcionalidad que **todavía no existe**. Al correrlo, tiene que fallar (por eso "red", rojo). Si pasa de entrada, algo está mal: o el test no prueba nada, o la funcionalidad ya existía.

### 2. Green — el mínimo código para pasar

Escribís la implementación más simple posible que haga pasar el test. Incluso si es una solución "tonta" o hardcodeada. El objetivo en este paso no es la elegancia, es la correctitud mínima.

### 3. Refactor — mejorar sin romper

Con el test en verde como red de seguridad, mejorás el diseño del código: eliminás duplicación, mejorás nombres, extraés funciones. Corrés los tests después de cada cambio para confirmar que nada se rompió.

## ¿Por qué escribir el test primero?

- **Te obliga a pensar en la interfaz antes que en la implementación.** Diseñás cómo se va a usar el código, no cómo se va a construir.
- **Evita over-engineering.** Solo escribís el código necesario para pasar el test actual, no funcionalidad "por las dudas".
- **Da una red de seguridad real.** Si el test se escribió antes que el código, sabés que efectivamente prueba algo (lo viste fallar).
- **Documentación viva.** Los tests describen el comportamiento esperado del sistema, y se actualizan junto con el código.

## Mitos comunes sobre TDD

| Mito | Realidad |
|---|---|
| "TDD significa 100% de cobertura" | La cobertura es una consecuencia, no el objetivo. Podés tener 100% de cobertura con tests inútiles. |
| "TDD duplica el tiempo de desarrollo" | A corto plazo cuesta más escribir; a mediano/largo plazo ahorra tiempo de debugging y regresiones. |
| "Solo sirve para proyectos grandes" | Es útil incluso en scripts chicos, porque ordena el diseño desde el principio. |
| "Hay que testear todo, incluso getters triviales" | TDD prioriza comportamiento con lógica real, no código trivial sin ramas de decisión. |

## La estructura de un test (AAA / Given-When-Then)

Casi todos los tests, sin importar el framework, siguen esta estructura de tres partes:

```python
def test_ejemplo():
    # Arrange (Given) — preparar los datos y el estado inicial
    a, b = 2, 3

    # Act (When) — ejecutar la acción que queremos probar
    resultado = a + b

    # Assert (Then) — verificar el resultado esperado
    assert resultado == 5
```

Este patrón se conoce como **AAA** (Arrange-Act-Assert) o **Given-When-Then**. Es la misma idea con distinto nombre.

## Cómo vamos a trabajar en esta guía

En los próximos archivos vamos a desarrollar, aplicando literalmente el ciclo Red-Green-Refactor:

1. Una clase `Calculadora` con operaciones básicas y manejo de errores (división por cero).
2. Una función `validar_email` con reglas de validación simples.

Primero con `unittest` (archivo 02), después reescribiendo lo mismo con `pytest` (archivo 03), para que compares el estilo de cada uno con el mismo problema.

➡️ Siguiente: [02-tdd-con-unittest.md](02-tdd-con-unittest.md)
