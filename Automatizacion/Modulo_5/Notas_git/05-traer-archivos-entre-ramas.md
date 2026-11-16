# 05 - Traer archivos (o partes) de una rama a otra

Este es uno de los trucos más útiles y menos enseñados: **no necesitás mergear una rama entera** para quedarte con un archivo, una carpeta o hasta unas pocas líneas de otra rama.

## 1. Un archivo desde otra rama (el clásico)

```bash
git checkout otra-rama -- ruta/archivo.txt
```
- Copia el archivo tal como está en la **punta** de `otra-rama` a tu working directory **y también al staging**.
- Reemplaza tu versión local sin preguntar. ⚠️ Si tenías cambios sin commitear en ese archivo, se pierden.
- Después solo hacés `git commit`.

Versión moderna (más explícita):
```bash
git restore --source=otra-rama --staged --worktree ruta/archivo.txt
```
- Sin `--staged`: solo toca el working directory (queda como cambio sin stagear).
- Sin `--worktree`: solo toca el staging.
- Con ambos: equivale al `checkout -- archivo`.

💡 Podés usar cualquier referencia, no solo ramas: un hash, un tag, `HEAD~3`, `origin/main`:
```bash
git checkout origin/main -- config/app.yml
git restore --source=v1.0.0 config/app.yml
git checkout HEAD~2 -- archivo.txt        # volver un archivo a como estaba hace 2 commits
```

## 2. Varios archivos o una carpeta

```bash
git checkout otra-rama -- src/utils/ docs/README.md
git checkout otra-rama -- '*.css'                    # con patrón (comillas para que lo interprete Git)
git restore --source=otra-rama -- src/utils/
```

### ⚠️ Diferencia importante: `checkout --` vs `restore` con carpetas

- `git checkout rama -- carpeta/` **modo overlay**: copia/pisa los archivos que existen en `rama`, pero **NO borra** los archivos que en tu rama existen y en `rama` no.
- `git restore --source=rama carpeta/` **modo no-overlay (por defecto)**: deja la carpeta **idéntica** a la de `rama`, **borrando** los trackeados que no existan allá.

Si querés el comportamiento "espejo" con checkout:
```bash
git rm -r carpeta/
git checkout otra-rama -- carpeta/
```
Y si querés `restore` sin borrar: `git restore --source=rama --overlay carpeta/`.

## 3. Solo ver el contenido (sin tocar nada)

```bash
git show otra-rama:ruta/archivo.txt                    # imprime el contenido
git show otra-rama:ruta/archivo.txt > archivo_otra.txt # lo guarda con otro nombre para comparar
git diff otra-rama -- ruta/archivo.txt                 # diferencias contra tu versión actual
git diff HEAD otra-rama --stat                         # qué archivos difieren entre ramas
git diff --name-status HEAD otra-rama                  # M/A/D por archivo
```

Traerlo con otro nombre sin pisar el tuyo:
```bash
git show otra-rama:src/app.js > src/app.otra.js
```

## 4. Solo UNA PARTE de un archivo (modo interactivo)

```bash
git checkout -p otra-rama -- ruta/archivo.txt
# versión moderna:
git restore -p --source=otra-rama ruta/archivo.txt
```
Git te muestra cada bloque de diferencias y vos elegís: `y` (traer este bloque), `n` (no), `s` (dividir en bloques más chicos), `e` (editar a mano), `q` (salir).

Es la forma más fina de decir "de esa rama quiero solo estos cambios".

## 5. Traer un archivo como estaba en un commit específico

```bash
git log --oneline -- ruta/archivo.txt              # encontrás el commit que te interesa
git checkout <hash> -- ruta/archivo.txt             # estado del archivo EN ese commit
git checkout <hash>^ -- ruta/archivo.txt            # estado ANTES de ese commit (el ^ es "el padre")
```
💡 Para **recuperar un archivo que fue borrado** hace tiempo: buscás el commit que lo borró (`git log --diff-filter=D -- archivo`) y hacés `git checkout <ese-hash>^ -- archivo`.

## 6. Traer los cambios de ciertos commits, pero solo de ciertos archivos

**Opción A: cherry-pick sin commit y filtrar**
```bash
git cherry-pick -n <hash>
git restore --staged .
git add ruta/archivo-que-quiero
git commit -m "..."
git restore .                    # descarta el resto (o git stash para guardarlo)
```

**Opción B: diff como parche, limitado a rutas**
```bash
git diff main..feature -- ruta/archivo.txt | git apply          # aplica solo ese archivo (queda en working dir)
git diff main..feature -- src/ | git apply --3way               # con merge de 3 vías, mejor si hay conflictos
git format-patch -1 <hash> -- ruta/                             # genera .patch de un commit, limitado a una ruta
git apply archivo.patch                                         # aplicar (sin commit)
git am archivo.patch                                            # aplicar y crear el commit con su autor original
```

## 7. Merge selectivo: mergear una rama "menos" algunos archivos

Querés el merge completo, pero **sin** ciertos archivos (por ejemplo, la config de producción):

```bash
git merge --no-commit --no-ff otra-rama
git restore --source=HEAD --staged --worktree config/prod.yml     # o: git checkout HEAD -- config/prod.yml
git commit -m "Merge de otra-rama sin config de prod"
```
Para archivos **nuevos** que el merge agregó y no querés: `git rm --cached archivo && rm archivo` (o `git restore --staged archivo` + borrarlo).

⚠️ Cuidado: en el futuro Git considera que esa rama ya fue mergeada entera. Si más adelante querés ese archivo, tenés que traerlo a mano.

## 8. Mantener siempre tu versión de ciertos archivos al mergear

Con `.gitattributes` + un merge driver `ours`, Git nunca pisa ese archivo en merges:

```bash
# .gitattributes
config/prod.yml merge=ours
```
```bash
git config merge.ours.driver true
```
Solo actúa cuando ambas ramas modificaron el archivo (si solo cambió en la otra, se lo lleva igual). Es una herramienta fina; probala antes de depender de ella.

## 9. Mergear un único archivo con tu versión (merge a mano)

Con tres versiones (tuya, ancestro común, la de la otra rama):

```bash
git merge-file -p actual.txt base.txt otra.txt > resultado.txt
```
Útil para scripts. Para el caso normal en un repo, lo más práctico es el punto 4 (`checkout -p`).

## 10. Ver otra rama en otra carpeta sin cambiar la tuya: `worktree`

Si necesitás varios archivos de otra rama, compararlos o probar código sin tocar tu trabajo en curso:

```bash
git worktree add ../mi-proyecto-hotfix hotfix-123    # crea una carpeta con esa rama checkeada
# ... copiás lo que quieras, probás, etc.
git worktree remove ../mi-proyecto-hotfix
```
Detalle en el módulo 07.

## 11. Exportar el contenido de una rama sin `.git`

```bash
git archive otra-rama -o release.zip                  # zip de toda la rama
git archive otra-rama src/ | tar -x -C /tmp/destino   # solo la carpeta src, extraída en otro lado
```

## 12. Resumen: ¿qué comando uso?

| Quiero... | Comando |
|-----------|---------|
| Un archivo de otra rama, pisando el mío | `git checkout rama -- archivo` |
| Lo mismo, sin tocar el staging | `git restore --source=rama archivo` |
| Una carpeta idéntica a la de otra rama (borra lo que sobra) | `git restore --source=rama carpeta/` |
| Una carpeta sumando archivos (sin borrar) | `git checkout rama -- carpeta/` |
| Solo algunos cambios de un archivo | `git checkout -p rama -- archivo` |
| Ver el archivo de otra rama sin traerlo | `git show rama:archivo` |
| Guardarlo con otro nombre | `git show rama:archivo > otro.txt` |
| El archivo como estaba antes de cierto commit | `git checkout <hash>^ -- archivo` |
| Merge completo menos un archivo | `merge --no-commit` + `checkout HEAD -- archivo` |
| Un commit entero | `git cherry-pick <hash>` |
| Un commit pero solo un archivo | `cherry-pick -n` + staging selectivo |

## Ejercicios

1. Creá `feature` con 3 archivos modificados. Desde `main`, traé **solo uno** con `checkout feature -- archivo`.
2. Modificá un archivo en dos lugares en `feature`. Desde `main`, traé **solo uno de los dos cambios** con `checkout -p`.
3. Borrá un archivo, commiteá, y recuperalo con `checkout <hash>^ -- archivo`.
4. Hacé un merge `--no-commit` de `feature` y excluí un archivo antes de commitear.
5. Probá la diferencia entre `git checkout rama -- carpeta/` y `git restore --source=rama carpeta/` cuando en tu rama hay un archivo extra en esa carpeta.
