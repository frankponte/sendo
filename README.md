# sendo

Mi alter ego de internet. **Workspace personal**: cada proyecto es un repo
independiente que vive aquí como submódulo git.

Localmente: `C:\Users\frank\sendo\<proyecto>`.

## Proyectos

| Proyecto | Descripción |
|---|---|
| [`personal-pi`](https://github.com/frankponte/personal-pi) | Configuración personal de [pi](https://github.com/badlogic/pi-coding-agent): skills, extensiones y prompts. |
| [`sendo-init`](https://github.com/frankponte/sendo-init) | Repo semilla del ecosistema: infra como código detrás de `frankponte.com` y `elsendo.dev`, CLI, apps y skills de pi. |

## Trabajar con el workspace

Clonar con todos los submódulos:

```bash
git clone --recurse-submodules git@github.com:frankponte/sendo.git
# o, si ya estaba clonado:
git submodule update --init --recursive
```

Agregar un proyecto existente al workspace:

```bash
cd sendo
git submodule add git@github.com:frankponte/<repo>.git <repo>
git commit -m "chore: agrega <repo> al workspace"
git push
```

Actualizar el puntero de un submódulo tras pushear cambios en ese repo:

```bash
cd sendo/<repo> && git pull
cd .. && git add <repo> && git commit -m "chore: actualiza <repo>" && git push
```

Nota: los submódulos apuntan a un commit fijo; dentro de cada proyecto se
trabaja como en cualquier repo normal (branch, commit, push).
