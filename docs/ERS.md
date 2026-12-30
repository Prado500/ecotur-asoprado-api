# Documento de Elicitación y Especificación de Requisitos de Software (ERS)

> **Qué es este archivo.** Copia en Markdown del PDF "Documento de Elicitación y Especificación de Requisitos de
> Software v2" (18 páginas), que David entregó a la sesión Mentor el 29 dic 2026 y pidió calcar aquí. El original es
> el PDF; si divergen, gana el PDF. El texto se copia tal cual, con sus fechas y su redacción; solo se restauran las
> tildes que la extracción del PDF separa. No se copian las tres figuras (se deja su pie) ni el índice.

Condensa los resultados de la fase inicial de identificación de requerimientos de software para el proyecto de grado
Ecotur-ASOPRADO. Entregable perteneciente al desarrollo del objetivo 1.

- **Universidad de Ibagué**
- **Autores:** David Alejandro De los Reyes Ostos, María Paula Ramos Carrillo
- **Stakeholder / Asesor Organizacional:** Ing. Juan Guillermo Bahamón Sánchez
- **Fecha:** 09 de marzo de 2026

## 1 Introducción

### 1.1 Propósito

El presente documento tiene como propósito consolidar los requerimientos funcionales y no funcionales elicitados
durante las sesiones de análisis de involucrados realizadas entre febrero y marzo de 2026 con la gerencia, las áreas
internas, turistas potenciales y aliados locales de ASOPRADO. Los requisitos se derivan de los entregables de la
Metodología de Marco Lógico (objetivo específico 1 del trabajo de grado), cuyos hallazgos se condensan en este
documento. Este artefacto sirve como base formal (basada en lineamientos IEEE 830) para el diseño, desarrollo y
construcción del Mínimo Producto Viable (MVP) del ecosistema digital turístico de la organización.

### 1.2 Alcance del Proyecto

El proyecto, denominado de forma preliminar "Ecotur-ASOPRADO", comprende el diseño y despliegue de un prototipo de
aplicativo web/móvil que permita la gestión de un catálogo turístico propio de la organización, habilitando a los
turistas la visualización y reserva de paquetes a travez de internet, y a la administración la gestión del portafolio
y de los usuarios, la consulta centralizada de las reservas y el seguimiento de métricas operativas. Todo esto
desplegado en una infraestructura en la nube que garantice la estabilidad de los sistemas misionales previos de la
entidad.

## 2 Descripción General

### 2.1 Perspectiva del Producto

El sistema es una solución nueva y autónoma que no interferirá con el software contable (SIAPP) actualmente alojado
en el servidor físico de ASOPRADO.

De acuerdo con la especificación formal del Lenguaje Unificado de Modelado (UML) establecida por el Object Management
Group (OMG) [1], un diagrama de casos de uso ilustra las interacciones entre los actores externos (usuarios o
sistemas) y el sistema propuesto, capturando los requisitos funcionales y los límites del sistema desde la
perspectiva del usuario. Esto complementa visualmente las necesidades identificadas durante las sesiones de
elicitación en campo [3].

*Figura 1: Diagrama General de Casos de Uso del Sistema. Fuente: propia.* (No se copia; está en la página 4 del PDF.)

### 2.2 Perfil de Usuarios

El sistema contempla tres roles, organizados en una jerarquía:

- **Turista / Visitante:** Usuario final que busca explorar la oferta de ecoturismo, registrarse y realizar reservas.
  Ejerce privilegios únicamente sobre sí mismo: su propia cuenta y sus propias reservas.
- **Administrador (ASOPRADO):** Personal interno encargado de gestionar el portafolio, consultar las reservas y
  visualizar el rendimiento de los paquetes y las métricas del negocio. En la gestión de usuarios ejerce privilegios
  únicamente sobre los Turistas.
- **Superadministrador (ASOPRADO):** Personal interno con el nivel más alto de la jerarquía. Ejerce privilegios sobre
  los Administradores y sobre los Turistas, y puede crear o activar a otro Superadministrador.

Las historias de usuario dirigidas al Administrador aplican también al Superadministrador.

*Figura 2: Ilustración sobre el funcionamiento del principio de la autenticación por roles con JWT. Fuente: Linkedin.
Tomado y adaptado de: https://bit.ly/4s1UrBU* (No se copia; está en la página 5 del PDF.)

## 3 Requisitos Funcionales (Historias de Usuario)

A continuación se detallan las Historias de Usuario (HU) que conforman el backlog inicial del prototipo y definen el
comportamiento esperado del sistema. Cada historia indica el componente de la matriz de marco lógico al que pertenece
y las actas que la sustentan.

### HU-01: Registro de Usuarios

**Descripción:** Como Visitante/Turista, quiero crear una cuenta en la plataforma utilizando un correo electrónico y
una contraseña segura, para poder acceder al sistema, visualizar el portafolio, y gestionar futuras reservas.

**Criterios de Aceptación:**

- El sistema debe presentar un formulario solicitando nombre completo, correo electrónico válido y contraseña.
- El sistema debe validar que el correo electrónico no se encuentre previamente registrado en la base de datos.
- La contraseña ingresada debe ser encriptada en el Backend antes de ser almacenada por motivos de seguridad.
- Al registrarse exitosamente, el sistema debe asignar por defecto el rol de "Turista" al nuevo usuario.
- El formulario debe exigir la aceptación expresa de la política de tratamiento de datos personales antes de crear la
  cuenta (RNF-01).

**Trazabilidad:** Componente 2 de la matriz de marco lógico (actividad 2.2, acción A4). Acta N.º 5 (puntos 2 y 4) [3].

### HU-02: Autenticación (Login) y Control de Acceso

**Descripción:** Como Usuario Registrado (Superadministrador, Administrador o Turista), quiero iniciar sesión
ingresando mis credenciales, para acceder de forma segura a las funcionalidades correspondientes a mi rol.

**Criterios de Aceptación:**

- El sistema debe verificar que las credenciales coincidan con los registros en la BD.
- Si las credenciales son incorrectas, mostrar mensaje genérico ("Credenciales inválidas") para evitar enumeración.
- Al autenticarse, generar y devolver un Token de sesión seguro (ej. JWT).
- Redirigir al usuario a una interfaz diferente dependiendo de su rol.

**Trazabilidad:** Componente 2 de la matriz de marco lógico (actividad 2.2, acción A4); habilita el acceso por rol al
panel administrativo del Componente 1. Actas N.º 3 (punto 4) y N.º 5 (punto 4) [3].

### HU-03: Exploración del Catálogo Turístico

**Descripción:** Como Turista, quiero visualizar un catálogo interactivo con la oferta de paquetes turísticos, para
conocer los detalles, precios y opciones de Ecotur-ASOPRADO.

**Criterios de Aceptación:**

- Mostrar lista de paquetes activos con imagen, título y precio del paquete completo.
- Al seleccionar, desplegar la vista "Detalle" (disponibilidad, imágenes, descripción, número de personas del
  paquete, botón de reserva).
- La vista "Detalle" debe mostrar las fechas disponibles del paquete y el número de personas para el que está
  definido; una fecha con una reserva vigente no se muestra como disponible.
- Implementar paginación o lazy loading en el Frontend (Flutter) para optimizar datos móviles.

**Trazabilidad:** Componente 2 de la matriz de marco lógico (actividad 2.1, acción A4). Actas N.º 1 (punto 2) y N.º 5
(punto 1) [3].

### HU-04: Creación de Reserva

**Descripción:** Como Turista, quiero reservar pasadías de un paquete turístico para una fecha disponible desde mi
dispositivo móvil o computador, para asegurar mi lugar en la experiencia sin acudir a las instalaciones de ASOPRADO.

**Criterios de Aceptación:**

- Solo un usuario autenticado con rol "Turista" puede reservar; un visitante sin sesión debe ser dirigido al inicio
  de sesión o al registro (HU-01, HU-02).
- Desde el detalle del paquete (HU-03), el Turista debe elegir una de las fechas disponibles; cada paquete y/o
  experiencia de pasadía tiene un número de personas predefinido (una persona, una pareja o un grupo de N), que el
  Turista no elige ni modifica.
- Cada paquete se presta una sola vez por día: el sistema debe rechazar la reserva si el paquete ya tiene una reserva
  vigente ("Pendiente de Pago" o "Confirmada") para esa fecha. Esta regla debe garantizarla la base de datos y no
  solo el código, de modo que ante solicitudes simultáneas se registre una sola reserva.
- Solo deben poder reservarse fechas que cumplan la antelación mínima configurada para el paquete (un día
  calendario, por defecto).
- Al crearse la reserva, el sistema debe registrar de forma automática, sin intervención del personal: turista,
  paquete, fecha del servicio, valor total, fecha de creación y estado "Pendiente de Pago". Toda reserva creada
  cuenta como reserva iniciada para la tasa de conversión (HU-08).
- La reserva pendiente debe retener la fecha del paquete durante un tiempo límite; si el pago (HU-05) no se confirma
  en ese lapso, el sistema debe pasarla a "Cancelada/Liberada" y la fecha debe volver a quedar disponible.
- Tras crear la reserva, el sistema debe dirigir al Turista al Checkout (HU-05) y la reserva debe quedar visible en
  su historial (HU-06).

**Trazabilidad:** Componente 2 de la matriz de marco lógico (actividad 2.2, acción A4); materializa el registro
automático de las reservas de la actividad 1.1. Actas N.º 1 (punto 2), N.º 2 (compromiso 2) y N.º 5 (punto 2) [3].

### HU-05: Pasarela de Pagos (Mock) y Confirmación

**Descripción:** Como Turista, quiero procesar el pago de mi reserva de forma segura, para confirmar definitivamente
mi reserva de la experiencia ecoturística.

**Criterios de Aceptación:**

- El total a pagar es el precio configurable del paquete completo; no se calcula por persona.
- Redirigir a un flujo de Checkout modularizado (preparado para integración futura con Wompi).
- Tras pago exitoso simulado, cambiar estado de reserva de "Pendiente" a "Confirmada" y detener temporizador de
  liberación.

**Trazabilidad:** Componente 2 de la matriz de marco lógico (actividad 2.2, acción A4). Actas N.º 5 (punto 4) y N.º 6
(punto 2) [3].

### HU-06: Historial de Reservas del Turista

**Descripción:** Como Turista, quiero acceder a un panel personal con mi historial de reservas, para hacer
seguimiento a mis próximos viajes y revisar los detalles.

**Criterios de Aceptación:**

- Proveer vista privada mostrando solo reservas asociadas al token (JWT) del usuario.
- Indicar claramente el estado (Pendiente de Pago, Confirmada, o Cancelada/Liberada).

**Trazabilidad:** Componente 2 de la matriz de marco lógico (actividad 2.2, acción A4). Acta N.º 1 (punto 6) [3].

### HU-07: Gestión de Paquetes Turísticos

**Descripción:** Como Administrador de ASOPRADO, quiero crear, actualizar y activar o desactivar los paquetes
turísticos del portafolio, con sus fechas disponibles y su número de personas, para mantener la oferta al día en el
catálogo sin depender de registros dispersos entre las áreas.

**Criterios de Aceptación:**

- Proveer una vista exclusiva para el rol administrador dentro del panel administrativo.
- Permitir crear un paquete con título, tipo de servicio, descripción, precio, número de personas e imagen; el
  título, el precio y el número de personas son obligatorios, y estos dos últimos deben ser mayores que cero. El
  precio corresponde al paquete completo, no a cada persona.
- Permitir programar y modificar las fechas en que el paquete está disponible.
- Permitir configurar la antelación mínima con que puede reservarse el paquete (HU-04).
- Permitir activar y desactivar un paquete: uno inactivo no aparece en el catálogo (HU-03) ni admite nuevas reservas,
  pero conserva sus reservas y su histórico. Los paquetes solo se eliminan de forma lógica, mutando su estado.
- Los cambios deben reflejarse en el catálogo de inmediato, sin intervención técnica.
- Cada creación, modificación, activación o desactivación debe quedar en el registro de auditoría (HU-12).

**Trazabilidad:** Componente 1 de la matriz de marco lógico (actividad 1.1, acción A1). Actas N.º 1 (punto 6), N.º 2
(conclusión 1 y compromiso 2) y N.º 3 (punto 2) [3].

### HU-08: Panel de Control (Dashboard) y Métricas de Negocio

**Descripción:** Como Administrador de ASOPRADO, quiero visualizar métricas de rendimiento de los paquetes
turísticos, para evaluar el interés del público y tomar decisiones.

**Criterios de Aceptación:**

- Proveer vista exclusiva para rol administrador con indicadores gráficos.
- Calcular y mostrar clics/visualizaciones por paquete.
- Calcular la tasa de conversión del portafolio como el cociente entre las reservas confirmadas y las reservas
  iniciadas en la plataforma (indicador IP1 de la matriz de marco lógico), con corte mensual.
- Mostrar por paquete, para un periodo seleccionable, el número de reservas iniciadas y confirmadas y el valor total
  de las confirmadas.

**Trazabilidad:** Componente 3 de la matriz de marco lógico (actividad 3.1, acción A7). Actas N.º 1 (punto 5) y N.º 4
(punto 4) [3].

### HU-09: Consulta del Detalle de Reservas del Turista

**Descripción:** Como Turista, quiero consultar el detalle de cada una de las reservas de mi historial y ubicarlas
por estado o por fecha, para verificar la información de mi viaje (fecha, número de personas y valor pagado) sin
tener que acudir ni comunicarme con las oficinas de ASOPRADO.

**Criterios de Aceptación:**

- Desde el historial (HU-06), al seleccionar una reserva el sistema debe mostrar su detalle: paquete reservado,
  número de personas del paquete, fecha del servicio, valor total, estado, fecha de creación y, si fue pagada, fecha
  y referencia del pago (simulado en el MVP).
- El historial debe presentarse ordenado de la reserva más reciente a la más antigua, distinguiendo las reservas
  próximas de las ya concluidas.
- El Turista debe poder filtrar su historial por estado de la reserva y por rango de fechas del servicio.
- El Backend debe entregar únicamente las reservas cuyo titular coincide con el usuario del token (JWT); la solicitud
  del detalle de una reserva ajena debe responder con un error de autorización o de no encontrado, sin revelar si la
  reserva existe.
- Si el Turista no tiene reservas, o el filtro no arroja resultados, el sistema debe mostrar un mensaje informativo y
  un acceso directo al catálogo (HU-03).
- La consulta es de solo lectura: no modifica el estado ni los datos de la reserva.

**Trazabilidad:** Componente 2 de la matriz de marco lógico (actividad 2.2, acción A4). Actas N.º 1 (punto 6) y N.º 5
(punto 3) [3].

### HU-10: Consulta Centralizada de Paquetes y Reservas (Panel Administrativo)

**Descripción:** Como Administrador de ASOPRADO (personal de Gerencia, Operación o Contabilidad), quiero consultar
desde un único panel la información de los paquetes turísticos y de las reservas de todos los usuarios, para
responder las solicitudes de clientes, aliados y demás áreas sin reunir información dispersa en varias oficinas.

**Criterios de Aceptación:**

- Proveer una vista exclusiva para el rol administrador; el acceso de un usuario con rol "Turista" debe responder con
  un error de autorización.
- Los paquetes y las reservas deben consultarse desde el mismo panel administrativo, en secciones contiguas, sin
  cambiar de aplicación ni volver a iniciar sesión.
- La sección de paquetes debe listar todos los paquetes (activos e inactivos) con título, precio, número de personas,
  estado y número de reservas pendientes, confirmadas y canceladas o liberadas, e indicar el total de paquetes
  activos (indicador IP2 de la matriz de marco lógico).
- Al seleccionar un paquete, el sistema debe mostrar sus reservas ordenadas por fecha del servicio e indicar las
  fechas que ya están tomadas por una reserva vigente.
- La sección de reservas debe listar las reservas de todos los usuarios con: nombre y correo del turista, paquete,
  número de personas del paquete, fecha del servicio, valor total, estado y fecha de creación; el detalle de cada
  reserva debe incluir además la fecha y la referencia del pago.
- El Administrador debe poder buscar por nombre o correo del turista y filtrar por paquete, estado y rango de fechas,
  incluidas las reservas ya concluidas.
- El Backend puede enviar la lista completa de paquetes para el alcance del mínimo producto viable, ya que no se
  proyecta un número que supere los 15 paquetes y/o servicios turísticos dentro del horizonte del TdG. El backend debe
  exponer únicamente los datos personales necesarios para la gestión del servicio (RNF-01).
- La consulta es de solo lectura: no modifica paquetes, reservas ni usuarios.

**Trazabilidad:** Componente 1 de la matriz de marco lógico (actividad 1.2, acción A3). Actas N.º 1 (puntos 3 y 6),
N.º 3 (puntos 2 y 3) y N.º 4 (puntos 1 y 2) [3].

### HU-11: Gestión de Usuarios y Roles

**Descripción:** Como Superadministrador o Administrador de ASOPRADO, quiero crear, consultar, actualizar, activar y
desactivar las cuentas de los usuarios sobre los que mi rol tiene privilegios, para que cada persona acceda
únicamente a las funcionalidades que le corresponden.

**Criterios de Aceptación:**

- Listar los usuarios con nombre, correo, rol y estado (activo o inactivo), con búsqueda por nombre o correo y filtro
  por rol.
- El sistema maneja tres roles: "Superadministrador", "Administrador" y "Turista". El registro público (HU-01) solo
  crea cuentas con rol "Turista"; las cuentas de los otros dos roles solo se crean desde el panel.
- Respetar la jerarquía de roles: el Superadministrador puede crear, modificar, activar y desactivar cuentas de
  Administradores; el Administrador puede modificar, activar y desactivar cuentas de Turistas, pero no crearlas; el
  Turista solo actúa sobre su propia cuenta y sus propias reservas. Los turistas nacen de dos formas: una persona crea
  su cuenta o el equipo técnico crea turistas de prueba para fines de desarrollo.
- Un Superadministrador puede crear o activar la cuenta de otro Superadministrador.
- Ningún usuario puede modificar su propio rol; toda acción fuera de los privilegios del rol debe responder con un
  error de autorización.
- La desactivación no elimina la cuenta: conserva sus reservas y sus registros de auditoría, e impide el inicio de
  sesión (HU-02).
- El sistema debe conservar siempre al menos un Superadministrador activo.
- Las contraseñas no se muestran ni se editan desde este módulo.
- Cada creación, modificación, cambio de rol o desactivación debe quedar en el registro de auditoría (HU-12).

**Trazabilidad:** Componente 1 de la matriz de marco lógico (actividad 1.1, acción A1). Actas N.º 1 (punto 1) y N.º 3
(punto 4) [3].

### HU-12: Registro de Auditoría de Cambios

**Descripción:** Como Administrador de ASOPRADO, quiero consultar un registro de los cambios hechos al portafolio
turístico y a los usuarios, para saber quién modificó qué y cuándo, y sostener la trazabilidad de la información ante
las demás áreas.

**Criterios de Aceptación:**

- Registrar de forma automática cada creación, modificación, activación o desactivación de paquetes (HU-07) y de
  usuarios, incluidos los cambios de rol (HU-11).
- Cada registro debe incluir: usuario que hizo el cambio, fecha y hora, elemento afectado, acción realizada y valores
  anterior y nuevo de los campos modificados.
- No deben almacenarse contraseñas ni tokens en el registro.
- Los registros no pueden editarse ni eliminarse desde la aplicación.
- Permitir la consulta desde el panel administrativo, paginada y con filtros por usuario, tipo de elemento, acción y
  rango de fechas.
- La consulta debe respetar la jerarquía: el Superadministrador ve todos los registros; el Administrador ve los
  cambios al portafolio y a las cuentas de Turistas.

**Trazabilidad:** Componente 1 de la matriz de marco lógico (actividad 1.2, acción A3). Actas N.º 1 (punto 3) y N.º 3
(punto 1) [3].

### 3.1 Trazabilidad con la Matriz de Marco Lógico

Los indicadores de componente de la matriz de marco lógico (IC1, IC2 e IC3) miden el porcentaje de historias de
usuario del backlog inicial aceptadas y desplegadas en producción. A continuación se asocia cada historia con su
componente.

*Cuadro 1: Historias de usuario por componente de la matriz de marco lógico. Fuente: propia.*

| Componente | Historias de usuario | Indicador |
|---|---|---|
| C1. Módulo administrativo de gestión de usuarios y servicios, con registro centralizado y trazabilidad de las reservas | HU-07, HU-10, HU-11, HU-12 | IC1 |
| C2. Portafolio turístico publicado y reservable en línea | HU-01 a HU-06, HU-09 | IC2 |
| C3. Tablero de métricas de demanda y desempeño del portafolio | HU-08 | IC3 |

## 4 Requisitos No Funcionales (Atributos de Calidad)

A partir del análisis cruzado de las sesiones de elicitación, se establecieron los parámetros operativos,
tecnológicos y legales bajo los cuales debe operar el ecosistema digital.

- **RNF-01 (Seguridad y Normatividad):** El ecosistema debe incluir un apartado visible de "Términos, Condiciones y
  Políticas de Privacidad" que adapte los manuales físicos de la entidad al cumplimiento de la Ley 1581 de 2012
  (Protección de Datos Personales en Colombia).
- **RNF-02 (Accesibilidad Multiplataforma):** El Frontend debe ser diseñado bajo un enfoque responsivo (Single
  Codebase), dando prioridad a dispositivos móviles, pero siendo funcional en navegadores web de escritorio.
- **RNF-03 (Arquitectura e Infraestructura):** Debido a las limitaciones físicas de la infraestructura de TI actual
  en ASOPRADO, el ecosistema debe ser desplegado en una infraestructura en la nube (Microsoft Azure) para aislar la
  carga y evitar riesgos al software contable SIAPP.

  Según el Software Engineering Institute (SEI) de la Universidad Carnegie Mellon [2], la arquitectura de software
  comprende las estructuras del sistema, compuestas por elementos de software y sus relaciones formales. Un diagrama
  de arquitectura en la nube permite visualizar esta distribución tecnológica, justificando formalmente decisiones
  como el aislamiento de servicios para garantizar atributos de calidad críticos como la disponibilidad y
  escalabilidad definidos con la organización [3].

  *Figura 3: Esquema de Infraestructura y Despliegue en la Nube. Fuente: propia.* (No se copia; está en la página 15
  del PDF.)
- **RNF-04 (Escalabilidad y Rendimiento):** Para soportar una carga transaccional inicial de decenas a cientos de
  usuarios concurrentes, el Backend debe ser construido soportando peticiones asíncronas no bloqueantes.
- **RNF-05 (Integración Financiera):** El código fuente debe quedar estructurado mediante patrones modulares que
  permitan una futura integración fluida con la pasarela de pagos Wompi (Bancolombia), preferida por la gerencia.
- **RNF-06 (Diseño Visual - UI):** El diseño debe priorizar la atracción visual utilizando una paleta moderna que
  integre tonos del ecoturismo y recurso hídrico (verdes y azules), contrastados con colores cálidos (naranjas o
  rojos) para llamados a la acción (CTA).
- **RNF-07 (Experiencia de Usuario - UX):** El tono de comunicación y navegación debe transmitir una experiencia
  digital centrada en la "aventura y el agroturismo accesible", posicionando el portafolio turístico de la
  organización de manera atractiva.

## 5 Definición de Terminado (DoD) – Versión 1.0 (Propuesta Inicial)

A partir del levantamiento de información realizado, el equipo de desarrollo propone la siguiente Definición de
Terminado (DoD v1) como estándar de calidad inicial para los incrementos del producto. Esta propuesta queda sujeta a
revisión y aprobación formal con la gerencia durante la reunión de planificación de la Iteración 1 (Sprint Planning).

Una historia de usuario se considera terminada únicamente cuando cumple todos los criterios de la Tabla 2.

*Cuadro 2: Definición de Terminado, versión 1 (DoD v1), vigente desde la iteración 1. Fuente: propia.*

| Criterio | Cómo se verifica |
|---|---|
| Código integrado en la rama de integración (`develop`) | Merge en `develop` con trazabilidad verificable en el historial de commits |
| Endpoints nuevos documentados en Swagger, si la HU tiene backend | El endpoint aparece en Swagger |
| Criterios de aceptación verificados por el equipo con prueba manual en local, antes de la revisión | Marca en la tarjeta del Backlog |
| Al menos un integrante puede explicar qué hace el código asistido por IA y por qué se resolvió así | Una línea en la tarjeta o en el commit |

## Referencias

[1] Object Management Group (OMG), *OMG Unified Modeling Language (OMG UML) Version 2.5.1*, Dic. 2017. [En línea].
Disponible en: https://www.omg.org/spec/UML/2.5.1/PDF

[2] Software Engineering Institute (SEI), *Software Architecture*, Carnegie Mellon University. [En línea]. Disponible
en: https://resources.sei.cmu.edu/library/

[3] D. A. De los Reyes Ostos y M. P. Ramos Carrillo, *Sesiones de Elicitación de Requisitos: Proyecto
Ecotur-ASOPRADO*, Actas de reunión N.º 1 a N.º 6 (gerencia, áreas de Conservación, Operación y Contable, turistas
potenciales y aliados locales), ASOPRADO, Prado, Tolima, Colombia, 27 feb. – 06 mar. 2026.

[4] K. Schwaber y J. Sutherland, *The Scrum Guide: The Definitive Guide to Scrum: The Rules of the Game*, Nov. 2020.
[En línea]. Disponible en: https://scrumguides.org/scrum-guide.html
