# Historias de usuario — Sistema Contable (para Jira)

Proyecto Jira sugerido: **SCQA**. Crea un Epic **"Pruebas automatizadas Sistema Contable"** y,
dentro, una *Story* por cada bloque. En cada Story:

- **Resumen** → el título.
- **Descripción** → el texto "Como / Quiero / Para" + los criterios.
- **Etiquetas** → `selenium`, `login` o `crud`.
- Opcional: crea una subtarea o *Test* por cada caso TC-xx con su enlace al test en GitHub.

---

## HU-01 — Inicio de sesión

**Como** usuario registrado del Sistema Contable
**quiero** iniciar sesión con mi email y mi contraseña
**para** acceder a las funciones que mi rol permite.

**Criterios de aceptación**
1. Dado un usuario activo, cuando ingresa email y contraseña correctos y pulsa *Entrar*, entonces ve el Plan de cuentas y su nombre y rol en la cabecera.
2. El email no distingue mayúsculas de minúsculas (`USUARIO@DOMINIO.COM` = `usuario@dominio.com`).
3. Se aceptan contraseñas de entre 8 y 72 caracteres.
4. Al pulsar *Salir*, la sesión se cierra y vuelve la pantalla de login.

**Criterios de rechazo**
1. Si la contraseña es incorrecta o el email no existe, se muestra *"Email o contraseña incorrectos"* y no se entra.
2. Si el email o la contraseña están vacíos, el formulario no se envía.
3. Si el email no tiene formato válido (sin `@`), el formulario no se envía.
4. Una contraseña a la que le falte un carácter (7 de 8) es rechazada.

**Casos automatizados:** TC-01, TC-02 (feliz) · TC-03, TC-04, TC-05 (negativas) · TC-06, TC-07, TC-08 (límites)

---

## HU-02 — Crear cuenta contable

**Como** contador o administrador
**quiero** crear cuentas en el plan de cuentas, como raíz o como subcuenta
**para** organizar la contabilidad de la empresa.

**Criterios de aceptación**
1. Dado que pulso *Nueva cuenta* y lleno código, nombre y tipo, cuando pulso *Crear cuenta*, entonces la cuenta aparece en el plan.
2. La naturaleza se asigna sola según el tipo (activo/gasto/costo → deudora; pasivo/patrimonio/ingreso → acreedora).
3. Si elijo una cuenta padre, la nueva aparece debajo, con sangría, y el padre pasa a *sumaria*.
4. Se aceptan códigos de 1 a 20 caracteres y nombres de 1 a 150 caracteres.

**Criterios de rechazo**
1. Sin código o sin nombre, el formulario no se envía.
2. Si el código ya existe, se muestra *"Ya existe una cuenta con el código '…'"* y no se crea.
3. Un código de 21 caracteres o un nombre de 151 se rechazan con un mensaje que indica el campo y el máximo.

**Casos automatizados:** TC-09, TC-10 (feliz) · TC-11, TC-12 (negativas) · TC-13, TC-14 (límites)

---

## HU-03 — Consultar el plan de cuentas

**Como** usuario con sesión iniciada (admin, contador o lector)
**quiero** ver el plan de cuentas en forma de árbol
**para** conocer la estructura contable y entrar al libro mayor de cada cuenta.

**Criterios de aceptación**
1. Las cuentas se muestran en árbol: cada hija debajo de su padre y con más sangría.
2. Cada fila muestra código, nombre, tipo, naturaleza y uso (*detalle* o *sumaria*).
3. *Ver mayor* en una cuenta de detalle abre su libro mayor.
4. El árbol se puede plegar y desplegar con la flecha (▾ / ▸), ocultando todos los niveles inferiores.
5. Códigos de 20 caracteres y nombres de 150 se muestran completos.

**Criterios de rechazo**
1. Sin sesión iniciada, entrar a `/cuentas` muestra el login y no las cuentas.
2. Un token inválido guardado en el navegador se descarta y se pide iniciar sesión.
3. Un usuario con rol *lector* no ve los botones *Nueva cuenta*, *Editar* ni *Eliminar*.

**Casos automatizados:** TC-15, TC-16 (feliz) · TC-17, TC-18, TC-19 (negativas) · TC-20, TC-21 (límites)

---

## HU-04 — Editar cuenta contable

**Como** contador o administrador
**quiero** modificar el código, nombre, descripción y estado de una cuenta
**para** corregir errores o desactivar cuentas que ya no se usan.

**Criterios de aceptación**
1. Dado que pulso *Editar* en una cuenta, cuando cambio nombre o descripción y pulso *Guardar*, entonces los cambios se ven en la tabla y quedan guardados.
2. Al desmarcar *Activa*, la cuenta muestra la etiqueta *inactiva*.
3. Al pulsar *Cancelar* el formulario se cierra sin guardar nada.
4. Se acepta un nombre de exactamente 150 caracteres y un código de exactamente 20.

**Criterios de rechazo**
1. Con el nombre vacío no se puede guardar.
2. Si el nuevo código ya lo usa otra cuenta, se muestra *"Conflicto al actualizar la cuenta (código duplicado)"*.
3. Un nombre de 151 o un código de 21 caracteres se rechazan y la cuenta queda como estaba.

**Casos automatizados:** TC-22, TC-23 (feliz) · TC-24, TC-25, TC-26 (negativas) · TC-27, TC-28, TC-29 (límites)

---

## HU-05 — Eliminar cuenta contable

**Como** contador o administrador
**quiero** eliminar cuentas que se crearon por error
**para** mantener el plan de cuentas limpio.

**Criterios de aceptación**
1. Al pulsar *Eliminar* se pide confirmación mostrando el código y el nombre de la cuenta.
2. Si confirmo, la cuenta desaparece del plan y de la base de datos.
3. Una cuenta padre se puede eliminar cuando ya no le queda ninguna hija (0 hijas).
4. Se puede eliminar una cuenta con código de 20 y nombre de 150 caracteres.

**Criterios de rechazo**
1. Si cancelo la confirmación, la cuenta no se elimina.
2. Una cuenta con al menos una hija no se elimina y se muestra *"La cuenta '…' tiene cuentas hijas y no puede eliminarse"*.
3. Una cuenta con movimientos contables no se elimina.

**Casos automatizados:** TC-30 (feliz) · TC-31, TC-32 (negativas) · TC-33, TC-34 (límites)
