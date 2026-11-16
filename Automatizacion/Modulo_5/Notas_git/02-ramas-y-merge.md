# 02 - Ramas y merge

## 1. Ramas básicas

```bash
git branch                       # listar locales
git branch -a                    # locales + remotas
git branch -vv                   # con último commit y upstream
git branch nueva                 # crear (sin moverte)
git switch nueva                 # moverte         (clásico: git checkout nueva)
git switch -c nueva              # crear y moverte (clásico: git checkout -b nueva)
git switch -                     # volver a la rama anterior
git branch -m nuevo-nombre       # renombrar la actual
git branch -d nombre             # borrar (solo si ya está mergeada)
git branch -D nombre             # borrar a la fuerza
git branch --merged              # ramas ya mergeadas a la actual (candidatas a borrar)
git branch --no-merged
git switch -c nueva <commit>     # crear una rama desde un commit cualquiera
```

💡 Si cambiás de rama con cambios sin commitear, Git te deja solo si no hay conflicto. Si molesta, usá `git stash` (módulo 07).

## 2. Merge

Integra los cambios de otra rama en la que estás parado.

```bash
git switch main
git merge feature
```

### Fast-forward vs merge commit

- **Fast-forward**: si `main` no avanzó desde que creaste `feature`, Git solo mueve el puntero de `main`. No hay commit de merge. Historial lineal.
- **Merge commit (3-way)**: si ambas ramas avanzaron, Git crea un commit nuevo con **dos padres**.

```bash
git merge --no-ff feature        # fuerza commit de merge aunque se pueda fast-forward (deja rastro de la rama)
git merge --ff-only feature      # solo permite fast-forward; si no se puede, falla (muy seguro para CI y main)
```

### Merge squash

Junta todos los commits de la rama en **un solo cambio staged**, sin commit de merge:

```bash
git merge --squash feature
git commit -m "Agrega feature X"
```
Queda un único commit en `main`. Ojo: Git **no sabe** que `feature` fue mergeada (no hay relación de padres), así que `git branch --merged` no la va a listar y tenés que borrarla con `-D`.

## 3. Conflictos

Pasan cuando ambas ramas tocaron las mismas líneas. Git frena y marca el archivo:

```
<<<<<<< HEAD
tu versión (la rama donde estás)
=======
la versión que viene de la otra rama
>>>>>>> feature
```

Pasos:
1. `git status` para ver qué archivos están en conflicto ("both modified").
2. Editá el archivo, dejá el resultado final y borrá los marcadores `<<<<<<<`, `=======`, `>>>>>>>`.
3. `git add archivo`
4. `git merge --continue` (o `git commit`).

Para abortar y volver a como estabas antes del merge:
```bash
git merge --abort
```

### Elegir un lado completo de un archivo

```bash
git checkout --ours   archivo     # quedarte con TU versión (la de HEAD)
git checkout --theirs archivo     # quedarte con la versión de la OTRA rama
git add archivo
```
(En un **rebase**, `ours` y `theirs` se invierten: ver módulo 04.)

### Ver los tres lados del conflicto

Por defecto ves 2 lados. Activá el estilo `diff3` o `zdiff3` para ver también el ancestro común; muchas veces hace obvio cómo resolver:

```bash
git config --global merge.conflictStyle zdiff3
```

### Herramienta visual

```bash
git mergetool                    # abre tu herramienta configurada (vscode, meld, kdiff3...)
git config --global merge.tool vscode
```

### Ver solo lo conflictivo

```bash
git diff --name-only --diff-filter=U     # archivos sin resolver
git log --merge -p archivo               # commits de ambos lados que tocaron ese archivo
```

## 4. Estrategias y opciones de merge

```bash
git merge -X ours feature        # ante conflictos de líneas, gana TU lado (el resto se mergea normal)
git merge -X theirs feature      # ante conflictos de líneas, gana el otro lado
git merge -X ignore-all-space feature
git merge -s ours feature        # ⚠️ estrategia: "registra" el merge pero NO trae ningún cambio de feature
```

Diferencia clave:
- `-X ours` es una **opción** de la estrategia recursiva/ort: mergea todo, y solo en los conflictos elige tu lado.
- `-s ours` es una **estrategia**: ignora por completo el contenido de la otra rama. Sirve para marcar como "ya integrada" una rama cuyos cambios no querés (ej. un hotfix ya aplicado distinto en otro lado).

## 5. Merge sin commitear (revisar antes)

```bash
git merge --no-commit --no-ff feature
git status                       # revisás todo
git restore --staged --worktree archivo   # sacás lo que no querés  (o git checkout HEAD -- archivo)
git commit
```
Esto es la base del **merge selectivo** (ver módulo 05).

## 6. Entender el punto de divergencia

```bash
git merge-base main feature      # ancestro común
git log --oneline main..feature  # qué tiene feature que main no
git log --oneline feature..main  # qué tiene main que feature no
git log --oneline --left-right main...feature   # ambos lados, marcados con < y >
git diff main...feature          # lo que aportó feature desde que divergió
```

## 7. Merge vs Rebase: la idea corta

| | Merge | Rebase |
|---|-------|--------|
| Historial | Conserva la historia real, con bifurcaciones | Lineal, "como si" hubieras empezado después |
| Reescribe commits | No | Sí (hashes nuevos) |
| Seguro en ramas compartidas | Sí | **No** |
| Conflictos | Se resuelven una vez | Pueden repetirse commit por commit |

Detalle completo en el módulo 04.

## 8. Limpiar ramas

```bash
git branch --merged main | grep -v "main" | xargs git branch -d   # borra locales ya mergeadas
git remote prune origin                                           # saca referencias a ramas remotas ya borradas
git fetch --prune                                                 # igual, al traer
```

## Ejercicios

1. Creá `feature`, hacé 2 commits, volvé a `main` y mergeá. ¿Fue fast-forward? Repetilo con `--no-ff` y compará `git log --graph`.
2. Provocá un conflicto: editá la misma línea de un archivo en `main` y en `feature`. Resolvelo a mano.
3. Repetí el conflicto y resolvelo usando `-X theirs` en el merge. Compará el resultado.
4. Hacé un `git merge --squash` y verificá que no hay commit de merge.
5. Activá `merge.conflictStyle zdiff3` y mirá cómo cambian los marcadores.
