# 4. Fixtures, Mocks y Tests Parametrizados

Esta sección profundiza en herramientas que hacen que TDD con `pytest` escale bien en proyectos reales.

## 4.1 Fixtures en profundidad

Una fixture es una función que provee datos o recursos preparados para un test. Se declaran con `@pytest.fixture` y se "inyectan" como parámetro del test (pytest resuelve la inyección por el nombre del parámetro).

```python
import pytest
from calculadora import Calculadora


@pytest.fixture
def calc():
    return Calculadora()


def test_suma(calc):
    assert calc.sumar(2, 2) == 4


def test_resta(calc):
    assert calc.restar(5, 2) == 3
```

### Scope de una fixture

Por defecto, una fixture se crea de nuevo para cada test (`scope="function"`). Podés cambiar eso si el recurso es costoso de crear:

```python
@pytest.fixture(scope="module")   # se crea una sola vez por archivo de test
def conexion_db():
    conexion = crear_conexion_costosa()
    yield conexion
    conexion.cerrar()
```

Valores posibles de `scope`: `function` (default), `class`, `module`, `package`, `session`.

⚠️ Cuidado: un scope amplio (`session`) implica que el recurso se comparte entre tests, lo que puede generar dependencia entre ellos si no se resetea el estado. Usalo solo para recursos verdaderamente costosos y sin estado mutable compartido.

### `conftest.py`: compartir fixtures entre archivos

Si varias suites de test usan la misma fixture, se define una sola vez en `conftest.py` (pytest lo detecta automáticamente, sin necesidad de importarlo):

```
proyecto/
├── calculadora.py
├── conftest.py          ← fixtures compartidas
├── test_calculadora.py
└── test_validador.py
```

```python
# conftest.py
import pytest
from calculadora import Calculadora


@pytest.fixture
def calc():
    return Calculadora()
```

Ahora `test_calculadora.py` puede usar `calc` sin importarla ni definirla.

## 4.2 Mocks y Monkeypatching

Cuando el código depende de algo externo (una API, el reloj del sistema, un archivo, una base de datos), en los tests no querés depender de ese recurso real. Ahí entran los mocks.

### Ejemplo con TDD: notificador que envía un email

Supongamos que queremos una función que, al registrar un usuario, le envíe un email de bienvenida usando un servicio externo `enviar_email(destinatario, asunto, cuerpo)`.

**RED** — escribimos el test simulando el servicio de email, sin llamarlo de verdad:

```python
# test_registro.py
from unittest.mock import MagicMock
from registro import registrar_usuario


def test_registrar_usuario_envia_email_de_bienvenida():
    servicio_email_mock = MagicMock()

    registrar_usuario("ana@correo.com", servicio_email_mock)

    servicio_email_mock.enviar_email.assert_called_once_with(
        "ana@correo.com", "Bienvenida", "Gracias por registrarte"
    )
```

**GREEN**:

```python
# registro.py
def registrar_usuario(email, servicio_email):
    servicio_email.enviar_email(email, "Bienvenida", "Gracias por registrarte")
```

Esto es *inyección de dependencias*: la función recibe el servicio como parámetro, así el test puede pasarle un doble (mock) en vez del real. Es un patrón que TDD fomenta naturalmente, porque diseñar pensando en el test empuja a desacoplar dependencias.

### `monkeypatch`: reemplazar algo sin tocar la firma de la función

Cuando no podés (o no querés) inyectar la dependencia como parámetro —por ejemplo, código que usa `datetime.now()` o una variable de entorno—, `pytest` ofrece la fixture `monkeypatch`.

```python
# reloj.py
from datetime import datetime

def es_horario_laboral():
    hora = datetime.now().hour
    return 9 <= hora < 18
```

```python
# test_reloj.py
from datetime import datetime
import reloj


def test_es_horario_laboral_a_las_10(monkeypatch):
    class FechaFalsa(datetime):
        @classmethod
        def now(cls):
            return cls(2024, 1, 1, 10, 0, 0)

    monkeypatch.setattr(reloj, "datetime", FechaFalsa)

    assert reloj.es_horario_laboral() is True
```

`monkeypatch` deshace automáticamente el cambio al terminar el test, sin necesidad de un `tearDown` manual.

### `unittest.mock.patch` como alternativa (también funciona con pytest)

```python
from unittest.mock import patch
import reloj


@patch("reloj.datetime")
def test_es_horario_laboral_a_las_20(mock_datetime):
    mock_datetime.now.return_value.hour = 20
    assert reloj.es_horario_laboral() is False
```

## 4.3 Tests parametrizados

Cuando querés probar la misma lógica con varios conjuntos de datos, en vez de repetir el test, usás `@pytest.mark.parametrize`.

### Sin parametrize (repetitivo)

```python
def test_email_valido():
    assert validar_email("a@b.com") is True

def test_email_sin_arroba():
    assert validar_email("ab.com") is False

def test_email_sin_dominio():
    assert validar_email("a@") is False
```

### Con parametrize

```python
import pytest
from validador import validar_email


@pytest.mark.parametrize("email, esperado", [
    ("usuario@dominio.com", True),
    ("otro.usuario@dominio.co.ar", True),
    ("usuariodominio.com", False),   # sin @
    ("usuario@", False),             # sin dominio
    ("", False),                     # vacío
    ("@dominio.com", False),         # sin usuario
])
def test_validar_email(email, esperado):
    assert validar_email(email) == esperado
```

Al correr `pytest -v`, vas a ver cada combinación como un test independiente:

```
test_validador.py::test_validar_email[usuario@dominio.com-True] PASSED
test_validador.py::test_validar_email[usuariodominio.com-False] PASSED
test_validador.py::test_validar_email[usuario@-False] PASSED
...
```

Esto es ideal en TDD: cuando aparece un nuevo caso límite (por ejemplo, un email con espacios), simplemente agregás una fila a la lista en vez de escribir una función nueva.

### Combinando fixtures y parametrize

```python
@pytest.fixture
def calc():
    return Calculadora()


@pytest.mark.parametrize("a, b, esperado", [
    (2, 3, 5),
    (-1, 1, 0),
    (0, 0, 0),
    (100, 200, 300),
])
def test_suma_varios_casos(calc, a, b, esperado):
    assert calc.sumar(a, b) == esperado
```

## 4.4 Marcadores útiles (`markers`)

```python
@pytest.mark.skip(reason="Funcionalidad no implementada todavía")
def test_futuro():
    ...

@pytest.mark.skipif(condicion, reason="Solo aplica en Linux")
def test_especifico():
    ...

@pytest.mark.xfail(reason="Bug conocido, ver issue #42")
def test_con_bug_conocido():
    ...
```

Estos marcadores son útiles en TDD cuando escribís un test para un requisito que todavía no vas a implementar en este ciclo (`skip`), o documentás un bug conocido sin romper la suite (`xfail`).

➡️ Siguiente: [05-comparacion-y-buenas-practicas.md](05-comparacion-y-buenas-practicas.md)
