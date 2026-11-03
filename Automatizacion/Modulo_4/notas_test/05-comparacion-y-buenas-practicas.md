# 5. unittest vs pytest, y buenas prácticas de TDD

## 5.1 Comparación directa

| Aspecto | `unittest` | `pytest` |
|---|---|---|
| Instalación | Incluido en Python (stdlib) | `pip install pytest` |
| Estructura de test | Clases que heredan de `TestCase` | Funciones sueltas (también soporta clases) |
| Assertions | Métodos `self.assertX(...)` | `assert` nativo de Python |
| Setup/teardown | `setUp` / `tearDown` (métodos) | Fixtures con `yield` (más flexibles y reutilizables) |
| Parametrización | Requiere `subTest` o librerías extra | `@pytest.mark.parametrize` nativo |
| Mensajes de error | Genéricos salvo que uses el assert específico | Detallados automáticamente (introspección de `assert`) |
| Plugins/ecosistema | Limitado | Muy amplio (`pytest-cov`, `pytest-mock`, `pytest-django`, `pytest-xdist`, etc.) |
| Compatibilidad | — | Puede correr tests escritos con `unittest` sin cambios |

### ¿Cuál elegir?

- **`pytest`** es la opción recomendada para proyectos nuevos: menos código repetitivo, fixtures más potentes, mejor legibilidad y un ecosistema de plugins enorme.
- **`unittest`** sigue siendo válido cuando: no podés instalar dependencias externas, estás en un proyecto legacy que ya lo usa, o preferís la estructura explícita de clases estilo xUnit.
- Un dato práctico: **pytest puede ejecutar tests escritos con `unittest` sin modificarlos**. Podés migrar gradualmente, o simplemente correr `pytest` como test runner incluso en proyectos con tests estilo `unittest`.

## 5.2 Estructura de proyecto recomendada

```
mi_proyecto/
├── src/
│   └── mi_paquete/
│       ├── __init__.py
│       ├── calculadora.py
│       └── validador.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_calculadora.py
│   └── test_validador.py
├── pyproject.toml
└── README.md
```

Separar `src/` de `tests/` evita que accidentalmente importes el código sin pasar por la instalación real del paquete, lo que detecta antes errores de empaquetado.

### Configuración mínima en `pyproject.toml`

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = "test_*.py"
python_functions = "test_*"
```

## 5.3 El ciclo TDD en la práctica diaria

1. **Escribí la lista de casos** antes de tocar código: caso feliz, casos límite, casos de error. Por ejemplo para `dividir`: número positivo, número negativo, división por cero, división entre floats.
2. **Un test a la vez.** No escribas cinco tests y después toda la implementación. El ciclo es corto: un test, mínimo código, refactor, repetir.
3. **El código mínimo puede ser "feo" a propósito.** Si el test pide que `sumar(2, 2)` devuelva `4`, es válido (aunque ridículo) hacer `return 4` en el primer paso si eso te obliga a escribir un segundo test que rompa esa trampa (`sumar(1, 1)` debe dar `2`). Esta técnica se llama *fake it till you make it* y ayuda a no sobre-diseñar de entrada.
4. **Refactorizá con frecuencia**, no solo al final. El refactor es parte del ciclo, no un paso opcional.
5. **Los tests también se refactorizan.** Si se duplica lógica de setup entre tests, extraela a una fixture o a un `setUp`.

## 5.4 Qué testear (y qué no)

**Sí testear:**
- Lógica de negocio con condicionales, cálculos, validaciones.
- Casos límite: cero, negativos, listas vacías, `None`, strings vacíos.
- Manejo de errores y excepciones esperadas.
- Contratos entre módulos (qué recibe y qué devuelve una función pública).

**Generalmente no hace falta testear directamente:**
- Getters/setters triviales sin lógica.
- Código de terceros (asumí que las librerías que usás ya están testeadas; en cambio, testeá *cómo tu código las usa*).
- Detalles de implementación privados que pueden cambiar sin afectar el comportamiento observable (evitá testear métodos "privados" `_con_guion_bajo` directamente; testealos a través de la interfaz pública).

## 5.5 Test doubles: nombres que vale la pena conocer

| Término | Qué hace |
|---|---|
| **Dummy** | Objeto que se pasa solo para completar una firma, nunca se usa realmente. |
| **Stub** | Devuelve respuestas predefinidas, sin lógica real. |
| **Fake** | Implementación simplificada pero funcional (ej: una "base de datos" en memoria en vez de PostgreSQL). |
| **Mock** | Verifica que se lo haya llamado de cierta forma (`assert_called_once_with`). |
| **Spy** | Como un mock, pero envuelve al objeto real y además registra las llamadas. |

En Python, `unittest.mock.MagicMock` puede actuar como stub, mock o spy según cómo lo configures.

## 5.6 Cobertura de tests (`coverage`)

La cobertura mide qué porcentaje de líneas de código fueron ejecutadas por los tests. Es una métrica útil, **pero no un objetivo en sí mismo**: 100% de cobertura no garantiza ausencia de bugs si los asserts son débiles.

```bash
pip install pytest-cov

pytest --cov=src --cov-report=term-missing
```

Salida típica:

```
Name                        Stmts   Miss  Cover   Missing
---------------------------------------------------------
src/mi_paquete/calculadora.py    8      0   100%
src/mi_paquete/validador.py      6      1    83%   14
---------------------------------------------------------
TOTAL                            14      1    93%
```

La columna `Missing` indica qué líneas nunca se ejecutaron durante los tests: son candidatas a necesitar un caso de prueba nuevo.

## 5.7 Errores comunes al empezar con TDD

- **Escribir todos los tests antes que todo el código.** Rompe el ciclo corto; se pierde el feedback incremental.
- **Tests que dependen del orden de ejecución.** Cada test debe poder correr solo, en cualquier orden. Si un test necesita que otro haya corrido antes, hay un problema de diseño (probablemente falta una fixture).
- **Tests lentos por hablar con recursos reales** (red, disco, base de datos). Usá mocks/fakes para mantener la suite rápida; dejá los tests de integración reales en una suite separada.
- **Asserts poco específicos**, como `assert resultado` cuando lo que corresponde es `assert resultado == 5`. Un assert débil deja pasar bugs.
- **No dejar fallar el test primero.** Si nunca viste el test en rojo, no sabés si realmente está probando algo.

## 5.8 Resumen de comandos útiles

```bash
# unittest
python -m unittest discover -v

# pytest
pytest -v                          # detalle por test
pytest -x                          # detener en el primer fallo
pytest -k "email"                  # correr solo tests que matcheen "email" en el nombre
pytest --cov=src --cov-report=term-missing   # cobertura
pytest -m "not slow"               # excluir tests marcados como @pytest.mark.slow
```

---

Con esto cerramos la guía. El recorrido fue: teoría del ciclo Red-Green-Refactor → la misma implementación con `unittest` → la misma implementación con `pytest` → fixtures, mocks y parametrize → comparación y buenas prácticas para llevarlo a un proyecto real.
