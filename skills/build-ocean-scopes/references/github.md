# GitHub: repositorios, llaves y publicación

## Dos ramas, dos vidas

- `main`: código, documentación y pruebas, con historia normal.
- `gh-pages`: solo lo que se sirve, siempre un único commit huérfano que se reemplaza. Lo escribe un programa.

Un repositorio por plataforma, separado del portafolio. Así una publicación automática nunca puede romper el sitio personal.

## Llaves de despliegue

Una llave de despliegue (*deploy key*) es un par: la parte **privada** se queda en el servidor y la **pública** se pega en GitHub. [Da acceso a un solo repositorio](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys), por eso es preferible a un token personal, que abre toda la cuenta. GitHub no permite repetir la misma llave en dos repositorios: genera una por cada uno.

**1. En el servidor, crear el par.** Sin frase de paso, porque la usa cron:

```bash
ssh-keygen -t ed25519 -N '' -C 'mi-scope' -f ~/.ssh/mi_scope
chmod 600 ~/.ssh/mi_scope
cat ~/.ssh/mi_scope.pub        # solo el archivo .pub se puede mostrar
```

El comentario (`-C`) queda a la vista en GitHub: usa el nombre del proyecto, no el del servidor ni el de la persona.

**2. La persona, en GitHub.** Dale estos pasos tal cual:

1. Entra en `https://github.com/USUARIO/REPOSITORIO/settings/keys/new`.
2. En *Title* escribe el nombre del proyecto. En *Key* pega la línea completa que empieza con `ssh-ed25519`.
3. Marca **Allow write access** y pulsa **Add key**.

**3. En el servidor, fijar la identidad de GitHub.** Se obtiene por HTTPS desde su API y se guarda en el repositorio, porque es pública:

```bash
python3 -c "import json,urllib.request as u; print('\n'.join('github.com '+k for k in json.load(u.urlopen('https://api.github.com/meta'))['ssh_keys']))" > pipeline/github_host
```

**4. Probar.** Debe saludar con el nombre del repositorio, no con el de la persona:

```bash
ssh -i ~/.ssh/mi_scope -o IdentitiesOnly=yes -o UserKnownHostsFile=pipeline/github_host -o UpdateHostKeys=no -T git@github.com
```

`IdentitiesOnly` evita que SSH ofrezca otra llave. `UpdateHostKeys=no` y `CheckHostIP=no` evitan que SSH modifique el archivo versionado. Deja la configuración solo en ese repositorio:

```bash
git config core.sshCommand "ssh -i ~/.ssh/mi_scope -o IdentitiesOnly=yes -o UserKnownHostsFile=$PWD/pipeline/github_host -o CheckHostIP=no -o UpdateHostKeys=no"
```

### Llave temporal para un sitio ajeno

Para agregar una entrada al portafolio, crea otra llave con un nombre que diga que es temporal. Haz el cambio, compruébalo en público, borra tu mitad del servidor y pide a la persona que la quite en *Settings → Deploy keys*. Antes de decir «ya puedes borrarla», comprueba que ningún programa la usa y nombra las llaves que **no** debe tocar.

| Llave | Vida | Qué pasa si se borra |
| --- | --- | --- |
| La de cada plataforma | Mientras publique | Los datos dejan de actualizarse |
| La temporal del portafolio | Horas | Nada, si el cambio ya está publicado |
| La que use otro equipo o agente | La decide su dueño | Ese equipo deja de publicar |

## Identidad de los commits

- Correo `ID+USUARIO@users.noreply.github.com`, configurado en cada repositorio y también en el script que publica. El correo real queda en la historia para siempre.
- El commit lleva la identidad que la persona eligió. No agregues firmas de herramientas ni coautorías que no haya pedido.
- Mensajes que digan qué cambió, en el idioma del proyecto.
- Antes del primer `push` revisa la historia completa con `scripts/check_release.py . --history`. Sacar algo después exige reescribirla, y las copias ya hechas quedan.

## Publicar

Sube `main` antes que `gh-pages`: la primera rama que llega queda como principal, y los trabajos programados solo corren desde ella.

`assets/templates/pipeline/publicar.sh` hace el recorrido completo:

1. Toma un candado: una publicación a la vez.
2. Arma la carpeta nueva con la app y solo los archivos que nombra el manifiesto, más los del anterior.
3. Revisa tipos de archivo, secretos, palabras reservadas y tamaño. Si algo no corresponde, no publica.
4. Crea un commit huérfano y lo empuja a `gh-pages`, con reintentos.
5. Espera a que la web pública muestre exactamente esa página y ese manifiesto. Solo entonces anota el éxito.

La primera vez la persona activa *Settings → Pages → Deploy from a branch → `gh-pages` / root*. El archivo `.nojekyll` evita que GitHub ignore carpetas que empiezan con guion bajo. Los archivos se sirven con un caché de 10 minutos: la comprobación agrega un parámetro al azar.

El empuje forzado se usa solo en `gh-pages`, y nunca en `main` ni en un repositorio ajeno.

## Integrarse a un portafolio existente

1. Clona y lee cómo se genera: a mano, con un generador o desde otra carpeta que lo reemplaza entero. Busca un archivo de instrucciones.
2. Usa las clases y la sección que ya existen. Agrega pocas líneas y una imagen.
3. Calcula la huella de todas las páginas públicas antes y después. Solo puede cambiar la que tocaste.
4. Haz clic en la entrada desde la página pública, en computadora y teléfono.
5. Si el sitio se genera desde otra fuente, el cambio se perderá en la próxima publicación. Entrega a la persona un mensaje completo para quien lo mantiene, con `assets/templates/docs/MENSAJE-PORTAFOLIO.md`: commit, archivos, bloque exacto, comprobaciones y reglas. Verifica cada dato contra `main` el mismo día. Quien lo recibe no conoce la conversación.

## Cambiar el nombre

1. La persona cambia el nombre del repositorio en *Settings*.
2. Actualiza remoto, script de publicación, direcciones absolutas, textos, imagen para compartir, control externo y README.
3. Publica y comprueba la dirección nueva. La web de Pages no redirige desde la anterior.
4. Corrige la entrada del portafolio y envía un mensaje nuevo que reemplace al viejo.
5. Busca el nombre anterior en todo el código, sin olvidar metadatos ni nombres de archivos exportados.

## README

Dos idiomas en el mismo archivo, con enlaces a cada uno arriba y las mismas secciones: qué es, dónde está, qué no reemplaza, cómo funciona, carpetas, desarrollo, publicación, datos y agradecimientos. Al cambiar un idioma se cambia el otro. Comprueba que ambos tengan los mismos enlaces.
