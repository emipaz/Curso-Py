# Guía de TDD en Python (unittest y pytest)

Esta guía está dividida en varios archivos para que puedas leerla en orden o saltar directo al tema que te interese.

## Índice

1. [01-introduccion-tdd.md](01-introduccion-tdd.md) — Qué es TDD, el ciclo Red-Green-Refactor, ventajas y mitos.
2. [02-tdd-con-unittest.md](02-tdd-con-unittest.md) — TDD paso a paso usando el módulo estándar `unittest`.
3. [03-tdd-con-pytest.md](03-tdd-con-pytest.md) — El mismo desarrollo, ahora con `pytest`.
4. [04-fixtures-mocks-parametrize.md](04-fixtures-mocks-parametrize.md) — Fixtures, mocks/monkeypatching y tests parametrizados.
5. [05-comparacion-y-buenas-practicas.md](05-comparacion-y-buenas-practicas.md) — unittest vs pytest, estructura de proyecto, cobertura y buenas prácticas.

## Ejemplo guía

A lo largo de todos los archivos vamos a desarrollar, con TDD real (test primero, código después), una pequeña clase `Calculadora` y una función `validar_email`. La idea es que veas la evolución del código guiada por los tests, no solo tests sueltos al final.

## Requisitos

```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

pip install pytest pytest-cov
```

`unittest` no necesita instalación: viene incluido en la biblioteca estándar de Python.
