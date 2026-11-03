# 2. TDD con `unittest`

`unittest` es el framework de testing incluido en la biblioteca estándar de Python (inspirado en JUnit de Java). No requiere instalar nada.

## Estructura básica

- Los tests se agrupan en clases que heredan de `unittest.TestCase`.
- Cada método de test empieza con `test_`.
- Se usan métodos `self.assertX(...)` para las verificaciones (asserts).
- Para correr los tests: `python -m unittest` o `python -m unittest nombre_archivo.py`.

Estructura de carpetas que vamos a usar:

```
proyecto/
├── calculadora.py
└── test_calculadora.py
```

## Paso 1 — RED: primer test, la suma

Escribimos el test **antes** de que exista `calculadora.py`.

```python
# test_calculadora.py
import unittest
from calculadora import Calculadora


class TestCalculadora(unittest.TestCase):

    def setUp(self):
        # Se ejecuta antes de CADA test. Ideal para inicializar objetos.
        self.calc = Calculadora()

    def test_suma_dos_numeros_positivos(self):
        resultado = self.calc.sumar(2, 3)
        self.assertEqual(resultado, 5)


if __name__ == "__main__":
    unittest.main()
```

Si corremos esto ahora:

```bash
python -m unittest test_calculadora.py
```

Falla con `ModuleNotFoundError: No module named 'calculadora'`. Eso es RED: el test falla porque el código todavía no existe.

## Paso 2 — GREEN: el mínimo código para pasar

```python
# calculadora.py
class Calculadora:
    def sumar(self, a, b):
        return a + b
```

Corremos de nuevo:

```bash
python -m unittest test_calculadora.py
```

```
.
----------------------------------------------------------------------
Ran 1 test in 0.000s

OK
```

Test en verde. No hay nada que refactorizar todavía porque el código es trivial, así que seguimos al próximo requisito.

## Paso 3 — RED: agregamos la resta

```python
    def test_resta_dos_numeros(self):
        resultado = self.calc.restar(10, 4)
        self.assertEqual(resultado, 6)
```

Falla con `AttributeError: 'Calculadora' object has no attribute 'restar'`.

## Paso 3 — GREEN

```python
    def restar(self, a, b):
        return a - b
```

Pasa. Seguimos.

## Paso 4 — RED: división, incluyendo el caso de error

Acá es donde TDD empieza a mostrar su valor: pensamos en el caso límite (dividir por cero) **antes** de escribir la implementación.

```python
    def test_division_correcta(self):
        resultado = self.calc.dividir(10, 2)
        self.assertEqual(resultado, 5)

    def test_division_por_cero_lanza_excepcion(self):
        with self.assertRaises(ValueError):
            self.calc.dividir(10, 0)
```

## Paso 4 — GREEN

```python
    def dividir(self, a, b):
        if b == 0:
            raise ValueError("No se puede dividir por cero")
        return a / b
```

## Paso 4 — REFACTOR

Con los cuatro tests en verde, podemos mirar la clase completa y decidir si hay algo para mejorar. En este caso el código es simple y no hace falta refactor todavía. Así queda `calculadora.py` completo:

```python
# calculadora.py
class Calculadora:
    def sumar(self, a, b):
        return a + b

    def restar(self, a, b):
        return a - b

    def dividir(self, a, b):
        if b == 0:
            raise ValueError("No se puede dividir por cero")
        return a / b
```

## Assertions más usadas en unittest

```python
self.assertEqual(a, b)         # a == b
self.assertNotEqual(a, b)      # a != b
self.assertTrue(x)             # bool(x) is True
self.assertFalse(x)            # bool(x) is False
self.assertIsNone(x)           # x is None
self.assertIn(a, lista)        # a in lista
self.assertRaises(Excepcion)   # se usa como context manager
self.assertAlmostEqual(a, b)   # útil para floats (evita errores de precisión)
```

## Segundo ejemplo: `validar_email` (con setUp/tearDown)

Vamos con otro caso, esta vez una función simple de validación.

```python
# test_validador.py
import unittest
from validador import validar_email


class TestValidarEmail(unittest.TestCase):

    def test_email_valido_retorna_true(self):
        self.assertTrue(validar_email("usuario@dominio.com"))

    def test_email_sin_arroba_retorna_false(self):
        self.assertFalse(validar_email("usuariodominio.com"))

    def test_email_sin_dominio_retorna_false(self):
        self.assertFalse(validar_email("usuario@"))

    def test_email_vacio_retorna_false(self):
        self.assertFalse(validar_email(""))


if __name__ == "__main__":
    unittest.main()
```

Implementación mínima que satisface los cuatro tests:

```python
# validador.py
def validar_email(email):
    if "@" not in email:
        return False
    usuario, _, dominio = email.partition("@")
    if not usuario or not dominio:
        return False
    return True
```

## Organizar muchos tests: `setUp` y `tearDown`

```python
class TestConRecursos(unittest.TestCase):

    def setUp(self):
        # Corre antes de cada test
        self.datos = {"a": 1, "b": 2}

    def tearDown(self):
        # Corre después de cada test, incluso si falló
        self.datos = None

    def test_algo(self):
        self.assertEqual(self.datos["a"], 1)
```

Para lógica que se ejecuta **una sola vez** por clase (por ejemplo, abrir una conexión costosa), existen `setUpClass` / `tearDownClass` como `classmethod`.

## Correr los tests

```bash
# Un archivo puntual
python -m unittest test_calculadora.py

# Descubrir automáticamente todos los archivos test_*.py
python -m unittest discover

# Con más detalle en la salida
python -m unittest discover -v
```

➡️ Siguiente: [03-tdd-con-pytest.md](03-tdd-con-pytest.md) — el mismo desarrollo, con pytest.
