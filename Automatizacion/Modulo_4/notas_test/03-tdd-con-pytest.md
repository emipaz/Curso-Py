# 3. TDD con `pytest`

`pytest` es un framework de terceros (`pip install pytest`) que se volvió el estándar de facto en el ecosistema Python por su sintaxis simple y sus herramientas (fixtures, parametrize, plugins).

## Diferencias clave frente a unittest

- No hace falta heredar de ninguna clase: los tests pueden ser **funciones sueltas**.
- Se usa la palabra clave `assert` de Python directamente, sin métodos `self.assertX`.
- pytest reescribe internamente los `assert` para dar mensajes de error muy detallados cuando fallan.
- Descubre automáticamente archivos `test_*.py` o `*_test.py` y funciones `test_*`.

## Paso 1 — RED: primer test, la suma

```python
# test_calculadora.py
import pytest
from calculadora import Calculadora


@pytest.fixture
def calc():
    # Equivalente al setUp de unittest, pero como función
    return Calculadora()


def test_suma_dos_numeros_positivos(calc):
    resultado = calc.sumar(2, 3)
    assert resultado == 5
```

Corremos:

```bash
pytest
```

Falla: `ModuleNotFoundError: No module named 'calculadora'`. RED confirmado.

## Paso 2 — GREEN

```python
# calculadora.py
class Calculadora:
    def sumar(self, a, b):
        return a + b
```

```bash
pytest -v
```

```
test_calculadora.py::test_suma_dos_numeros_positivos PASSED
```

## Paso 3 — RED/GREEN: resta

Test:

```python
def test_resta_dos_numeros(calc):
    resultado = calc.restar(10, 4)
    assert resultado == 6
```

Implementación:

```python
    def restar(self, a, b):
        return a - b
```

## Paso 4 — RED/GREEN: división y error

Con pytest, las excepciones se prueban con `pytest.raises`:

```python
def test_division_correcta(calc):
    assert calc.dividir(10, 2) == 5


def test_division_por_cero_lanza_excepcion(calc):
    with pytest.raises(ValueError, match="No se puede dividir por cero"):
        calc.dividir(10, 0)
```

El parámetro `match` verifica el mensaje de la excepción con una expresión regular; es opcional pero recomendable, así el test no pasa "por casualidad" con cualquier `ValueError`.

Implementación:

```python
    def dividir(self, a, b):
        if b == 0:
            raise ValueError("No se puede dividir por cero")
        return a / b
```

`calculadora.py` queda exactamente igual que en la versión con unittest — el código de producción no cambia según el framework de testing que uses. Lo que cambia es cómo se escribe el test.

## Assertions: simplemente `assert`

Esto es probablemente la mayor diferencia de experiencia frente a unittest:

```python
# unittest
self.assertEqual(resultado, 5)
self.assertTrue(activo)
self.assertIn(3, [1, 2, 3])

# pytest — todo es "assert" + una expresión de Python
assert resultado == 5
assert activo
assert 3 in [1, 2, 3]
```

Y si un `assert` falla, pytest muestra automáticamente un diff detallado, por ejemplo:

```
    def test_ejemplo():
>       assert [1, 2, 3] == [1, 2, 4]
E       assert [1, 2, 3] == [1, 2, 4]
E         At index 2 diff: 3 != 4
```

No hace falta elegir entre `assertEqual`, `assertListEqual`, etc.: pytest detecta el tipo y arma el mensaje.

## Segundo ejemplo: `validar_email`

```python
# test_validador.py
from validador import validar_email


def test_email_valido_retorna_true():
    assert validar_email("usuario@dominio.com") is True


def test_email_sin_arroba_retorna_false():
    assert validar_email("usuariodominio.com") is False


def test_email_sin_dominio_retorna_false():
    assert validar_email("usuario@") is False


def test_email_vacio_retorna_false():
    assert validar_email("") is False
```

Misma implementación que en el archivo anterior, sin cambios:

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

## Correr los tests

```bash
# Todos los tests del directorio actual (recursivo)
pytest

# Con detalle de cada test
pytest -v

# Un archivo puntual
pytest test_calculadora.py

# Una función puntual
pytest test_calculadora.py::test_suma_dos_numeros_positivos

# Parar en el primer fallo
pytest -x

# Mostrar los "print()" (por defecto pytest los captura y oculta)
pytest -s
```

## `setup`/`teardown` en pytest

En vez de `setUp`/`tearDown`, pytest usa fixtures con `yield`:

```python
@pytest.fixture
def calc():
    print("Preparando calculadora...")   # equivalente a setUp
    calc = Calculadora()
    yield calc                            # esto es lo que recibe el test
    print("Limpiando...")                 # equivalente a tearDown, corre después
```

Vamos a ver fixtures en profundidad, junto con mocks y tests parametrizados, en el próximo archivo.

➡️ Siguiente: [04-fixtures-mocks-parametrize.md](04-fixtures-mocks-parametrize.md)
