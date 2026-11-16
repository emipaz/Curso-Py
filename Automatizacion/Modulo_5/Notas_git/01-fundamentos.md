# 01 - Fundamentos

## 1. Cómo piensa Git

- **Commit**: foto del proyecto + autor + mensaje + referencia al/los commit(s) padre. Se identifica con un hash SHA-1 (ej. `a1b2c3d`).
- **Rama (branch)**: un puntero con nombre a un commit. Cuando hacés commit, el puntero avanza.
- **HEAD**: puntero a "dónde estás parado" (normalmente apunta a una rama, que apunta a un commit).
- **Tres áreas**:
  1. **Working directory**: tus archivos tal cual los ves.
  2. **Staging area / index**: lo que va a entrar en el próximo commit.
  3. **Repositorio (.git)**: el historial guardado.

## 2. Primera configuración

```bash
git config --global user.name  "Tu Nombre"
git config --global user.email "vos@mail.com"
git config --global init.defaultBranch main
git config --global core.editor "code --wait"   # o nano, vim, etc.
git config --global pull.rebase false            # decidí vos (ver módulo 03)
git config --list --show-origin                  # ver toda la config y de dónde viene
```

Niveles de config: `--system` (toda la máquina), `--global` (tu usuario), `--local` (solo ese repo, es el default).

## 3. Crear o clonar un repo

```bash
git init                         # repo nuevo en la carpeta actual
git clone <url>                  # clonar
git clone <url> carpeta          # clonar en otra carpeta
git clone --depth 1 <url>        # solo el último commit (rápido, para CI o repos enormes)
```

## 4. El ciclo básico

```bash
git status                       # qué cambió
git add archivo.txt              # al staging
git add .                        # todo lo del directorio actual
git add -A                       # todo el repo (incluye borrados)
git commit -m "Mensaje"          # commitear
git commit -am "Mensaje"         # add de archivos YA trackeados + commit (no incluye nuevos)
```

💡 `git status -sb` da una versión corta y con info de la rama.

### Agregar solo parte de un archivo (muy útil)

```bash
git add -p archivo.txt
```
Te muestra cada "hunk" (bloque de cambios) y preguntás: `y` (sí), `n` (no), `s` (dividir el bloque), `e` (editar a mano), `q` (salir). Así hacés commits chicos y limpios aunque hayas tocado mil cosas.

## 5. Ver el historial

```bash
git log                          # completo
git log --oneline                # una línea por commit
git log --oneline --graph --all --decorate   # el gráfico de ramas (guardalo como alias)
git log -n 5                     # últimos 5
git log -p                       # con el diff de cada commit
git log --stat                   # con resumen de archivos tocados
git log --author="Juan"
git log --since="2 weeks ago" --until="yesterday"
git log --grep="bug"             # buscar en mensajes
git log -- ruta/archivo          # historial de un archivo
git log --follow -- archivo      # sigue el archivo aunque lo hayan renombrado
git log main..feature            # commits que están en feature y NO en main
git log --format="%h %an %s"     # formato custom
```

Ver un commit puntual:
```bash
git show <hash>
git show <hash>:ruta/archivo     # contenido de un archivo en ese commit
```

## 6. Ver diferencias

```bash
git diff                         # working dir vs staging (lo NO agregado)
git diff --staged                # staging vs último commit (lo que vas a commitear)
git diff HEAD                    # working dir vs último commit (todo junto)
git diff A B                     # entre dos commits/ramas
git diff A..B                    # igual que lo anterior
git diff A...B                   # cambios de B desde el ancestro común (lo que "aportó" B)
git diff --stat                  # solo resumen
git diff --name-only             # solo nombres de archivos
git diff --word-diff             # diferencia por palabra, no por línea
git diff -- archivo              # solo un archivo
```

💡 `..` vs `...`: con dos puntos comparás las puntas de las ramas; con tres, comparás contra el punto donde divergieron. Para revisar "qué trae esta rama" casi siempre querés tres puntos.

## 7. Revisiones: la sintaxis para nombrar commits

| Notación | Significa |
|----------|-----------|
| `HEAD` | el commit actual |
| `HEAD~1` o `HEAD~` | el padre |
| `HEAD~3` | el abuelo del abuelo (3 hacia atrás) |
| `HEAD^2` | el **segundo padre** (en un merge) |
| `main@{yesterday}` | donde estaba `main` ayer (según reflog) |
| `@{-1}` | la rama en la que estabas antes |
| `a1b2c3d` | hash (alcanzan los primeros 7 caracteres) |
| `v1.0` | un tag |
| `:/texto` | el commit más reciente cuyo mensaje contiene "texto" |

## 8. .gitignore

Archivo en la raíz del repo con patrones de lo que Git debe ignorar:

```gitignore
node_modules/
*.log
.env
dist/
.DS_Store
!importante.log        # excepción: este SÍ se trackea
```

- Si un archivo **ya estaba trackeado**, ignorarlo no alcanza: `git rm --cached archivo` (lo saca del control sin borrarlo del disco).
- Ver por qué se ignora algo: `git check-ignore -v archivo`
- Ignorar cosas solo en tu máquina (sin tocar el repo): `.git/info/exclude`
- Ignore global para todos tus repos: `git config --global core.excludesFile ~/.gitignore_global`

## 9. Mover, renombrar y borrar archivos

```bash
git mv viejo.txt nuevo.txt       # renombrar (Git detecta renombres solo, pero esto deja todo en staging)
git rm archivo.txt               # borrar y stagear
git rm --cached archivo.txt      # dejar de trackear, conservar en disco
```

## 10. Corregir el último commit

```bash
git commit --amend                       # cambiar el mensaje
git add olvidado.txt && git commit --amend --no-edit   # agregar un archivo olvidado al último commit
```
⚠️ `--amend` **reescribe** el commit (cambia su hash). No lo hagas si ya lo pusheaste y otros lo usan.

## 11. Buenos commits

- **Un commit = un cambio lógico.** Si el mensaje necesita un "y", probablemente son dos commits.
- Mensaje: primera línea de ~50 caracteres en imperativo ("Agrega validación de email"), línea en blanco, y después el *por qué* si hace falta.
- Que cada commit compile/pase tests (te salva cuando uses `bisect`, módulo 07).

## Ejercicios

1. Creá un repo, agregá 3 archivos y hacé 3 commits separados.
2. Modificá un archivo en dos lugares distintos y commiteá cada cambio por separado usando `git add -p`.
3. Renombrá un archivo con `git mv` y verificá con `git log --follow`.
4. Creá un `.gitignore`, ignorá `*.log`, y comprobá con `git check-ignore -v`.
5. Probá `git diff`, `git diff --staged` y `git diff HEAD` con cambios en ambas áreas y explicá la diferencia.
