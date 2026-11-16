# 03 - Remotos y colaboración

## 1. Qué es un remoto

Un remoto es otra copia del repo (GitHub, GitLab, Bitbucket, un servidor propio). El nombre por convención es `origin`.

```bash
git remote -v                            # ver remotos
git remote add origin <url>              # agregar
git remote add upstream <url-del-original>   # típico en forks
git remote set-url origin <nueva-url>    # cambiar URL
git remote rename origin github
git remote remove upstream
git remote show origin                   # info detallada (ramas, tracking, qué haría un push/pull)
```

## 2. Ramas remotas y tracking

Cuando hacés fetch, Git guarda copias de solo lectura de las ramas remotas como `origin/main`, `origin/feature`. Son tu "última foto conocida" del remoto.

```bash
git branch -r                            # ver ramas remotas
git switch feature                       # si existe origin/feature, crea la local y la vincula
git switch -c feature --track origin/feature   # explícito
git branch -u origin/feature             # vincular la rama actual con una remota (upstream)
git branch -vv                           # ver a qué upstream apunta cada rama y cuánto adelantada/atrasada está
```

## 3. fetch vs pull

- `git fetch`: **baja** novedades del remoto y actualiza `origin/*`. **No toca tu rama ni tus archivos.** Es 100% seguro.
- `git pull`: es `fetch` + integrar (merge o rebase) en tu rama actual.

```bash
git fetch                        # trae de origin
git fetch --all                  # trae de todos los remotos
git fetch --prune                # además limpia referencias a ramas borradas en el remoto
git log HEAD..origin/main        # qué hay nuevo en el remoto que yo no tengo
git diff HEAD...origin/main      # y qué cambios implica

git pull                         # fetch + merge
git pull --rebase                # fetch + rebase (historial lineal, sin merges "basura")
git pull --ff-only               # solo si se puede fast-forward; si no, falla (seguro)
```

💡 Hábito recomendado: `git fetch` primero, mirás qué viene, y recién después integrás. Para que `pull` sea siempre rebase:
```bash
git config --global pull.rebase true
```

## 4. push

```bash
git push                         # sube la rama actual (si tiene upstream)
git push -u origin mi-rama       # primera vez: sube y vincula el upstream
git push origin mi-rama
git push origin local:remota     # subir la rama local con otro nombre en el remoto
git push origin --delete mi-rama # borrar rama remota
git push origin :mi-rama         # equivalente al anterior (sintaxis vieja)
git push --tags                  # subir tags
git push origin v1.2.0           # subir un tag puntual
```

Para que `git push` en una rama nueva funcione sin `-u`:
```bash
git config --global push.autoSetupRemote true
```

### Rechazo por "non-fast-forward"

El remoto tiene commits que vos no tenés. Solución normal: `git pull --rebase` (o merge) y volver a pushear. **No** fuerces.

### Force push: la forma segura

Después de un rebase o amend sobre una rama que ya pusheaste, necesitás forzar. Nunca uses `--force` a secas:

```bash
git push --force-with-lease
```
`--force-with-lease` falla si alguien subió algo que vos no viste todavía, así no pisás trabajo ajeno. Aún más estricto: `--force-with-lease --force-if-includes`.

⚠️ Regla de oro: **no reescribas historia de ramas que otros usan** (main, develop, ramas compartidas). En tu rama personal de feature, sí podés.

## 5. Tags

Marcas permanentes sobre un commit (versiones).

```bash
git tag                          # listar
git tag v1.0.0                   # liviano
git tag -a v1.0.0 -m "Release 1.0.0"   # anotado (guarda autor, fecha, mensaje) - recomendado para releases
git tag -a v0.9.0 <hash>         # taguear un commit viejo
git show v1.0.0
git push origin v1.0.0
git tag -d v1.0.0                # borrar local
git push origin --delete v1.0.0  # borrar remoto
git describe --tags              # "v1.0.0-5-gabc123": 5 commits después del último tag
git switch --detach v1.0.0       # mirar el repo en esa versión (detached HEAD)
```

## 6. Trabajar con forks (open source)

```bash
git clone <tu-fork>
git remote add upstream <repo-original>
git fetch upstream
git switch main
git merge upstream/main          # o: git rebase upstream/main
git push origin main             # actualizás tu fork
```
Y para contribuir: creás una rama desde `main` actualizado, pusheás a `origin`, abrís el Pull Request hacia `upstream`.

## 7. Pull Request / Merge Request

No es de Git sino de la plataforma, pero conviene saber:
- Ramas chicas y de vida corta, PRs que se puedan revisar en minutos.
- Antes de abrir el PR: `git fetch && git rebase origin/main` (si tu equipo usa rebase) y revisá `git diff origin/main...HEAD`.
- Tipos de merge en el botón de GitHub/GitLab: **Merge commit**, **Squash and merge**, **Rebase and merge**. Acordalo con tu equipo porque cambia cómo luce la historia.
- Bajarte un PR ajeno para probarlo en GitHub:
  ```bash
  git fetch origin pull/123/head:pr-123
  git switch pr-123
  ```

## 8. Credenciales y SSH

- Con HTTPS, usá un credential helper para no tipear siempre: `git config --global credential.helper store` (texto plano) o el helper del sistema (`manager`, `osxkeychain`, `libsecret`).
- Con SSH: `ssh-keygen -t ed25519 -C "vos@mail.com"`, agregás la clave pública (`~/.ssh/id_ed25519.pub`) a GitHub/GitLab y usás URLs `git@github.com:usuario/repo.git`.
- Probar: `ssh -T git@github.com`

## 9. Clones livianos para repos enormes

```bash
git clone --depth 1 <url>                # sin historial
git clone --filter=blob:none <url>       # partial clone: baja los archivos solo cuando los necesitás
git fetch --unshallow                    # completar un clone superficial
```

## Ejercicios

1. Creá un repo en GitHub, clonalo, hacé commits y pusheá con `-u`.
2. Clonalo en otra carpeta (simulando a otra persona), hacé un commit allá y pusheá. Volvé a la primera y probá `fetch`, `git log HEAD..origin/main` y después `pull --ff-only`.
3. Provocá un rechazo non-fast-forward y resolvelo con `pull --rebase`.
4. Creá un tag anotado `v0.1.0`, pushealo, borralo local y remoto.
5. Hacé un `amend` de un commit ya pusheado en una rama tuya y subilo con `--force-with-lease`.
