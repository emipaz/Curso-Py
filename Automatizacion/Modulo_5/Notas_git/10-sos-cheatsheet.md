# 10 - SOS: "me pasó esto" → qué hago

Guía de rescate. Buscá tu situación y copiá el comando. ⚠️ = leé antes de ejecutar.

## Commits

| Me pasó... | Solución |
|------------|----------|
| Cometí un error en el mensaje del último commit | `git commit --amend -m "Nuevo mensaje"` |
| Me olvidé de agregar un archivo al último commit | `git add archivo && git commit --amend --no-edit` |
| Commiteé en la rama equivocada (sin pushear) | `git branch rama-correcta` → `git reset --hard HEAD~1` ⚠️ → `git switch rama-correcta` |
| Commiteé en `main` en vez de en una rama nueva | `git switch -c mi-rama` (se lleva los commits) → `git switch main` → `git reset --hard origin/main` ⚠️ |
| Quiero deshacer el último commit pero conservar el trabajo | `git reset HEAD~1` (o `--soft` para dejarlo stageado) |
| Quiero juntar mis últimos 4 commits en uno | `git reset --soft HEAD~4 && git commit` (o `rebase -i HEAD~4`) |
| Quiero mover un commit a otra rama | En la rama destino: `git cherry-pick <hash>`; luego quitarlo de la original con `reset` o `rebase -i` |
| Commiteé con el mail/autor equivocado | `git commit --amend --reset-author` |
| Hice un commit enorme y quiero dividirlo | `rebase -i` → `edit` → `git reset HEAD~` → varios `add -p` + commit (módulo 04) |
| Necesito modificar un commit viejo (no el último) | `git commit --fixup <hash>` + `git rebase -i --autosquash <hash>^` |

## Archivos y cambios

| Me pasó... | Solución |
|------------|----------|
| Quiero descartar los cambios de un archivo | `git restore archivo` ⚠️ |
| Quiero sacar un archivo del staging | `git restore --staged archivo` |
| Quiero un archivo de otra rama (solo ese) | `git checkout otra-rama -- archivo` |
| Quiero solo algunos cambios de un archivo de otra rama | `git checkout -p otra-rama -- archivo` |
| Quiero ver un archivo de otra rama sin traerlo | `git show otra-rama:archivo` |
| Quiero recuperar un archivo borrado hace tiempo | `git log --diff-filter=D -- archivo` → `git checkout <hash>^ -- archivo` |
| Quiero volver un archivo a como estaba hace 3 commits | `git checkout HEAD~3 -- archivo` |
| Agregué un archivo a Git que debía ignorar | `git rm --cached archivo` + agregarlo a `.gitignore` |
| Tengo cambios y necesito cambiar de rama urgente | `git stash -u` → cambiás → `git stash pop` |
| Quiero borrar todos los archivos sin trackear | `git clean -n` (mirar) → `git clean -fd` ⚠️ |

## Ramas y merge

| Me pasó... | Solución |
|------------|----------|
| Estoy en medio de un merge y quiero cancelar | `git merge --abort` |
| Estoy en medio de un rebase y quiero cancelar | `git rebase --abort` |
| Estoy en medio de un cherry-pick y quiero cancelar | `git cherry-pick --abort` |
| En un conflicto quiero quedarme con mi versión | merge: `git checkout --ours archivo` / rebase: `git checkout --theirs archivo` (¡invertido!) |
| Mergeé algo y quiero deshacerlo (sin pushear) | `git reset --hard ORIG_HEAD` ⚠️ |
| Mergeé algo y ya lo pusheé a una rama compartida | `git revert -m 1 <hash-del-merge>` |
| Borré una rama por error | `git reflog` → `git branch rama <hash>` |
| Quiero ver qué tiene mi rama que `main` no | `git log main..mi-rama` / `git diff main...mi-rama` |
| Quiero saber si una rama ya está mergeada | `git branch --merged main` |
| Quiero mover mi rama a otra base (feature apilada) | `git rebase --onto nueva-base vieja-base mi-rama` |
| Quiero renombrar una rama (local y remota) | `git branch -m viejo nuevo` → `git push origin -u nuevo` → `git push origin --delete viejo` |

## Remotos

| Me pasó... | Solución |
|------------|----------|
| `push` rechazado (non-fast-forward) | `git pull --rebase` y de nuevo `git push` |
| Reescribí historia en mi rama y necesito pushear | `git push --force-with-lease` |
| Quiero que mi rama local sea idéntica al remoto | `git fetch && git reset --hard origin/mi-rama` ⚠️ |
| Quiero borrar una rama remota | `git push origin --delete rama` |
| Pusheé un secreto | **Rotá la credencial YA**, después `git filter-repo` (módulo 06) |
| Cambió la URL del repo | `git remote set-url origin <nueva-url>` |
| Quiero bajar un PR de GitHub para probarlo | `git fetch origin pull/ID/head:pr-ID && git switch pr-ID` |
| Mi fork quedó desactualizado | `git fetch upstream && git switch main && git merge upstream/main` |

## Desastres

| Me pasó... | Solución |
|------------|----------|
| Hice `reset --hard` y perdí commits | `git reflog` → `git reset --hard <hash-de-antes>` |
| Un rebase salió mal | `git rebase --abort` (si sigue en curso) o `git reflog` → `git reset --hard <antes-del-rebase>` |
| "detached HEAD" y hice commits ahí | `git switch -c rama-nueva` |
| Dropeé un stash sin querer | `git fsck --lost-found` y buscar el commit |
| Nada funciona y está todo roto | Copiá la carpeta como backup, y: `git fetch && git reset --hard origin/main` (en la peor, clonás de nuevo y traés a mano tus archivos) |

## Investigar

| Quiero saber... | Comando |
|-----------------|---------|
| Quién escribió cada línea | `git blame -w -C archivo` |
| Cuándo apareció/desapareció un texto | `git log -S"texto" -p` |
| Cómo evolucionó una función | `git log -L :funcion:archivo` |
| Qué commit introdujo un bug | `git bisect start` + `good`/`bad` (o `bisect run <script>`) |
| Qué archivos cambiaron entre dos ramas | `git diff --name-status rama1 rama2` |
| Dónde estaba HEAD antes | `git reflog` |
| En qué ramas/tags está un commit | `git branch --contains <hash>` / `git tag --contains <hash>` |
| El tamaño de las contribuciones por persona | `git shortlog -sn` |

---

# Cheatsheet de comandos por categoría

## Básicos
```bash
git init | clone <url>
git status -sb
git add -p | add .
git commit -m "msg" | commit --amend
git log --oneline --graph --all
git diff | diff --staged | diff A...B
```

## Ramas
```bash
git switch -c nueva | switch - | branch -d x
git merge x | merge --no-ff x | merge --squash x | merge --abort
git rebase main | rebase -i HEAD~N | rebase --onto N V R | rebase --abort
git cherry-pick <h> | cherry-pick -x <h> | cherry-pick -n <h>
```

## Archivos entre ramas
```bash
git checkout rama -- archivo
git restore --source=rama archivo
git checkout -p rama -- archivo
git show rama:archivo
git diff rama -- archivo | git apply
```

## Deshacer
```bash
git restore archivo | restore --staged archivo
git reset --soft|--mixed|--hard <ref>
git revert <h> | revert -m 1 <merge>
git reflog | reset --hard ORIG_HEAD
git clean -n | clean -fd
```

## Remotos
```bash
git fetch --prune | pull --rebase | push -u origin x
git push --force-with-lease | push origin --delete x
git remote -v | remote add upstream <url>
git tag -a v1.0.0 -m "msg" | push --tags
```

## Herramientas avanzadas
```bash
git stash -u | stash pop | stash push -m "x"
git bisect start/good/bad/run/reset
git worktree add ../dir rama
git blame -L 10,20 -w -C archivo
git log -S"x" | log -G"regex" | log -L :fn:archivo
git grep "x" <ref>
git range-diff base old new
git config --global rerere.enabled true
```

---

## Plan de práctica sugerido (4 semanas)

- **Semana 1**: módulos 01 y 02. Hacé todos los ejercicios y usá Git para algo real (apuntes, un proyecto chico).
- **Semana 2**: módulos 03 y 08. Colaborá en un repo de GitHub (aunque sea con vos mismo desde dos carpetas).
- **Semana 3**: módulos 04, 05 y 06. Practicá rebase interactivo y rescates con reflog hasta que no te den miedo.
- **Semana 4**: módulos 07 y 09. Configurá tus alias, hooks, y probá bisect/worktree en un proyecto real.

La clave: **practicar en un repo de prueba rompiendo cosas a propósito**. Con `reflog` casi nada es irreversible.
