# evaluacion-chao

Microservicio `ms-chao` del proyecto final. Responde `chao` en `GET /chao`
y `ok` en `GET /live`. Solo se publica dentro del proyecto de OpenShift:
no tiene Route.

## Prueba en Windows

Con Python 3.12 instalado, desde esta carpeta:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover
.\.venv\Scripts\python.exe main.py
```

En otra terminal:

```powershell
curl.exe --fail http://localhost:8000/chao
curl.exe --fail http://localhost:8000/live
```

Con un motor Docker disponible:

```powershell
docker build -t evaluacion-chao:local .
docker run --rm --user 1001230000:0 -p 8001:8000 evaluacion-chao:local
```

Comprueba `http://localhost:8001/chao`. La prueba de los dos contenedores
juntos esta en el README de evaluacion-hola. Docker Desktop no es necesario
para desplegar las imagenes ya publicadas en OpenShift.

## Manifiestos

- Deployment con solicitudes `50m` CPU / `64Mi` y limites `200m` / `128Mi`.
- Probes HTTP en `/live` y Service ClusterIP en el puerto `8000`.
- HPA entre 1 y 3 replicas. Se conservan las metricas CPU y memoria al 80%
  del ejemplo de clase. El Deployment no fija replicas para no reiniciar
  la escala elegida por el HPA en cada despliegue.
- Etiqueta `app.kubernetes.io/part-of: proyecto-final`.
- ConfigMap vacio para mantener la estructura del enunciado; chao no
  necesita variables de configuracion.
- Sin namespace nuevo y sin Route.

Los nombres existentes `evaluacion-chao` se mantienen coherentes entre el
repositorio, la imagen y los recursos. Este es el servicio llamado
`ms-chao` en el documento.

## Configuracion inicial en la VM

Los cambios se escriben y publican desde Windows. En la VM solo se clona
o se actualiza con `git pull --ff-only`; no se editan archivos versionados.
Primero inicia sesion con `oc login` y selecciona el proyecto existente:

```bash
oc project galo-recalde-dev
git clone https://github.com/GaloRecalde4256/evaluacion-chao.git
cd evaluacion-chao
oc apply -f k8s/
oc rollout status deployment/evaluacion-chao --timeout=180s
oc exec deployment/evaluacion-chao -- python -c "from urllib.request import urlopen; print(urlopen('http://127.0.0.1:8000/chao', timeout=5).read().decode())"
```

La imagen del Deployment es un SHA ya publicado para permitir esta prueba
inicial. El pipeline la sustituye por el SHA del commit de cada ejecucion.
Despliega chao antes de hola.

## Credenciales de CI/CD (una sola vez para ambos servicios)

En el proyecto existente, crea la ServiceAccount y asigna el rol del
documento. Estos comandos modifican permisos:

```bash
oc create serviceaccount github-deployer
oc policy add-role-to-user edit -z github-deployer
oc apply -f - <<'YAML'
apiVersion: v1
kind: Secret
metadata:
  name: github-deployer-token
  annotations:
    kubernetes.io/service-account.name: github-deployer
type: kubernetes.io/service-account-token
YAML
```

El controlador de OpenShift completa el Secret con el token de la
ServiceAccount. No se usa el token temporal del inicio de sesion personal.
Para copiar el token al secreto de GitHub, ejecuta en tu terminal privada:

```bash
oc get secret github-deployer-token -o jsonpath='{.data.token}' | base64 --decode; printf '\n'
```

No compartas la salida, no la incluyas en capturas ni la guardes en el repo.
Si aun no aparece, espera a que el controlador complete el Secret.

En **cada uno de los dos repositorios**, configura Repository secrets
en Settings > Secrets and variables > Actions:

| Nombre | Valor |
| --- | --- |
| `DOCKERHUB_PAT` | Token Docker Hub con permisos Read & Write |
| `OPENSHIFT_SERVER` | Salida de `oc whoami --show-server` |
| `OPENSHIFT_NAMESPACE` | `galo-recalde-dev` |
| `OPENSHIFT_TOKEN` | Token de la ServiceAccount anterior |

No son Variables ni Environment secrets.

## Pipeline

`.github/workflows/ci-cd.yml` corre con push a `main` o manualmente:

1. `build`: ejecuta los tests, construye la imagen, prueba el contenedor
   con UID arbitrario y publica `galorecalde4256/evaluacion-chao:<SHA>`.
2. `deploy` (`needs: build`): verifica los secretos, instala `oc`, inicia
   sesion, aplica `k8s/`, selecciona la imagen del commit, espera el rollout
   y comprueba `/chao`.

Si faltan credenciales o falla una prueba, la ejecucion falla explicitamente.
Despues de la configuracion inicial, el despliegue lo hace GitHub Actions;
no se repite `oc apply` manualmente.

## Entrega

- [Guia practica de contenedores, Kubernetes y OpenShift (Word)](Guia-practica-contenedores-Kubernetes-OpenShift.docx).
- [Informe de evaluacion del proyecto (Word)](Informe-evaluacion.docx).
- Evidencias: [pipeline exitoso](evidencias/pipeline-chao.png),
  [job de despliegue verde](evidencias/pipeline-chao-deploy.png),
  [tag SHA en Docker Hub](evidencias/dockerhub-chao.png),
  [pruebas Python locales](evidencias/pruebas-python-local.json) y
  [salida de tests unitarios](evidencias/tests-unitarios.txt).
- Docker en la VM por SSH: [registro real](evidencias/pruebas-docker-vm.txt)
  y [script reproducible](evidencias/validar-docker-vm.sh).
- Repositorio: https://github.com/GaloRecalde4256/evaluacion-chao
- Imagenes: https://hub.docker.com/r/galorecalde4256/evaluacion-chao/tags
- Pipeline: https://github.com/GaloRecalde4256/evaluacion-chao/actions
- Las capturas corresponden a una ejecucion exitosa identificada en el
  informe; un nuevo push genera otra imagen y otro despliegue.
- La URL HTTPS final pertenece a evaluacion-hola, no a chao.
  https://evaluacion-hola-galo-recalde-dev.apps.rm2.thpm.p1.openshiftapps.com/hola

El codigo preparado no demuestra por si solo un despliegue correcto:
comprueba la ejecucion y la respuesta real en OpenShift.

### Estado de las pruebas locales (10/12/2026)

Python 3.12.10: los 2 tests de chao y los 4 de hola aprobaron.
Las 6 comprobaciones HTTP locales devolvieron estado 200 y el cuerpo
esperado, incluida la comunicacion entre ambos servicios.

Docker en la VM Linux por SSH: ambas imagenes construidas, contenedores
con UID `1001230000:0` y 6 comprobaciones HTTP aprobadas, incluida la
comunicacion por DNS interno. La limpieza termino con `EXIT_CODE=0`.
No se instalaron herramientas adicionales en Windows para esta alternativa.

Para reproducir en una VM con las herramientas existentes:

```bash
bash evidencias/validar-docker-vm.sh
```

El script usa `sudo docker`, puertos locales asignados automaticamente y
una red propia; limpia solo sus contenedores y red. Conserva imagenes,
clones y registro en el directorio que indica al terminar. Envia el contexto
de construccion mediante `tar` por stdin para evitar el acceso de Docker
a rutas temporales que no sean visibles para su cliente.
Se conservan finales de linea LF para ejecutar el script en Linux.

Esto NO demuestra Docker local en Windows. Falta confirmar con el docente
la aceptacion de esta alternativa y los nombres actuales de los repos.
