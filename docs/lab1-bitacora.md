# Laboratorio 1 — Bitácora de auditoría de la cadena de suministro

- **Autor/a:** Andres Cardozo Martinez
- **Repositorio:** https://github.com/Andrew7480/reportaudit-lab
- **Sistema operativo y versión de Python usados:**

> Completa cada sección en el momento en que la guía te lo pide, no al final.
> Una bitácora escrita "de memoria" al terminar no sirve como evidencia.

---

## Parte C — Auditoría manual (antes de usar ninguna herramienta)

| # | Función | Línea | Qué sospechas | Dato de entrada (*source*) | Destino peligroso (*sink*) |
|---|---|---|---|---|---|
| 1 | buscar_reportes_cliente | 37 | Posible riesgo de SQL Injection porque el nombre del cliente se concatena directamente en la consulta SQL sin utilizar parámetros. | cliente de request.args.get("cliente") en servicio.py | cursor.execute(query) |
| 2 | convertir_a_pdf | 48 | Posible riesgo de Command Injection porque el nombre del archivo proporcionado por el usuario se concatena directamente en un comando del sistema. | archivo de request.args.get("archivo") | os.system(comando) |
| 3 | cargar_configuracion | 27 | Posible riesgo de deserialización/carga YAML insegura al utilizar yaml.load() con yaml.Loader sobre un archivo de configuración. | config.yaml | yaml.load(f, Loader=yaml.Loader) |
| 4 | hash_password_legacy | 55 | Uso de MD5 para contraseñas, un algoritmo inadecuado para el almacenamiento seguro de credenciales debido a su debilidad criptográfica. | password | hashlib.md5(password.encode()).hexdigest() |
| 5 | Variables globales de credenciales | 21-22 | Los secretos estan hardcodeados: una API key y una contraseña SMTP están almacenadas directamente en el código fuente. | NOTIFICATION_API_KEY / SMTP_PASSWORD | Código fuente |

**Impacto en el negocio:** para cada sospecha, explica en una frase qué
consecuencia tendría para ReportAudit y sus clientes si fuera real (qué datos,
qué sistema o qué credencial quedarían expuestos).

1. SQL Injection: un atacante podría manipular la consulta para acceder a información de la base de datos de ReportAudit que no debería estar disponible, incluyendo potencialmente datos de otros clientes.

2. Command Injection: un atacante podría intentar ejecutar comandos del sistema con los permisos del proceso que ejecuta el servicio, comprometiendo el servidor donde está desplegado ReportAudit.

3. Carga YAML insegura: si un atacante consigue modificar o introducir contenido YAML no confiable, podría provocar comportamientos no deseados durante la carga de la configuración y comprometer la ejecución de la aplicación.

4. MD5 para contraseñas: las contraseñas almacenadas mediante este mecanismo tendrían una protección criptográfica insuficiente, aumentando el riesgo de recuperación de las contraseñas si los hashes fueran expuestos.

5. Secretos hardcodeados: cualquier persona con acceso al código podría obtener la API key y la contraseña SMTP, pudiendo utilizarlas para acceder o enviar comunicaciones mediante los servicios asociados.

---

## Matriz de detección (se completa a lo largo del laboratorio)

Marca ✓ (lo detectó, anota la regla) o ✗ (no lo detectó) en cada columna cuando
llegues a la parte correspondiente.

| Hallazgo | Manual (B) | SonarQube for IDE sin conexión (D) | SonarQube for IDE en Connected Mode (E) | SonarQube Cloud (F) | CodeQL (F) | Semgrep (G) | Trivy (K) |
|---|---|---|---|---|---|---|---|
| H1 Inyección SQL en `buscar_reportes_cliente` | ✓ | ✗ | ✓ | ✓ | ✓ |  | n/a |
| H2 Inyección de comandos en `convertir_a_pdf` | ✓ | ✗ | ✓ | ✓| ✓ |  | n/a |
| H3 Deserialización YAML insegura en `cargar_configuracion` | ✓ | ✗ | ✗ | ✗ | ✗ | ✓ | n/a |
| H4 Hash MD5 en `hash_password_legacy` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | n/a |
| H5 Clave de API escrita en el código | ✓ | ✗ | ✗ | ✗ | ✓ |  | ✗ |
| H6 Contraseña SMTP escrita en el código | ✓ | ✓ | ✓ | ✓ | ✗ |  | ✗ |

**Conclusión de la matriz** (Parte K): Ninguna herramienta encontró todos los hallazgos. Trivy encontró las 13 vulnerabilidades de dependencias en Flask, Jinja2 y Werkzeug, pero no detectó los secretos: su escaneo no mostró hallazgos para ellos y no reconoció el formato personalizado de la API key ni la contraseña SMTP. El análisis manual encontró H1-H6 y las herramientas corroboraron solo algunos de esos hallazgos, sin coincidir todas en los mismos casos. Esto confirma que un escaneo limpio de secretos no demuestra ausencia de secretos y que se necesitan varias técnicas de detección.

---

## Parte J — SBOM: el iceberg medido

| Dato | Valor |
|---|---|
| Dependencias directas (`requirements.in`) | 2 (`flask`, `pyyaml`) |
| Componentes Python en el SBOM | 9 (componentes PyPI) |
| Otros componentes que aparezcan en el SBOM (si los hay) y de dónde salen | 4 acciones de GitHub Actions (`SonarSource/sonarqube-scan-action`, `actions/checkout` y `github/codeql-action` init/analyze) declaradas en `.github/workflows/cadena-suministro.yml`; 2 componentes `file` (`requirements.txt` y ese workflow). |
| Formato y versión de especificación del SBOM (`bomFormat`, `specVersion`) | CycloneDX, 1.7 |

---

## Parte J — Triage de vulnerabilidades de dependencias (Grype)

| Paquete | Versión | ¿Directa o transitiva? (usa `# via`) | CVE / GHSA | Severidad | Corregida en | ¿Explotable en ReportAudit? ¿Por qué? | Decisión |
|---|---|---|---|---|---|---|---|
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | CVE-2024-34069 / GHSA-2g68-c3qc-8985 | High | 3.0.3 | No: el depurador vulnerable solo se habilita con `debug=True`. ReportAudit configura `app.run(..., debug=False)` en `app/servicio.py`, por lo que no se cumple la condición de explotación. | Actualizar con el PR de Dependabot y mantener `debug=False`; documentar como no afectado en el VEX. |
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | CVE-2024-49767 / GHSA-q34m-jh98-gwm2 | Medium | 3.0.6 | No: afecta a la función que procesa formularios `multipart/form-data`. Los endpoints de `app/servicio.py` solo usan argumentos de consulta y JSON, y no leen archivos cargados ni procesan formularios. | Actualizar con el PR de Dependabot; coste bajo. |
| jinja2 | 3.1.2 | Transitiva (`# via flask`) | CVE-2024-34064 / GHSA-h75v-3vvj-5mfj | Medium | 3.1.4 | No: afecta al filtro `xmlattr` cuando claves del atributo provienen de entradas no confiables. ReportAudit no usa `xmlattr` ni renderiza HTML; sus respuestas usan `jsonify` en `app/servicio.py`. | Actualizar con el PR de Dependabot; coste bajo. |
| jinja2 | 3.1.2 | Transitiva (`# via flask`) | CVE-2024-22195 / GHSA-h5c8-rqwp-cp95 | Medium | 3.1.3 | No: afecta al filtro `xmlattr` con claves que contienen espacios. ReportAudit no usa plantillas ni el filtro `xmlattr`; devuelve respuestas con `jsonify`. | Actualizar con el PR de Dependabot; coste bajo. |
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | CVE-2024-49766 / GHSA-f9vj-2wh5-fj8j | Medium | 3.0.6 | No: requiere Python anterior a 3.11 y Windows para explotar `safe_join` con rutas UNC. ReportAudit usa Linux/Python 3.12 y no usa `safe_join` ni `send_from_directory`. | Actualizar con el PR de Dependabot; la actualización elimina además otras variantes Windows. |
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | CVE-2026-27199 / GHSA-29vq-49wr-vm6x | Medium | 3.1.6 | No: requiere Windows y una ruta servida mediante `send_from_directory`/`safe_join` con un nombre de dispositivo especial. ReportAudit no sirve archivos ni usa esas funciones. | Actualizar con el PR de Dependabot; no es explotable en Linux. |
| jinja2 | 3.1.2 | Transitiva (`# via flask`) | CVE-2024-56326 / GHSA-q2x7-8rv6-6q7h | Medium | 3.1.5 | No: afecta al escape de Jinja en plantillas no confiables. ReportAudit no renderiza plantillas ni ejecuta contenido aportado por usuarios en un sandbox Jinja. | Actualizar con el PR de Dependabot (coste bajo); usar esta vulnerabilidad como ejemplo del VEX. |
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | CVE-2025-66221 / GHSA-hgf8-39gv-g3f2 | Medium | 3.1.4 | No: requiere Windows y el uso de `send_from_directory`/`safe_join` con nombres de dispositivo especiales. ReportAudit no contiene esa ruta ni sirve archivos estáticos mediante Werkzeug. | Actualizar con el PR de Dependabot; no es explotable en esta implementación. |
| jinja2 | 3.1.2 | Transitiva (`# via flask`) | CVE-2025-27516 / GHSA-cpwx-vrp4-4pq7 | Medium | 3.1.6 | No: requiere un sandbox Jinja y que el atacante controle plantillas o selecciones del filtro `attr`. ReportAudit no usa plantillas no confiables ni filtros personalizados. | Actualizar con el PR de Dependabot; coste bajo. |
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | CVE-2026-21860 / GHSA-87hc-h4r5-73f7 | Medium | 3.1.5 | No: requiere Windows y `send_from_directory`/`safe_join` con nombres especiales compuestos. ReportAudit no sirve directorios ni usa esas funciones. | Actualizar con el PR de Dependabot; no es explotable en Linux. |
| werkzeug | 3.0.1 | Transitiva (`# via flask`) | CVE-2026-102598 / GHSA-g6x2-hccm-hh4m | Medium | 3.1.9 | No: requiere Windows/NTFS y `send_from_directory`/`safe_join` con nombres de dispositivo y marcadores ADS. ReportAudit no usa esa combinación ni sirve archivos estáticos. | Actualizar con el PR de Dependabot; no es explotable en Linux/NTFS. |
| jinja2 | 3.1.2 | Transitiva (`# via flask`) | CVE-2024-56201 / GHSA-gmj6-6f8f-6699 | Medium | 3.1.5 | No: requiere que el atacante controle el contenido y el nombre de una plantilla Jinja en un sandbox. ReportAudit no carga plantillas ni permite elegir nombres de plantilla. | Actualizar con el PR de Dependabot; coste bajo. |
| flask | 3.0.0 | Directa (`# via -r requirements.in`) | CVE-2026-27205 / GHSA-68rp-wp8r-4726 | Low | 3.1.3 | No: requiere acceder a la sesión y desplegar detrás de una caché que no excluye respuestas con cookies. ReportAudit no usa sesiones ni cookies en `app/servicio.py`. | Actualizar con el PR de Dependabot; coste bajo. |


**Comparación con Dependabot** (Parte H): ¿las alertas coinciden con Grype? Explica
cualquier diferencia.

Sí coinciden: ambos detectan vulnerabilidades en Flask, Jinja2 y Werkzeug. Grype muestra la severidad, EPSS y versiones corregidas, mientras que Dependabot las clasifica como directas o transitivas. Las diferencias son principalmente de presentación y cobertura de avisos.

**Documento VEX:** [reportaudit.openvex.json](evidencias/reportaudit.openvex.json): CVE-2024-34069 no afecta a ReportAudit porque el depurador vulnerable no se activa al configurar `debug=False` en `app/servicio.py`.

---

## Parte L y M — Antes y después

**Punto de control:** El PR de código no cerró las alertas de Dependabot porque CodeQL y Dependabot analizan categorías distintas. CodeQL revisa vulnerabilidades introducidas en el código fuente, como SQL, comandos, YAML y secretos; por eso se cerró al corregirse `app/reporte_auditoria.py`. Dependabot revisa vulnerabilidades conocidas de los paquetes fijados en `requirements.txt`, así que solo las cerró el PR que actualizó Flask, Jinja2 y Werkzeug. De forma inversa, el PR de Dependabot no cerró las alertas de CodeQL porque no cambió el código vulnerable que esas alertas detectaban.

| Medida | Antes | Después |
|---|---|---|
| Hallazgos de Semgrep en `app/` | 2 | 0 / Passed |
| Alertas abiertas de CodeQL (Security → Code scanning) | 4 | 0 |
| Vulnerabilidades en SonarQube Cloud (rama main) | 4 | 0 |
| Security Hotspots por revisar en SonarQube Cloud | 1 | 0 |
| Vulnerabilidades de Grype sobre el SBOM | 13 | 0 |
| Alertas abiertas de Dependabot | 13 | 0 |

---

## Preguntas de comprobación (Sección 7 de la guía)

1. **¿Qué vive en Windows, qué vive en Ubuntu (WSL2) y qué vive en GitHub en este laboratorio? ¿Por qué el proyecto se trabaja en Ubuntu?**

Windows contiene el sistema operativo, VS Code y el navegador. Ubuntu/WSL2 contiene el proyecto, el entorno virtual, Git y las herramientas Linux. GitHub almacena el repositorio, PRs, Actions, Dependabot y code scanning. SonarQube Cloud almacena el proyecto y sus resultados de calidad y seguridad. El proyecto se trabaja en Ubuntu porque las herramientas y el pipeline son Linux y se reproduce mejor el entorno de ejecución.

2. **Explica la diferencia entre una dependencia directa y una transitiva, con un ejemplo tomado de tu SBOM y del `# via` de `requirements.txt`.**

Una dependencia directa está declarada explícitamente en `requirements.in`, por ejemplo Flask. Una transitiva se instala por otra dependencia y aparece en `requirements.txt` con `# via flask`, por ejemplo Jinja2 y Werkzeug.

3. **¿Qué son un source y un sink? Señala un ejemplo real que atraviese `servicio.py` y `reporte_auditoria.py`.**

Un source es el dato de entrada que llega desde fuera; un sink es el lugar donde se usa de forma peligrosa. En ReportAudit, `request.args.get("cliente")` en `servicio.py` es source y `cursor.execute(query)` en `reporte_auditoria.py` es sink para SQL.

4. **¿Por qué el cliente `o'brien_ltd` hacía fallar la consulta original, y por qué eso demuestra que existía una inyección SQL?**

El apóstrofo rompía la cadena SQL construida por concatenación. El nombre hacía que SQLite interpretara el apóstrofo como cierre de la cadena y demostraba que el dato podía alterar la sintaxis de la consulta.

5. **¿Qué aporta el hook de Semgrep que no aportan SonarQube Cloud y CodeQL? ¿Y por qué el hook solo no basta?**

El hook bloquea commits peligrosos antes de que lleguen al repositorio y ofrece retroalimentación inmediata. SonarQube Cloud y CodeQL se ejecutan principalmente en el análisis del PR. El hook solo no basta porque puede omitirse o no ejecutarse en todos los entornos; también se necesitan controles centralizados en GitHub y SonarQube.

6. **SonarQube Cloud, CodeQL, Semgrep y Trivy no detectaron exactamente lo mismo. ¿Es un error de alguna herramienta? Justifica con tu matriz de detección.**

No es un error: las herramientas usan reglas, datos y alcances distintos. CodeQL sigue datos entre el código, SonarQube analiza calidad y seguridad, Semgrep aplica patrones y Trivy revisa dependencias y secretos conocidos. Por eso la matriz muestra detecciones diferentes sin que sean contradictorias.

7. **¿Por qué tu Pull Request de código no cerró las alertas de Dependabot, ni el PR de Dependabot cerró las de CodeQL?**

El PR de código corrigió vulnerabilidades en el código fuente y cerró las alertas de CodeQL. Dependabot cerró las alertas de paquetes vulnerables al actualizar `requirements.txt`. Ninguno puede cerrar las alertas de la otra categoría porque no corrigió su fuente.

8. **¿Qué diferencia hay entre borrar un secreto del código y corregir de verdad el problema?**

Borrar una credencial elimina el valor visible, pero no invalida una credencial publicada ni evita su reaparición. Hay que rotarla en el proveedor, evitar nuevos commits con secretos y purgar o documentar el historial según la política del laboratorio.

9. **¿Qué problema resuelve un documento VEX que «ignorar la alerta» no resuelve? Explica el VEX que redactaste.**

Un VEX comunica formalmente si una vulnerabilidad conocida afecta al contexto de una aplicación y conserva una justificación revisable. ReportAudit declaró CVE-2024-34069 como `not_affected` porque el depurador vulnerable no queda activo con `debug=False`.

10. **¿Qué comprueba el instalador de herramientas antes de ejecutar un binario, y qué no puede garantizar, a la luz del caso Trivy de 2026?**

El instalador verifica integridad y procedencia disponible mediante una suma o firma publicada por una fuente confiable. No garantiza que el binario esté libre de vulnerabilidades o que el proveedor no haya publicado posteriormente una versión comprometida.

11. **¿Por qué el código actual de ReportAudit está limpio para Gitleaks y su historial no? ¿Qué medida cierra realmente el riesgo?**

El código nuevo ya no contiene las credenciales conocidas, pero el historial conserva los commits anteriores que las incluyen. Rotar las credenciales cierra el riesgo real; además se puede purgar el historial si la organización requiere retirar los valores comprometedores.

12. **¿Por qué no se exigió pip-audit desde la Parte G? Explica la idea de ratchet con tu propio repositorio.**

pip-audit no se hizo obligatorio desde la Parte G porque el laboratorio aplica un ratchet por etapas: primero se activan y comprueban herramientas y controles, y después se eleva el umbral obligatorio. Este repositorio puede incorporar esa puerta SCA en una etapa posterior sin adelantar su implementación.

13. **¿Qué diferencia hay entre una alerta de Dependabot y el check obligatorio SCA - pip-audit?**

Una alerta de Dependabot informa que una dependencia tiene una vulnerabilidad conocida o necesita una actualización. El check SCA - pip-audit es una puerta ejecutada por el pipeline que aprueba o rechaza la rama según el resultado del escaneo configurado.

14. **¿Qué demuestra `gh attestation verify` sobre `reportaudit-1.0.0.tar.gz`, y qué no demuestra? ¿Por qué no basta con SHA-256SUMS?**

`gh attestation verify` demuestra que el artefacto coincide con una procedencia firmada asociada al repositorio y flujo de construcción registrado. No demuestra que el código esté libre de errores o vulnerabilidades. SHA-256 solo verifica integridad frente a modificaciones; no demuestra quién construyó el artefacto ni qué proceso creó la procedencia.

## Backlog del laboratorio (Issues)

| Issue | Título | PR o evidencia de cierre |
|---|---|---|
| #1 | Adopt an international pull request template | [PR #14](https://github.com/Andrew7480/reportaudit-lab/pull/14) · merge commit [`2ab6651`](https://github.com/Andrew7480/reportaudit-lab/commit/2ab66513c5fc2995dc8e48e6e96659ff6663bbe8) |
| #2 | Run SAST (SonarQube Cloud and CodeQL) on every pull request | [PR #15](https://github.com/Andrew7480/reportaudit-lab/pull/15) · [`d42c634`](https://github.com/Andrew7480/reportaudit-lab/commit/d42c6348bc3bc2d0a1dcbaca56b9971ae455ec9b); [PR #16](https://github.com/Andrew7480/reportaudit-lab/pull/16) · [`0d319c9`](https://github.com/Andrew7480/reportaudit-lab/commit/0d319c9d05217109a6bf598afb9cab044d309b51); [PR #17](https://github.com/Andrew7480/reportaudit-lab/pull/17) · [`ca3fef1`](https://github.com/Andrew7480/reportaudit-lab/commit/ca3fef1e9d7a4c6d7a3b56789bcd4c09c58da834) |
| #3 | Block insecure commits with a Semgrep pre-commit hook | [PR #18](https://github.com/Andrew7480/reportaudit-lab/pull/18) · `ci: add Semgrep pre-commit hook` · merge commit [`a532eed`](https://github.com/Andrew7480/reportaudit-lab/commit/a532eeda6075da388d12e13cdcc7433646b7497d) |
| #4 | Enable Dependabot alerts and security updates | [PR #19](https://github.com/Andrew7480/reportaudit-lab/pull/19) · `ci: configure Dependabot for pip and github-actions` · merge commit [`94b2333`](https://github.com/Andrew7480/reportaudit-lab/commit/94b23333d06d691ec90ad3c576f1238bafa7c3c7) |
| #5 | Remediate the findings of the security audit | [PR #23](https://github.com/Andrew7480/reportaudit-lab/pull/23) · `fix(security): fix injections, unsafe YAML, weak hash and hard-coded secrets` · merge commit [`7700099`](https://github.com/Andrew7480/reportaudit-lab/commit/770009905593ddbfca9f1f42911b21cef2749780) |
| #6 | Upgrade the vulnerable dependencies | [PR #22](https://github.com/Andrew7480/reportaudit-lab/pull/22) · `build(deps): bump the parches-de-seguridad group` · merge commit [`a608af9`](https://github.com/Andrew7480/reportaudit-lab/commit/a608af973575283c31819a6001f8493a8c455827) |
| #7 | Publish the audit log and the before/after evidence | [PR #24](https://github.com/Andrew7480/reportaudit-lab/pull/24) · merge commit [`915f78c`](https://github.com/Andrew7480/reportaudit-lab/commit/915f78cd5fdf77c8bd1e05bf6122e4bb2258065c); evidence follow-up [PR #25](https://github.com/Andrew7480/reportaudit-lab/pull/25) · [`c4e4598`](https://github.com/Andrew7480/reportaudit-lab/commit/c4e4598ae8217b717baded7cfb1797ab726f5945) |
| #8 | Detect ReportAudit credentials in the whole Git history | [PR #26](https://github.com/Andrew7480/reportaudit-lab/pull/26) · merge commit [`b42de4b`](https://github.com/Andrew7480/reportaudit-lab/commit/b42de4bf844ee453b58ba9b76adbb8d3d30e9fa4) · custom Gitleaks rule and baseline |
| #9 | Make SCA and secret scanning required checks on main | Closed manually after P.4; [PR #27](https://github.com/Andrew7480/reportaudit-lab/pull/27) · [`4d0d959`](https://github.com/Andrew7480/reportaudit-lab/commit/4d0d959497df234b0cdc18bd5418bf0ac129f5dc); [PR #29](https://github.com/Andrew7480/reportaudit-lab/pull/29) · [`add2fa8`](https://github.com/Andrew7480/reportaudit-lab/commit/add2fa8c4089a542a779bf1e45942fc6bdc92bec); SCA test [PR #30](https://github.com/Andrew7480/reportaudit-lab/pull/30) was closed unmerged (test commit [`5a69a45`](https://github.com/Andrew7480/reportaudit-lab/commit/5a69a458f351d1122012fb73dbe749ecea2176ff) |
| #10 | Publish a security policy and a private vulnerability reporting channel | [PR #31](https://github.com/Andrew7480/reportaudit-lab/pull/31) · merge commit [`16a6e8e`](https://github.com/Andrew7480/reportaudit-lab/commit/16a6e8efda473036268fd3432a7423624be4692b); private reporting and Q.3 drill completed before manual closure |
| #11 | Release v1.0.0 with an SBOM and signed provenance | [PR #32](https://github.com/Andrew7480/reportaudit-lab/pull/32) · merge commit [`c0d72f1`](https://github.com/Andrew7480/reportaudit-lab/commit/c0d72f1d06455e0ba7412b5b6c057209a8270de2); [Release v1.0.0](https://github.com/Andrew7480/reportaudit-lab/releases/tag/v1.0.0) verified in R.3 |
| #12 | Measure supply-chain maturity with OpenSSF Scorecard | [PR #33](https://github.com/Andrew7480/reportaudit-lab/pull/33) · merge commit [`b53a586`](https://github.com/Andrew7480/reportaudit-lab/commit/b53a586fe08acb12d4fb78eb4c9df022ac986e2e); optional pinning [PR #34](https://github.com/Andrew7480/reportaudit-lab/pull/34) · [`fd73cc8`](https://github.com/Andrew7480/reportaudit-lab/commit/fd73cc80d2985e6a279ca2865823902c5c95afe9) |
| #13 | Build the CRA evidence index | In progress, Parte T; evidence being compiled in `docs/cra/expediente-evidencias.md`. Issue remains open until its documentation PR is merged. |

---

## Bloque final — Publicar y demostrar (Partes O–T)

### O. Secretos en el historial (Gitleaks)

| Escaneo | Comando | N.º de hallazgos | Commit(s) donde aparecen |
|---|---|---|---|
| Código actual, reglas por defecto | `gitleaks dir app` | | |
| Historial, reglas por defecto | `gitleaks git .` | | |
| Historial, con regla propia | `gitleaks git . -c .gitleaks.toml` | | |
| Historial, tras `.gitleaksignore` | `gitleaks git . -c .gitleaks.toml` | | |

**Respuesta:** ¿Por qué el código actual está limpio y el historial no? ¿Qué medida de la Parte M cierra el riesgo y cuál no lo cierra?

`gitleaks dir app` no encuentra nada porque escanea únicamente el estado actual del directorio `app/`, donde las credenciales ya fueron eliminadas y sustituidas por variables de entorno. En cambio, `gitleaks git .` recorre los commits del historial y encuentra las credenciales que quedaron en versiones anteriores del archivo.

La medida que realmente reduce el riesgo es rotar las credenciales en sus proveedores, junto con retirar las antiguas; de ese modo dejan de ser útiles aunque permanezcan en el historial. Borrar una línea del código o el historial local no basta: el secreto publicado puede seguir activo y Git conserva las versiones anteriores.

Registrar una credencial en `.gitleaksignore` no desactiva la regla. Solo establece una excepción documentada para un hallazgo histórico ya revisado y rotado. La regla personalizada sigue activa y detectará una credencial futura con el mismo patrón en el código o el historial que no esté incluido en el baseline.

### P. Puertas obligatorias en main

| Check | ¿Exigido en main? | Resultado en el PR de prueba (`test/puerta-sca`) |
|---|---|---|
| SAST - SonarQube Cloud | Sí | Passed en el PR de prueba #30 |
| SAST - CodeQL | Sí | Passed en el PR de prueba #30 |
| SCA - pip-audit | Sí | Failed como se esperaba: encontró 13 vulnerabilidades en Werkzeug 3.0.1. Ver [PR #30](https://github.com/Andrew7480/reportaudit-lab/pull/30) y [captura del resultado](images/SCA-pip-audit-Rojo.png). |
| Secretos - Gitleaks | Sí | Passed en el PR de prueba #30 |

![pip-audit detectó vulnerabilidades de Werkzeug 3.0.1 en el PR de prueba](images/SCA-pip-audit-Rojo.png)

**Punto de control:** Una alerta de Dependabot es una notificación sobre una dependencia vulnerable detectada en el repositorio y puede proponer una actualización; por sí sola no es un check que se ejecute y bloquee cada Pull Request. `SCA - pip-audit` es un análisis automatizado del lockfile que se ejecuta en cada PR y, al ser requerido en `main`, impide fusionar una dependencia vulnerable. No se exigió desde la Parte G porque el laboratorio introduce los controles de forma gradual: primero se configuran y observan las herramientas, luego se corrigen las vulnerabilidades conocidas en M.5 y finalmente, en la Parte P, se convierte el análisis SCA en una puerta obligatoria. Así se comprueba deliberadamente que el gate falla ante una versión vulnerable antes de exigirlo.

### Q. Divulgación coordinada (simulacro)

- Informe recibido de (usuario de GitHub): `@andrew74801`.
- Identificador del borrador de aviso: `GHSA-jfjp-prqx-3xvp`.
- Severidad y vector CVSS: High, 7.5 — `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N`.
- CWE: `CWE-89` (SQL Injection).
- Versiones afectadas / versión corregida: paquete PyPI `reportaudit`, `< 1.0.0` / `1.0.0`.

![Borrador privado del aviso GHSA](images/SecurityAdvisorie.png)

El aviso se mantiene como borrador para el simulacro: no solicitar CVE ni publicar.

### R. Versión 1.0.0 verificable

| Comprobación | Comando | Resultado |
|---|---|---|
| Huellas SHA-256 | `sha256sum -c SHA256SUMS` | `reportaudit-1.0.0.tar.gz: OK` y `reportaudit-sbom.cdx.json: OK`. |
| Procedencia (SLSA) | `gh attestation verify reportaudit-1.0.0.tar.gz --repo Andrew7480/reportaudit-lab` | `Verification succeeded`; coincide con el repositorio y el workflow `publicar-version.yml`. Ver [captura de verificación](images/verificarVersion.png). |
| SBOM atestado | `gh attestation verify reportaudit-1.0.0.tar.gz --repo Andrew7480/reportaudit-lab --predicate-type https://cyclonedx.org/bom` | `Verification succeeded`; se verificó la atestación CycloneDX asociada al paquete. Ver [captura de verificación](images/verificarVersion.png). |
| Archivo alterado | `gh attestation verify alterado.tar.gz --repo Andrew7480/reportaudit-lab` | Falló como se esperaba: el hash difiere y GitHub no encontró una atestación para el archivo alterado (HTTP 404). Ver [captura del archivo alterado](images/verificarVersionAlterada.png). |

![Release v1.0.0 y sus siete assets](images/Releases01.png)

**Punto de control:** SHA-256 detecta corrupción o cambios comparando el artefacto con la huella publicada; por sí solo no protege si un atacante sustituye tanto el archivo como `SHA256SUMS`. La atestación de procedencia verifica que el artefacto fue producido por el repositorio, workflow y etiqueta esperados, y permite rechazar una copia modificada sin una firma válida. La atestación del SBOM comprueba que el inventario CycloneDX está firmado y asociado al artefacto. Ninguna de estas comprobaciones determina si el código fuente contiene una vulnerabilidad o una puerta trasera introducida antes de la compilación: verifican integridad, origen e inventario, no que el producto sea seguro.

### S. Madurez (OpenSSF Scorecard)

| Check | Antes | Después | Qué lo explica |
|---|---:|---:|---|
| Puntuación global | 7.0 | 7.1 | Reportes Scorecard v5.5.0: [antes, commit `b53a586`](images/OpenSSFScorecardReport.png); [después, commit `fd73cc8`](images/OpenSSFScorecardReportAfterAccionHash.png). |
| Pinned-Dependencies | 1 | 3 | Se fijaron algunas actions a SHA completos, incluida la action de Scorecard y las del workflow sensible de release. Sigue parcial: el reporte posterior detecta solo 3/12 actions GitHub-owned y 2/5 de terceros fijadas. |
| Maintained | 0 | 0 | El repositorio aún no alcanza 90 días de actividad observada; no significa por sí solo que esté abandonado. |
| Fuzzing | 0 | 0 | El proyecto no tiene fuzzer ni integración de fuzzing configurados. |
| CII-Best-Practices | 0 | 0 | No se ha registrado un badge de OpenSSF Best Practices. |
| License | 0 | 0 | Scorecard no detecta un archivo de licencia en la raíz. |
| Contributors | 0 | 0 | No detecta contribuidores de varias organizaciones; el repositorio es un proyecto individual del laboratorio. |

La captura de [Code Scanning](images/CodeScanning.png) muestra los checks informativos de Scorecard; no son vulnerabilidades de aplicación. `Branch-Protection` aparece como `?` porque el análisis no pudo consultar las reglas clásicas de protección.

**Punto de control:** Para elegir una dependencia, el check `Vulnerabilities` me parece el más útil porque resume vulnerabilidades conocidas sin corregir; aquí obtuvo 10. Aun así, no garantiza que el paquete esté libre de fallos desconocidos ni reemplaza revisar su mantenimiento y procedencia. El resultado más engañoso sin contexto es `Maintained: 0`: Scorecard explica que el repositorio tiene menos de 90 días, así que la nota refleja su edad y no demuestra que esté abandonado. La puntuación global subió de 7.0 a 7.1 al mejorar `Pinned-Dependencies` de 1 a 3 después de fijar algunas actions por SHA; no subió más porque muchas referencias de actions siguen usando tags.

### T. Expediente de evidencias

Ver `docs/cra/expediente-evidencias.md`.

Compara el expediente con tu respuesta B5 de la Práctica 2: ¿qué evidencia imaginaste que ahora existe de verdad y cuál sigue sin existir?

**Evidencias que ahora existen de verdad (construidas en el laboratorio):**
1. **Inventario técnico de componentes (SBOM) e integridad:** `docs/evidencias/sbom-despues.cyclonedx.json` en formato CycloneDX 1.7 publicado en la Release v1.0.0 y respaldado por una atestación de origen firmada con Sigstore (`gh attestation verify`).
2. **Evidencias de escaneo SAST, SCA y detección de secretos:** Integración automatizada en GitHub Actions con SonarQube Cloud, CodeQL, Semgrep (hook pre-commit), Gitleaks y `pip-audit`, con 0 alertas abiertas en `main`.
3. **Pruebas unitarias y reporte de cobertura de código:** Suite de pruebas automatizadas en `tests/` con ejecución en CI y generación de `coverage.xml`, superando el 80% de cobertura exigido por SonarQube Cloud (alcanzado un 98%). *(Nota: Aunque la creación de pruebas unitarias no formaba parte del alcance pedagógico primario del Laboratorio 1, se añadieron e integraron en el pipeline para cumplir con la puerta de calidad predeterminada del 80% de cobertura impuesta por SonarQube Cloud y permitir la aprobación del Quality Gate en el PR).*
4. **Justificación formal de vulnerabilidades no explotables (VEX):** Documento `docs/evidencias/reportaudit.openvex.json` declarando la no explotabilidad de CVE-2024-34069 en Werkzeug debido a la configuración explícita `debug=False`.
5. **Canal de divulgación responsable y política de seguridad:** Archivo `SECURITY.md` con procedimiento de reporte privado en GitHub y simulacro de aviso de seguridad (`GHSA-jfjp-prqx-3xvp`).
6. **Atestación de procedencia de la compilación (SLSA):** Verificación mediante la CLI de GitHub (`gh attestation verify reportaudit-1.0.0.tar.gz`).

**Evidencias que siguen sin existir (y por qué):**
1. **Declaración UE de Conformidad (EU Declaration of Conformity):** Documento legal formal firmado por el fabricante para certificar la conformidad con el reglamento CRA (UE) 2024/2847 antes de comercializar.
2. **Marcado CE de ciberseguridad:** Etiquetado oficial obligatorio para la puesta en el mercado europeo.
3. **Expediente de Documentación Técnica del Anexo VII:** Evaluación formal de arquitectura de seguridad, manuales completos del usuario y modelo de amenazas formal redactado bajo normas ISO/IEC.
4. **Certificación o auditoría externa por Organismo Notificado:** Evaluación realizada por una entidad de certificación independiente para categorías de producto de alto riesgo.

---

> **Aclaración sobre la inclusión de pruebas unitarias:**
> Aunque la creación de una suite de pruebas unitarias no estaba contemplada en el alcance pedagógico original del Laboratorio 1 (centrado en auditoría de seguridad, SAST, SCA, SBOM y cadena de suministro), se añadieron las pruebas en `tests/` y la generación de `coverage.xml` en el pipeline de GitHub Actions únicamente para cumplir con la puerta de calidad (*Quality Gate*) del 80% de cobertura que SonarQube Cloud exige de manera predeterminada en su plan gratuito, permitiendo que el Pull Request se apruebe correctamente.
