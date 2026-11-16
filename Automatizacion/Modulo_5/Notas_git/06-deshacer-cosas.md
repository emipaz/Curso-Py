# 06 - Deshacer cosas (y recuperar lo "perdido")

Regla de supervivencia: **si lo commiteaste, casi seguro se puede recuperar.** Lo que no se commitea (cambios en el working dir sin stagear) es lo único realmente en riesgo.

## 1. Mapa rápido: ¿qué quiero deshacer?

| Situación | Comando |
|-----------|---------|
| Descartar cambios sin stagear en un archivo | `git restore archivo` |
| Sacar un archivo del staging (conservar cambios) | `git restore --staged archivo` |
| Cambiar el mensaje del último commit | `git commit --amend` |
| Deshacer el último commit, conservar cambios stageados | `git reset --soft HEAD~1` |
| Deshacer el último commit, conservar cambios sin stagear | `git reset HEAD~1` |
| Deshacer el último commit y **borrar** los cambios | `git reset --hard HEAD~1` ⚠️ |
| Deshacer un commit ya pusheado (sin reescribir historia) | `git revert <hash>` |
| Volver a un estado anterior "perdido" | `git reflog` |

## 2. restore: deshacer cambios en archivos

```bash
git restore archivo                  # descarta cambios del working dir (vuelve a como está en el staging/HEAD) ⚠️ irreversible
git restore .                        # todo ⚠️
git restore --staged archivo         # unstage (los cambios quedan en tu archivo)
git restore -p archivo               # descartar solo algunos bloques
git restore --source=HEAD~2 archivo  # llevar el archivo a como estaba 2 commits atrás
```
(Clásico: `git checkout -- archivo` y `git reset HEAD archivo`.)

## 3. reset: mover la rama hacia atrás

`reset` mueve el puntero de la rama actual a otro commit. Los tres modos definen qué pasa con el staging y el working dir:

| Modo | Mueve la rama | Staging | Working dir |
|------|:---:|:---:|:---:|
| `--soft` | ✔ | se conserva (con los cambios del commit deshecho) | se conserva |
| `--mixed` (default) | ✔ | se limpia | se conserva |
| `--hard` | ✔ | se limpia | **se pisa** ⚠️ |

```bash
git reset --soft HEAD~3      # junta los últimos 3 commits "en staging" → ideal para re-commitear como uno solo (squash casero)
git reset HEAD~1             # deshace el commit, dejás los cambios para revisar
git reset --hard origin/main # tu rama queda IDÉNTICA al remoto (descarta commits locales y cambios) ⚠️
git reset --keep HEAD~1      # como --hard pero se aborta si pisaría cambios locales sin commitear (más seguro)
```

💡 **Squash casero de los últimos N commits**:
```bash
git reset --soft HEAD~N
git commit -m "Un solo commit"
```

⚠️ `reset` en commits ya pusheados reescribe historia: usalo solo en ramas propias (y luego `push --force-with-lease`), o preferí `revert`.

## 4. revert: deshacer sin reescribir historia

Crea un commit **nuevo** que invierte los cambios de otro. Es la forma segura para ramas compartidas (main).

```bash
git revert <hash>                # revierte ese commit
git revert HEAD                  # revierte el último
git revert A..B                  # revierte un rango (crea un revert por commit)
git revert -n A..B               # --no-commit: junta todo en staging y hacés un solo commit
git revert -m 1 <hash-de-merge>  # revertir un MERGE: -m 1 = "quedate con el lado del primer padre" (normalmente main)
```

### Revertir un merge y volver a mergear después (trampa clásica)

Si revertís un merge y más adelante querés volver a traer esa rama, Git cree que ya está integrada y **no trae nada**. Solución: primero revertí el revert:
```bash
git revert <hash-del-revert>     # re-aplica los cambios
```
y después mergeás la rama con los commits nuevos.

## 5. reflog: la red de seguridad

Git registra cada movimiento de `HEAD` y de las ramas (por ~90 días por defecto) **solo en tu máquina**.

```bash
git reflog                       # historial de dónde estuvo HEAD
git reflog show main             # de una rama puntual
```
Salida típica:
```
a1b2c3d HEAD@{0}: reset: moving to HEAD~3
f4e5d6c HEAD@{1}: commit: Agrega feature importante
...
```

### Recuperar después de un `reset --hard` desastroso

```bash
git reflog                        # buscás el hash de antes del reset (HEAD@{1}, por ejemplo)
git reset --hard HEAD@{1}         # o: git reset --hard f4e5d6c
```

### Recuperar una rama borrada

```bash
git reflog                        # buscás el último commit de esa rama
git branch rama-recuperada <hash>
```

### Recuperar después de un rebase que salió mal

```bash
git reflog                        # buscás la línea "rebase (start)" y tomás el commit anterior
git reset --hard <ese-hash>
```
💡 Más fácil: Git guarda `ORIG_HEAD` antes de operaciones peligrosas (merge, rebase, reset). `git reset --hard ORIG_HEAD` vuelve a antes inmediatamente.

### Commits "huérfanos" (sin ninguna rama que los apunte)

```bash
git fsck --lost-found            # los lista; sirve cuando ni el reflog los tiene (ej. un `git stash drop` accidental)
git fsck --unreachable | grep commit
```

## 6. Cambios sin commitear que se perdieron

- Si habías hecho `git add` en algún momento, el contenido quedó guardado como objeto: `git fsck --lost-found` puede encontrarlo (blobs).
- Si nunca hiciste `add`/commit/stash, Git no puede ayudarte. Revisá el historial local de tu editor (VS Code: "Local History", JetBrains: "Local History").
- Moraleja: **commiteá seguido** (podés limpiar después con rebase interactivo), o usá `git stash`.

## 7. Limpiar archivos sin trackear

```bash
git clean -n                     # DRY RUN: muestra qué borraría (siempre empezá por acá)
git clean -f                     # borra archivos sin trackear ⚠️
git clean -fd                    # + carpetas
git clean -fdx                   # + los ignorados por .gitignore (build, node_modules) ⚠️⚠️
git clean -fdi                   # modo interactivo
```

## 8. Corregir el autor o email de commits

```bash
git commit --amend --reset-author                                # último commit
git rebase -i HEAD~5 --exec 'git commit --amend --reset-author --no-edit'   # varios
```

## 9. Sacar un archivo/secreto de TODO el historial

Si subiste una contraseña o un archivo enorme por error:

1. **Primero rotá la credencial** (asumí que ya está comprometida).
2. Limpiá el historial con `git filter-repo` (herramienta recomendada, se instala aparte):
   ```bash
   git filter-repo --path secretos.env --invert-paths
   ```
3. Forzá el push de todas las ramas y avisá al equipo que re-clone (reescribe todo el historial).

(El viejo `git filter-branch` y BFG hacen lo mismo pero están desaconsejados / son menos flexibles.)

## 10. Deshacer un push

- Rama personal: reseteá local y `git push --force-with-lease`.
- Rama compartida: **`git revert`** y push normal. No fuerces.

## Ejercicios

1. Hacé 3 commits, deshacelos con `reset --soft HEAD~3` y re-commitealos como uno.
2. Hacé `reset --hard HEAD~2` a propósito, y recuperá todo con `reflog`.
3. Borrá una rama con commits sin mergear (`branch -D`) y recuperala.
4. Hacé un merge, revertilo con `revert -m 1`, y después intentá re-mergear la misma rama. Observá qué pasa y arreglalo.
5. Practicá `git clean -n` y comparalo con `-fd`.
