# 08 - Flujos de trabajo y buenas prácticas

Git no te impone un flujo: lo definís vos y tu equipo. Estos son los más usados.

## 1. GitHub Flow (simple, el más común hoy)

1. `main` siempre está deployable.
2. Para cada cambio: rama nueva desde `main` (`feature/login`, `fix/bug-123`).
3. Commits chicos, push frecuente.
4. Abrís un Pull Request, se revisa, pasa CI.
5. Se mergea a `main` y se deploya.
6. Se borra la rama.

Ideal para: web apps, deploy continuo, equipos chicos/medianos.

## 2. Trunk-Based Development

- Todos integran a `main` (el "trunk") **muy seguido** (al menos a diario).
- Ramas de vida muy corta (horas o 1-2 días) o commits directos.
- Lo incompleto se esconde con **feature flags**, no con ramas largas.
- Requiere buen CI y tests automáticos.

Ideal para: equipos con CI/CD maduro. Evita el "infierno de merges".

## 3. Git Flow (más pesado, releases planificados)

Ramas permanentes: `main` (producción) y `develop` (integración). Ramas de apoyo:
- `feature/*` salen de `develop`, vuelven a `develop`.
- `release/*` salen de `develop`, se estabilizan, van a `main` y vuelven a `develop`. Se taguean.
- `hotfix/*` salen de `main`, van a `main` y a `develop`.

Ideal para: software con versiones numeradas, varias versiones en soporte (apps móviles, librerías, software de escritorio). Para web con deploy continuo suele ser excesivo.

## 4. Fork + Pull Request (open source)

Cada colaborador trabaja en su fork y propone cambios vía PR al repo original. Ver módulo 03.

## 5. Convención de nombres de ramas

```
feature/login-con-google
fix/error-al-guardar-123
hotfix/crash-en-produccion
chore/actualizar-dependencias
docs/readme-instalacion
refactor/separar-servicio-pagos
```
Incluir el número de ticket ayuda: `feature/PROJ-456-login`.

## 6. Mensajes de commit

### Estructura recomendada

```
Resumen corto en imperativo (≤ 50 caracteres)

Cuerpo opcional: explicá el POR QUÉ del cambio, no el qué (el qué lo
muestra el diff). Envolvé las líneas a ~72 caracteres.

Refs: #123
```

### Conventional Commits (estándar muy difundido)

```
feat: agrega login con Google
fix(api): corrige timeout en /users
docs: actualiza README
refactor: separa servicio de pagos
test: agrega tests de carrito
chore: actualiza dependencias
feat!: cambia formato de respuesta   # el ! marca breaking change
```
Ventaja: se pueden generar changelogs y versiones semánticas automáticamente.

## 7. Versionado semántico (SemVer) y tags

`MAJOR.MINOR.PATCH`
- `PATCH`: arreglos compatibles (1.2.3 → 1.2.4)
- `MINOR`: funcionalidad nueva compatible (1.2.3 → 1.3.0)
- `MAJOR`: cambios que rompen compatibilidad (1.2.3 → 2.0.0)

Se tagea con anotados: `git tag -a v1.3.0 -m "Release 1.3.0"`.

## 8. Cómo mantener el historial limpio

- Commits atómicos (un cambio lógico por commit).
- Antes de abrir el PR: limpiá tu rama con `rebase -i` + `fixup`/`autosquash` (módulo 04).
- Usá `pull --rebase` para evitar merges "Merge branch 'main' of origin..." en cada pull.
- Preferí `--ff-only` en main para evitar merges accidentales.
- Si el equipo usa squash merge, no te obsesiones con commits intermedios, pero igual escribí un buen mensaje de PR.

## 9. Protección de ramas

En GitHub/GitLab (Settings → Branches):
- Exigir PR y aprobaciones antes de mergear a `main`.
- Exigir que pase el CI.
- Prohibir force-push a `main`.
- Exigir historial lineal si usan rebase/squash.
- Exigir commits firmados (opcional).

## 10. Qué NO commitear

- Credenciales, tokens, claves privadas, `.env` (usá `.env.example` sin valores).
- Dependencias instaladas (`node_modules/`, `vendor/`) y builds (`dist/`).
- Archivos del sistema o del IDE (`.DS_Store`, `.idea/`), salvo configs que el equipo decida compartir.
- Binarios grandes: usá **Git LFS** (`git lfs track "*.psd"`).

Si ya se te escapó un secreto: rotalo primero y después limpiá el historial (módulo 06, punto 9).

## 11. Code review: comandos útiles

```bash
git fetch origin pull/123/head:pr-123 && git switch pr-123     # bajar un PR de GitHub
git diff origin/main...HEAD                                     # lo que aporta la rama
git log origin/main..HEAD --oneline                             # commits de la rama
git range-diff origin/main old new                              # qué cambió entre dos versiones del PR
git diff --stat origin/main...HEAD                              # tamaño del cambio
```

## 12. Checklist antes de pushear / abrir PR

- [ ] `git status` limpio, sin archivos de más.
- [ ] `git diff origin/main...HEAD` revisado (¿hay prints/debug olvidados?).
- [ ] Rama actualizada con `main`.
- [ ] Commits ordenados y con buenos mensajes.
- [ ] Tests pasando localmente.

## Ejercicios

1. Simulá GitHub Flow completo en un repo de prueba: rama, commits, merge `--no-ff`, borrar rama.
2. Simulá un hotfix de Git Flow: rama desde `main`, merge a `main` con tag, y merge a `develop`.
3. Reescribí 5 commits "feos" siguiendo Conventional Commits con `rebase -i` y `reword`.
4. Armá un tag `v1.0.0`, hacé un cambio, taguealo `v1.0.1` y mirá `git describe --tags`.
