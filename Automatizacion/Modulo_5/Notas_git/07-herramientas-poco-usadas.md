# 07 - Herramientas poco usadas pero súper prácticas

## 1. stash: el cajón temporal

Guarda tus cambios sin commitear para dejar el directorio limpio (ej. tenés que saltar de rama urgente).

```bash
git stash                        # guarda cambios trackeados (working dir + staging)
git stash -u                     # incluye archivos nuevos sin trackear
git stash -a                     # incluye también los ignorados
git stash push -m "descripcion"  # con nombre
git stash push -p                # elegís bloques interactivamente
git stash push -- ruta/archivo   # solo ciertos archivos
git stash list
git stash show -p stash@{1}      # ver el contenido (con diff)
git stash pop                    # aplica el último y lo borra de la lista
git stash apply stash@{2}        # aplica sin borrar
git stash drop stash@{0}
git stash clear                  # borra todo ⚠️
git stash branch nueva-rama      # crea una rama desde donde stasheaste y aplica el stash (evita conflictos)
```

💡 `stash` es en realidad un commit; si lo dropeás por error se puede recuperar con `git fsck --lost-found`.

## 2. bisect: encontrar qué commit rompió algo (búsqueda binaria)

Tenés un bug nuevo y no sabés cuándo apareció. Git encuentra el commit culpable en `log2(N)` pasos.

```bash
git bisect start
git bisect bad                   # el commit actual está roto
git bisect good v1.0.0           # esta versión andaba bien
# Git te deja en un commit intermedio: probás y marcás
git bisect good                  # o
git bisect bad
# ... hasta que dice "X is the first bad commit"
git bisect reset                 # volver a donde estabas
```

### Automatizado (la joya)

```bash
git bisect start HEAD v1.0.0
git bisect run npm test          # o cualquier script: exit 0 = bueno, 1-127 = malo, 125 = saltear
```
Git hace todo solo y te dice el commit exacto. Por eso conviene que cada commit compile y pase los tests.

## 3. worktree: varias ramas abiertas a la vez, sin clonar

Una sola carpeta `.git`, múltiples carpetas de trabajo. Ideal para: revisar un PR sin dejar tu trabajo, hacer un hotfix, comparar versiones, correr tests largos en una rama mientras seguís en otra.

```bash
git worktree add ../hotfix hotfix-123        # carpeta ../hotfix con la rama hotfix-123
git worktree add -b nueva ../exp main        # crea rama nueva desde main en ../exp
git worktree add --detach ../v1 v1.0.0       # un tag, sin rama
git worktree list
git worktree remove ../hotfix
git worktree prune                           # limpia referencias a carpetas borradas a mano
```
⚠️ Una misma rama no puede estar checkeada en dos worktrees a la vez.

## 4. blame: ¿quién escribió esto y por qué?

```bash
git blame archivo                # autor y commit de cada línea
git blame -L 10,30 archivo       # solo líneas 10 a 30
git blame -L :nombreFuncion archivo   # solo una función
git blame -w archivo             # ignora cambios de espacios en blanco
git blame -C -C archivo          # sigue líneas MOVIDAS/COPIADAS entre archivos
git blame <hash>^ -- archivo     # blame como estaba ANTES de ese commit (para escarbar más profundo)
```

### Ignorar commits de formateo masivo

Si alguien pasó un formateador y "es dueño" de todas las líneas:
```bash
echo "<hash-del-commit-de-formato>" >> .git-blame-ignore-revs
git config blame.ignoreRevsFile .git-blame-ignore-revs
```

## 5. log como máquina del tiempo (pickaxe y más)

```bash
git log -S"nombreFuncion"            # commits que AGREGARON o QUITARON esa cadena (pickaxe)
git log -S"texto" -p                 # con el diff
git log -G"regex"                    # commits cuyo diff coincide con esa regex
git log -L 10,25:archivo.js          # historial de ESAS líneas (evolución de un bloque)
git log -L :miFuncion:archivo.js     # historial de una función entera
git log --diff-filter=D --name-only  # qué archivos fueron borrados y en qué commits
git log --diff-filter=A -- archivo   # commit donde se creó
git log -- . ':!tests'               # excluir una carpeta del historial
git log --first-parent main          # solo la línea principal (ver merges como un bloque)
git log --merges / --no-merges
git log --ancestry-path A..B         # solo el camino directo entre A y B
```

`-S` y `-L` son oro puro para "¿cuándo desapareció esta línea?" o "¿cómo llegó este código a ser así?".

## 6. grep: buscar en el código versionado

```bash
git grep "TODO"                      # rápido, solo archivos trackeados
git grep -n "TODO"                   # con números de línea
git grep -c "TODO"                   # conteo por archivo
git grep "funcion" v1.0.0            # buscar en cómo estaba el código en un tag/commit
git grep -e "a" --and -e "b"         # ambas condiciones en la misma línea
```

## 7. rerere: "reuse recorded resolution"

Git **memoriza cómo resolviste un conflicto** y lo reaplica solo si aparece de nuevo. Muy útil cuando rebaseás una rama larga varias veces o mergeás y deshacés.

```bash
git config --global rerere.enabled true
```
Desde ahí, ante un conflicto repetido, Git lo resuelve y te avisa "Resolved ... using previous resolution". Revisás y hacés `add`.

## 8. add -p / commit -v / diff como revisión previa

```bash
git add -p                           # revisar bloque por bloque antes de stagear
git commit -v                        # muestra el diff en el editor del mensaje
git diff --check                     # detecta espacios en blanco sobrantes y marcadores de conflicto olvidados
```

## 9. Referencias útiles

```bash
git switch -                         # volver a la rama anterior
git checkout -                       # idem (clásico)
git log @{-1}                        # log de la rama anterior
git diff main...HEAD                 # lo que aporta mi rama
git show HEAD:archivo                # archivo en el último commit
git rev-parse --short HEAD           # hash corto del commit actual (para scripts)
git rev-parse --abbrev-ref HEAD      # nombre de la rama actual (para scripts)
git rev-parse --show-toplevel        # raíz del repo
```

## 10. Comparar "versiones" de una serie de commits: range-diff

Después de rebasear, ¿qué cambió realmente entre la versión vieja y la nueva de la rama?

```bash
git range-diff main feature@{1} feature      # compara la rama antes y después de reescribirla
git range-diff main old-feature new-feature
```
Muy usado en code review de series de parches.

## 11. sparse-checkout: trabajar solo con parte de un repo gigante

```bash
git clone --filter=blob:none --no-checkout <url> repo
cd repo
git sparse-checkout init --cone
git sparse-checkout set carpetaA carpetaB
git checkout main
```
Solo se materializan en disco esas carpetas (y con partial clone, solo se descargan las necesarias).

## 12. Submodules y subtree

### Submodules (un repo dentro de otro, apuntando a un commit exacto)

```bash
git submodule add <url> libs/mi-lib
git clone --recurse-submodules <url>          # clonar con submódulos
git submodule update --init --recursive       # si ya clonaste sin ellos
git submodule update --remote                 # traer lo último de cada submódulo
git submodule status
```
Trampa clásica: el repo padre guarda **un hash**, no una rama. Si cambiás algo dentro del submódulo, commiteás/pusheás allí **y** commiteás el nuevo puntero en el padre.

### Subtree (copia el código de otro repo dentro del tuyo, sin archivos especiales)

```bash
git subtree add --prefix=libs/mi-lib <url> main --squash
git subtree pull --prefix=libs/mi-lib <url> main --squash
git subtree push --prefix=libs/mi-lib <url> mi-rama
```
Más simple para quienes clonan (no hay que inicializar nada), pero el historial puede ser más pesado de manejar.

## 13. Otros comandos buenos para conocer

```bash
git shortlog -sn                     # ranking de commits por autor
git shortlog -sn --since="1 year ago"
git describe --tags                  # versión legible: v1.2.0-14-gabc123
git ls-files                         # archivos trackeados
git ls-files -o --exclude-standard   # archivos sin trackear (no ignorados)
git ls-tree -r HEAD --name-only      # árbol de archivos en un commit
git cat-file -p <hash>               # inspeccionar cualquier objeto de Git
git count-objects -vH                # tamaño del repo
git gc --aggressive --prune=now      # compactar (rara vez necesario)
git maintenance start                # tareas de mantenimiento automáticas en segundo plano
git notes add -m "nota" <hash>       # anotar un commit SIN reescribirlo
git bundle create repo.bundle --all  # exportar el repo entero a UN archivo (backup / enviar sin red)
git clone repo.bundle mi-repo        # y restaurarlo
git blame --since=3.months archivo
git whatchanged                      # (viejo) log con archivos
git difftool -d rama                 # ver diferencias en tu herramienta gráfica
```

## 14. Detached HEAD: qué es y cómo salir

Pasa cuando hacés checkout de un commit, tag u `origin/rama` (no una rama local). HEAD apunta a un commit directo, no a una rama.

```bash
git switch --detach <hash>           # entrar a propósito para mirar
# si hiciste commits ahí y querés conservarlos:
git switch -c rama-nueva             # los atás a una rama
# si no, simplemente volvés:
git switch main
```
Los commits hechos en detached HEAD y sin rama quedan "huérfanos": se pueden rescatar con `reflog` (módulo 06).

## Ejercicios

1. Con `stash -u` guardá cambios (incluí un archivo nuevo), cambiá de rama, volvé y aplicá.
2. Armá un repo con 20 commits donde en el commit 12 introducís un bug en un script de test. Encontralo con `git bisect run`.
3. Creá un worktree para otra rama y compilá/corré algo ahí mientras seguís trabajando en la tuya.
4. Con `git log -S` encontrá el commit donde apareció/desapareció una palabra concreta.
5. Activá `rerere`, provocá un conflicto, resolvelo, hacé `reset` del merge y volvelo a hacer: ¿se resuelve solo?
6. Probá `git log -L :funcion:archivo` sobre una función que fue modificada varias veces.
