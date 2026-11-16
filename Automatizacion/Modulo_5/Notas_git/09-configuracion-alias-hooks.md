# 09 - Configuración, alias, hooks y extras

## 1. Dónde vive la configuración

| Nivel | Archivo | Comando |
|-------|---------|---------|
| Sistema | `/etc/gitconfig` | `git config --system` |
| Usuario | `~/.gitconfig` | `git config --global` |
| Repo | `.git/config` | `git config --local` (default) |

El más específico gana. Para ver el valor efectivo y de dónde sale:
```bash
git config --show-origin --get user.email
```
Editar directo: `git config --global --edit`.

## 2. Config recomendada (copiar y pegar)

```bash
git config --global init.defaultBranch main
git config --global pull.rebase true               # o false/ff-only: elegí una política
git config --global push.autoSetupRemote true      # push de rama nueva sin -u
git config --global fetch.prune true               # limpia ramas remotas borradas al hacer fetch
git config --global rebase.autosquash true         # autosquash de commits fixup! por defecto
git config --global rebase.autoStash true          # stash automático al rebasear
git config --global merge.conflictStyle zdiff3     # conflictos con contexto del ancestro
git config --global rerere.enabled true            # recordar resoluciones de conflictos
git config --global diff.algorithm histogram       # diffs más legibles
git config --global help.autocorrect prompt        # sugiere corregir comandos mal tipeados
git config --global core.autocrlf input            # Linux/Mac: normaliza fin de línea al commitear
# Windows: git config --global core.autocrlf true
git config --global branch.sort -committerdate     # `git branch` ordena por actividad reciente
git config --global column.ui auto                 # listados en columnas
git config --global commit.verbose true            # muestra el diff en el editor al commitear
```

## 3. Alias: tus atajos

```bash
git config --global alias.st "status -sb"
git config --global alias.co "checkout"
git config --global alias.sw "switch"
git config --global alias.br "branch -vv"
git config --global alias.ci "commit"
git config --global alias.unstage "restore --staged"
git config --global alias.last "log -1 HEAD --stat"
git config --global alias.lg "log --oneline --graph --all --decorate"
git config --global alias.amend "commit --amend --no-edit"
git config --global alias.fixup "commit --fixup"
git config --global alias.undo "reset --soft HEAD~1"
git config --global alias.wip "!git add -A && git commit -m 'WIP'"
git config --global alias.pushf "push --force-with-lease"
git config --global alias.branches "branch -a --sort=-committerdate"
git config --global alias.contributors "shortlog -sn"
git config --global alias.cleanup "!git branch --merged | grep -vE '^\*|main|master|develop' | xargs -r git branch -d"
```

Un alias que empieza con `!` ejecuta un comando de shell, así que podés encadenar lo que quieras.

Después: `git lg`, `git st`, `git undo`, etc.

## 4. Configuración condicional por carpeta (trabajo vs personal)

Si usás distintos mails/claves según el proyecto:

```ini
# ~/.gitconfig
[user]
    name = Tu Nombre
    email = personal@mail.com

[includeIf "gitdir:~/trabajo/"]
    path = ~/.gitconfig-trabajo
```
```ini
# ~/.gitconfig-trabajo
[user]
    email = vos@empresa.com
```
Todo repo dentro de `~/trabajo/` usará el mail laboral automáticamente.

## 5. SSH: múltiples cuentas

```
# ~/.ssh/config
Host github-personal
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_personal

Host github-trabajo
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_trabajo
```
Y clonás con `git clone git@github-trabajo:empresa/repo.git`.

## 6. Hooks: scripts automáticos

Viven en `.git/hooks/` (no se versionan). Archivos ejecutables con el nombre del evento, sin extensión.

| Hook | Cuándo corre | Uso típico |
|------|--------------|------------|
| `pre-commit` | antes de crear el commit | lint, formateo, tests rápidos, detectar secretos |
| `commit-msg` | tras escribir el mensaje | validar Conventional Commits |
| `pre-push` | antes de pushear | correr tests completos |
| `post-merge` / `post-checkout` | tras merge/switch | reinstalar dependencias si cambió el lockfile |
| `prepare-commit-msg` | antes del editor | prellenar el mensaje con el ticket de la rama |

Ejemplo `pre-commit` mínimo:
```bash
#!/bin/sh
npm run lint || exit 1
```
```bash
chmod +x .git/hooks/pre-commit
```

Saltearlos puntualmente: `git commit --no-verify` (usar con criterio).

### Compartir hooks con el equipo

Como `.git/hooks` no se versiona, hay dos caminos:
```bash
mkdir .githooks                      # los guardás en el repo
git config core.hooksPath .githooks  # cada persona lo ejecuta una vez
```
O usar herramientas como **husky** (Node), **pre-commit** (Python) o **lefthook**.

## 7. .gitattributes

Archivo versionado que define comportamiento por tipo de archivo:

```gitattributes
* text=auto                    # normaliza fin de línea automáticamente
*.sh text eol=lf               # siempre LF en scripts shell
*.bat text eol=crlf
*.png binary
*.lock merge=ours              # (con merge driver configurado, ver módulo 05)
*.psd filter=lfs diff=lfs merge=lfs -text     # Git LFS
package-lock.json -diff        # no mostrar diffs enormes de este archivo
```

## 8. Git LFS (archivos grandes)

```bash
git lfs install
git lfs track "*.psd" "*.zip"
git add .gitattributes
git lfs ls-files
```
Guarda punteros en el repo y los binarios en un servidor aparte. Útil para assets de diseño, datasets, binarios.

## 9. Firmar commits

Para demostrar autoría (el "Verified" de GitHub).

**Con SSH (lo más simple hoy):**
```bash
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519.pub
git config --global commit.gpgsign true
git config --global tag.gpgsign true
```
Y registrás la misma clave pública en GitHub como "Signing Key".

**Con GPG:** `gpg --full-generate-key`, `git config --global user.signingkey <ID>`, `commit.gpgsign true`.

Verificar: `git log --show-signature`.

## 10. Variables de entorno y trucos de shell

```bash
GIT_TRACE=1 git push                 # ver qué hace Git internamente (depurar)
GIT_SSH_COMMAND="ssh -i ~/.ssh/otra_clave" git clone git@...   # usar una clave específica solo esta vez
git -c user.email=otro@mail.com commit -m "x"                  # config temporal para un comando
git -C /ruta/al/repo status                                    # correr git en otro directorio
```

## 11. Autocompletado y prompt

- Bash/Zsh: instalá `git-completion` y `git-prompt` (vienen con Git) para tener tab-completion de ramas y el nombre de la rama en el prompt.
- Alternativas: Oh My Zsh, Starship, Powerline.

## 12. Herramientas visuales (opcionales pero útiles)

- Terminal: `lazygit`, `tig`, `gitui`.
- GUI: GitKraken, Sourcetree, Fork, GitHub Desktop.
- Integradas: VS Code (GitLens), JetBrains.
- CLI de plataformas: `gh` (GitHub), `glab` (GitLab): crear PRs desde la terminal (`gh pr create`, `gh pr checkout 123`).

## Ejercicios

1. Aplicá la config recomendada y creá al menos 5 alias propios.
2. Armá un hook `pre-commit` que rechace commits que contengan la cadena `console.log` o `TODO_REMOVE`.
3. Armá un hook `commit-msg` que exija prefijo `feat|fix|docs|chore|refactor|test`.
4. Configurá `includeIf` para que dos carpetas usen distinto email.
5. Configurá la firma de commits con SSH y verificala con `git log --show-signature`.
