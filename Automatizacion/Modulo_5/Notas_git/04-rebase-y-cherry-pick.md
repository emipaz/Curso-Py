# 04 - Rebase y cherry-pick

## PARTE A: Rebase

### 1. Qué hace

Rebase **toma tus commits, los "levanta" y los vuelve a aplicar sobre otra base**. Los commits resultantes son nuevos (hashes distintos) aunque tengan el mismo contenido.

```
Antes:            main:    A---B---C
                                \
                  feature:       D---E

Después de `git switch feature && git rebase main`:

                  main:    A---B---C
                                    \
                  feature:           D'---E'
```

```bash
git switch feature
git rebase main                  # reaplica los commits de feature encima de main
```

Si hay conflictos, Git frena commit por commit:
```bash
# resolvés el archivo
git add archivo
git rebase --continue
# o
git rebase --skip                # saltear ese commit
git rebase --abort               # cancelar todo, volver a como estabas
```

### 2. ⚠️ ours/theirs al revés

En un rebase, Git aplica **tus commits sobre la otra rama**, así que:
- `--ours` = la rama base sobre la que estás rebasando (ej. `main`).
- `--theirs` = **tu** commit que se está reaplicando.

Es lo opuesto a un merge. Si te confundís, mirá `git status`: te dice qué commit se está aplicando.

### 3. La regla de oro

**Nunca hagas rebase de commits que ya están pusheados y que otros usan.** Reescribe historia; los demás van a tener commits "fantasma" y conflictos raros. Rebasear tu rama personal de feature está bien (y después `push --force-with-lease`).

### 4. Rebase interactivo (la navaja suiza)

```bash
git rebase -i HEAD~4             # editar los últimos 4 commits
git rebase -i main               # editar todos los commits de tu rama desde main
git rebase -i --root             # incluso el primer commit
```

Se abre un editor con una lista (del más viejo al más nuevo):

```
pick a1b2c3 Agrega login
pick d4e5f6 Fix typo
pick 789abc Agrega tests de login
pick fedcba Ups, arreglo test
```

Podés cambiar la palabra del comienzo, **reordenar líneas** o **borrar líneas** (eso descarta el commit):

| Comando | Qué hace |
|---------|----------|
| `pick` (p) | dejar el commit tal cual |
| `reword` (r) | cambiar el mensaje |
| `edit` (e) | frenar en ese commit para modificarlo (o dividirlo) |
| `squash` (s) | fusionar con el commit anterior y combinar mensajes |
| `fixup` (f) | fusionar con el anterior y **descartar** este mensaje |
| `drop` (d) | eliminar el commit |
| `exec` (x) | correr un comando shell tras ese commit (ej. tests) |
| `break` (b) | pausa para que revises |

Ejemplo de limpiar historia antes de un PR:

```
pick a1b2c3 Agrega login
fixup d4e5f6 Fix typo
pick 789abc Agrega tests de login
fixup fedcba Ups, arreglo test
```
Resultado: 2 commits limpios.

#### Dividir un commit en dos

```bash
git rebase -i <commit-anterior-al-que-queres-dividir>
# marcá el commit como `edit`
git reset HEAD~            # deshace el commit pero deja los cambios sin stagear
git add -p                 # armás el primer commit
git commit -m "Parte 1"
git add -p
git commit -m "Parte 2"
git rebase --continue
```

#### Correr tests en cada commit (verificar que ninguno rompe)

```bash
git rebase -i main --exec "npm test"
```

### 5. fixup + autosquash: el flujo más cómodo

Te das cuenta de que un cambio pertenece a un commit anterior (no al último). En vez de abrir el editor a mano:

```bash
git add archivo
git commit --fixup <hash-del-commit-viejo>     # crea un commit "fixup! mensaje original"
git rebase -i --autosquash main                # Git ordena y marca los fixup solo
```
Para que `--autosquash` sea siempre el default:
```bash
git config --global rebase.autosquash true
```

### 6. `rebase --onto`: mover una rama a otra base

Es el rebase "quirúrgico". Sintaxis:

```bash
git rebase --onto <nueva-base> <viejo-punto-de-corte> <rama>
```
Se lee: "tomá los commits de `<rama>` que vienen **después** de `<viejo-punto-de-corte>` y ponelos sobre `<nueva-base>`".

**Caso 1: creaste `feature-b` desde `feature-a` y `feature-a` ya se mergeó a `main` (squash). Querés mover `feature-b` a `main`.**

```
main:       A---B
                 \
feature-a:        C---D
                       \
feature-b:              E---F
```
```bash
git rebase --onto main feature-a feature-b
```
Resultado: `E'---F'` sobre `main`, sin arrastrar `C` ni `D`.

**Caso 2: sacar commits del medio** (tirar los últimos 3 commits previos a un rango):
```bash
git rebase --onto HEAD~5 HEAD~3        # elimina los commits HEAD~4 y HEAD~3 de la historia
```

### 7. Más opciones útiles

```bash
git rebase --update-refs main            # (2.38+) si tenés ramas apiladas, actualiza todas a la vez
git rebase --rebase-merges main          # conserva la topología de merges internos en vez de aplanarlos
git rebase -X theirs main                # ante conflictos, prioriza tus commits (cuidado: invertido, ver punto 2)
git pull --rebase --autostash            # guarda cambios sin commitear, rebasea y los restaura
git rebase --abort                       # si te perdiste
```

### 8. Rebase vs merge: ¿cuál uso?

- Para **actualizar tu feature con lo nuevo de main** antes del PR: rebase (historial limpio) o merge (más seguro si la rama es compartida).
- Para **integrar tu feature a main**: lo define el equipo (merge commit, squash o rebase-and-merge).
- Si tenés dudas y hay otros en la rama: **merge**.

---

## PARTE B: Cherry-pick

### 1. Qué hace

Copia **un commit** (o varios) de cualquier rama y lo aplica en la rama actual como un commit nuevo. Perfecto para: hotfix que tenés que llevar a otra versión, rescatar un commit de una rama que no querés mergear completa.

```bash
git switch release-1.0
git cherry-pick <hash>
```

### 2. Variantes

```bash
git cherry-pick A B C                    # varios commits sueltos
git cherry-pick A..D                     # rango: desde DESPUÉS de A hasta D (A no entra)
git cherry-pick A^..D                    # rango incluyendo A
git cherry-pick -x <hash>                # agrega "(cherry picked from commit ...)" al mensaje: trazabilidad
git cherry-pick -n <hash>                # --no-commit: aplica los cambios al working dir/staging sin commitear
git cherry-pick -e <hash>                # editar el mensaje
git cherry-pick -m 1 <hash-de-merge>     # cherry-pick de un commit de MERGE: -m indica cuál padre es la "línea principal"
git cherry-pick --signoff <hash>
```

### 3. Conflictos

Igual que en rebase:
```bash
git cherry-pick --continue
git cherry-pick --skip
git cherry-pick --abort
```

### 4. Cherry-pick sin commit: tomar solo una parte

```bash
git cherry-pick -n <hash>
git restore --staged .                   # saca todo del staging
git add -p                               # elegís solo los hunks que querés
git commit
git restore .                            # descarta el resto
```

### 5. Detectar qué commits ya fueron "cherry-pickeados"

```bash
git cherry -v main feature               # marca con + los commits de feature que NO tienen equivalente en main, con - los que sí
git log --cherry-pick --left-right main...feature   # oculta los commits equivalentes en ambos lados
```

### 6. Cuidado

- Cherry-pick **duplica** el commit (hash distinto). Si después mergeás la rama original, Git suele manejarlo bien (detecta cambios idénticos), pero puede dar conflictos raros si tocaron más cosas.
- Úsalo con criterio: si cherry-pickeás todo, probablemente lo que querías era un merge o rebase.

---

## Ejercicios

1. Creá una rama con 4 commits (uno con typo, uno que es un "ups"). Con `rebase -i`, usá `fixup` y `reword` para dejarla en 2 commits limpios.
2. Dividí un commit grande en dos con `edit` + `reset HEAD~` + `add -p`.
3. Hacé un commit con `--fixup` a un commit viejo y limpialo con `--autosquash`.
4. Armá `feature-a` → `feature-b` (apilada), "mergeá" `feature-a` con squash a `main`, y mové `feature-b` con `rebase --onto`.
5. Hacé un hotfix en `main` y llevalo a `release-1.0` con `cherry-pick -x`.
6. Provocá un conflicto en un rebase y comprobá qué es `--ours` y qué es `--theirs`.
