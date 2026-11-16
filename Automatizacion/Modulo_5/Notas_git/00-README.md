# Curso de Git: de cero a avanzado

Curso práctico para aprender Git de verdad: desde `git init` hasta los trucos que casi nadie explica (cherry-pick, rebase interactivo, traer archivos sueltos entre ramas, bisect, worktree, reflog, rerere y más).

## Índice

| # | Módulo | Qué vas a aprender |
|---|--------|--------------------|
| 01 | [Fundamentos](01-fundamentos.md) | Cómo piensa Git, las 3 áreas, commits, log, diff, .gitignore |
| 02 | [Ramas y merge](02-ramas-y-merge.md) | Branches, fast-forward, conflictos, squash merge, estrategias |
| 03 | [Remotos y colaboración](03-remotos-y-colaboracion.md) | fetch vs pull, push, force-with-lease, tags, forks |
| 04 | [Rebase y cherry-pick](04-rebase-y-cherry-pick.md) | Rebase, rebase interactivo, `--onto`, cherry-pick, autosquash |
| 05 | [Traer archivos entre ramas](05-traer-archivos-entre-ramas.md) | `checkout rama -- archivo`, `restore --source`, parches, merge selectivo |
| 06 | [Deshacer cosas](06-deshacer-cosas.md) | reset, revert, reflog, recuperar commits y ramas borradas |
| 07 | [Herramientas poco usadas](07-herramientas-poco-usadas.md) | stash, bisect, worktree, blame, log -S/-L, rerere, sparse-checkout |
| 08 | [Flujos de trabajo](08-flujos-de-trabajo.md) | Git Flow, GitHub Flow, trunk-based, convenciones, PRs |
| 09 | [Configuración, alias y hooks](09-configuracion-alias-hooks.md) | .gitconfig, alias, hooks, .gitattributes, firmas, SSH |
| 10 | [SOS: "me pasó esto"](10-sos-cheatsheet.md) | Situaciones reales → comando exacto |

## Cómo usar este curso

1. Seguí el orden la primera vez. Cada módulo asume el anterior.
2. **Practicá en un repo de prueba**. Cada módulo tiene ejercicios. Creá uno así:
   ```bash
   mkdir git-lab && cd git-lab && git init
   ```
3. Cuando algo salga mal, no entres en pánico: el módulo 06 y el 10 existen para eso. Casi todo en Git se puede recuperar si hiciste commit.
4. Los comandos modernos (`git switch`, `git restore`) se muestran junto a su equivalente clásico (`git checkout`), porque vas a ver ambos en la vida real.

## Requisitos

- Git 2.23 o superior (`git --version`). Para `--update-refs` en rebase, 2.38+.
- Una terminal. Todo el curso es por línea de comandos.

## Convenciones

- `<algo>` = reemplazalo por tu valor.
- `[algo]` = opcional.
- 💡 = truco práctico. ⚠️ = cuidado, puede perder trabajo.

## Mapa mental de 30 segundos

```
 Working directory  --git add-->  Staging area (index)  --git commit-->  Repositorio local  --git push-->  Remoto
 (tus archivos)    <--restore--   (lo que va al próximo                  (historial)        <--fetch/pull--
                                   commit)
```

Un commit es una **foto completa** del proyecto (no un diff), con un padre (o dos, si es merge). Una rama es **solo un puntero** móvil a un commit. Si entendés estas dos frases, entendés Git.
