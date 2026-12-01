# Registros de punto de control


## Reportes de acme
![alt text](images/acmeReporte.png)

## Las tres categorías de hallazgo y sus tres correcciones
Tenerlas claras desde ahora te ahorrará confusión en el resto del laboratorio:

• SAST — fallo en tu propio código: inyección SQL, inyección de comandos, YAML inseguro, hash débil. Se corrige
cambiando tu código.

• SCA — vulnerabilidad en una dependencia de terceros: una versión de una librería con un CVE publicado. Se
corrige actualizando la dependencia.

• Secreto expuesto: una credencial escrita en el código. Se corrige rotando la credencial y sacándola del
repositorio; borrar la línea no basta

## Papel de los tres elementos creados

- La aplicación de GitHub: Es el puente de permisos entre GitHub y SonarQube Cloud. Autoriza al servicio externo a leer el código de tu repositorio bajo el principio de mínimo privilegio y le permite escribir comentarios automáticos con el resumen del análisis en cada Pull Request.
- El proyecto en SonarQube Cloud: Almacena su historial de análisis, las métricas de calidad y seguridad y define las reglas y el estándar de "código nuevo" que se aplicarán.
- El token: Es la credencial de autenticación que permite que el pipeline automatizado demuestre su identidad ante SonarQube Cloud para enviar los resultados del análisis sin necesidad de exponer tu contraseña personal.

Antes de activar el Connected Mode, la extensión SonarQube for IDE analizaba cada archivo de forma aislada y con un conjunto genérico de reglas locales, por lo que no podía rastrear flujos complejos entre distintos archivos. Al vincular el editor al proyecto de SonarQube Cloud podemos detectar vulnerabilidades con taint analysis para multiples archivos.

## Paquetes que señala Dependabot
| Paquete | Versión anterior → nueva | Comentario en `requirements.txt` | Tipo de dependencia |
|---|---|---|---|
| **Flask** | `3.0.0 → 3.1.3` | `# via -r requirements.in` | **Directa**: elegida explícitamente en `requirements.in` (la punta del iceberg). |
| **Jinja2** | `3.1.2 → 3.1.6` | `# via flask` | **Transitiva**: arrastrada como dependencia de Flask (parte sumergida). |
| **Werkzeug** | `3.0.1 → 3.1.9` | `# via flask` | **Transitiva**: arrastrada como dependencia de Flask (parte sumergida). |

## Analisis distintos
El PR de código no cerró las alertas de Dependabot porque CodeQL y Dependabot analizan categorías distintas. CodeQL revisa vulnerabilidades introducidas en el código fuente, como SQL, comandos, YAML y secretos; por eso se cerró al corregirse `app/reporte_auditoria.py`. Dependabot revisa vulnerabilidades conocidas de los paquetes fijados en `requirements.txt`, así que solo las cerró el PR que actualizó Flask, Jinja2 y Werkzeug. De forma inversa, el PR de Dependabot no cerró las alertas de CodeQL porque no cambió el código vulnerable que esas alertas detectaban.

## Punto de control — divulgación coordinada y CRA

El investigador no debe abrir un Issue público porque revelaría los detalles de la vulnerabilidad a cualquiera antes de que exista una corrección, dando a posibles atacantes información para explotarla. El reporte privado permite al responsable confirmar el hallazgo, conversar con el investigador y coordinar una solución sin divulgar prematuramente los detalles. El borrador del advisory conserva el análisis, los productos y versiones afectados y el crédito al descubridor, pero no se publica todavía.

La obligación de notificación de la CRA se activaría si el fabricante toma conocimiento de una vulnerabilidad que está siendo explotada activamente en un producto, o de un incidente grave que afecte su seguridad, según los supuestos y plazos de la P2. Este simulacro no la activa: la SQL injection ya está corregida, no hay explotación activa ni incidente real, y el GHSA permanece como borrador privado para practicar el proceso.


