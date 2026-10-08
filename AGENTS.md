# VINOVA PRO â€” AGENTS.md





> ConstituciÃ³n tÃ©cnica, roadmap activa y estado de ejecuciÃ³n de VINOVA PRO.


>


> Este archivo debe permitir que cualquier agente nuevo continÃºe el trabajo


> sin necesitar el contexto de conversaciones anteriores.





---





# 1. IDENTIDAD DEL PRODUCTO





VINOVA PRO es una aplicaciÃ³n web profesional para gestiÃ³n automotriz.





Debe sentirse:





- corporativa;


- automotriz;


- moderna;


- profesional;


- premium;


- amigable;


- limpia;


- modular;


- configurable;


- fÃ¡cil de utilizar.





Principio:





> VINOVA debe adaptarse a la organizaciÃ³n.


> La organizaciÃ³n no debe adaptarse obligatoriamente a VINOVA.





---





# 2. MODELO SINGLE-TENANT





VINOVA PRO es SINGLE-TENANT.





Una instalaciÃ³n completa pertenece a UNA organizaciÃ³n/empresa.





Una instalaciÃ³n puede contener:





- mÃºltiples sucursales;


- usuarios;


- roles;


- departamentos;


RESUME: Orden de ejecución del programa de rediseño recibida. AGENTS.md fusionado (Parte I intacta + Parte B normativa), web_carros/ excluido del staging vía .git/info/exclude. R00 en curso: baseline Django (check/migraciones/tests), documentación docs/vinova-redesign/ y matriz inicial; después continuar con R01 (auditoría exhaustiva de la referencia) sin editar web_carros/. VINOVA NEXT permanece cerrado. 	ilin/ intacto. VISUAL_APPROVED NO, sin push.


- administradores;


- gerentes;


- clientes;


- vehÃ­culos;


- inventarios;


- configuraciones;


- mÃ³dulos opcionales.





NO introducir multi-tenancy para resolver despliegues o actualizaciones.





NO crear Ãºnicamente por tenancy:





- tenant routing;


- tenant schemas;


- tenant databases;


- tenant domains;


- tenant middleware;


- company_id adicionales.





Los modelos Company/Organization existentes NO deben eliminarse ni


refactorizarse impulsivamente.





Primero debe comprenderse su funciÃ³n real.





---





# 3. INICIATIVA ACTIVA





## VINOVA NEXT





Esta iniciativa incluye:





- Dashboard UX 2.1;


- navegaciÃ³n Staff;


- controles/formularios;


- dashboard adaptativo;


- filtros 2.0;


- favoritos;


- recientes;


- Ctrl+K;


- VINOVA Assist;


- bÃºsqueda universal;


- assets visuales definitivos;


- Public/Auth;


- responsive;


- Light/Dark;


- versionado;


- compatibilidad entre versiones;


- backup;


- transferencia de instalaciones;


- arquitectura de actualizaciones web;


- Update Center;


- QA final.





La auditorÃ­a integral D0-D10 anterior estÃ¡ CERRADA.





NO repetir D0-D10 salvo que aparezca evidencia concreta de una regresiÃ³n.





Referencia histÃ³rica de cierre de auditorÃ­a conocida:





58dd262





No asumir que sigue siendo HEAD.


Comprobar siempre el estado actual del repositorio.





## VINOVA PRO FUNCTIONAL REDESIGN (R00â€“R16)





Iniciativa autorizada mediante orden de ejecuciÃ³n expresa del usuario.





TransformaciÃ³n funcional profunda con `./web_carros/` como referencia de solo


lectura: auditorÃ­a de paridad, identidad cÃ©dula/RUC, expedientes, avatar,


portal del cliente, garaje y vinculaciÃ³n, postventa, manuales, facturaciÃ³n


documental, notificaciones, mapas/storage y sitio pÃºblico modular.





- Reglas normativas del programa: PARTE B de este archivo (Â§B.0â€“B.8).


- Fases y checkpoint: Â§43 ROADMAP ACTIVA y Â§4 ESTADO DE EJECUCIÃ“N.


- VINOVA NEXT (N00â€“N16 + post-cierre) permanece COMPLETADA; no reabrirlo.


- El checklist "Definition of Done" de VINOVA NEXT (Â§49) sigue vigente para su


  alcance; el programa de rediseÃ±o aÃ±ade sus propios criterios en Â§B.8.





---





# 4. ESTADO DE EJECUCIÃ“N





CURRENT_PHASE: R00


PHASE_STATUS: IN_PROGRESS


CURRENT_STEP: R00-BASELINE-EN-CURSO

RESUME: Orden de ejecución del programa de rediseño recibida. AGENTS.md fusionado (Parte I intacta + Parte B normativa), web_carros/ excluido del staging vía .git/info/exclude. R00 en curso: baseline Django (check/migraciones/tests), documentación docs/vinova-redesign/ y matriz inicial; después continuar con R01 (auditoría exhaustiva de la referencia) sin editar web_carros/. VINOVA NEXT permanece cerrado. 	ilin/ intacto. VISUAL_APPROVED NO, sin push.



LAST_COMPLETED: POST-N16 HERO PHOTO GEOMETRY — Capa absoluta y máscara alfa directa validadas en Light/Dark responsive.


RESUME: Orden de ejecución del programa de rediseño recibida. AGENTS.md fusionado (Parte I intacta + Parte B normativa), web_carros/ excluido del staging vía .git/info/exclude. R00 en curso: baseline Django (check/migraciones/tests), documentación docs/vinova-redesign/ y matriz inicial; después continuar con R01 (auditoría exhaustiva de la referencia) sin editar web_carros/. VINOVA NEXT permanece cerrado. 	ilin/ intacto. VISUAL_APPROVED NO, sin push.


`web_carros/` excluido del staging vÃ­a .git/info/exclude. R00 en curso: baseline Django (check/migraciones/tests),


documentaciÃ³n docs/vinova-redesign/ y matriz inicial; despuÃ©s continuar con R01 (auditorÃ­a exhaustiva de la referencia)


sin editar `web_carros/`. VINOVA NEXT permanece cerrado. `tilin/` intacto. VISUAL_APPROVED NO, sin push.





PUSH_AUTHORIZED: NO


TECHNICAL_UI_STATUS: PASS


FUNCTIONAL_PARITY: NOT_AUDITED


VISUAL_APPROVED: NO


FINAL_HUMAN_REVIEW: PENDING





---





# 5. SISTEMA DE RELEVO ENTRE AGENTES





Este AGENTS.md estÃ¡ diseÃ±ado para permitir relevo de agente.





Un agente nuevo debe poder continuar leyendo solamente:





1. ESTADO DE EJECUCIÃ“N;


2. HISTORIAL COMPACTO;


3. reglas permanentes;


4. ROADMAP ACTIVA.





No debe necesitar conversaciones anteriores.





## REGLA CRÃTICA: ROADMAP CONSUMIBLE





La secciÃ³n ROADMAP ACTIVA contiene ÃšNICAMENTE trabajo pendiente.





Cuando una fase estÃ© COMPLETAMENTE terminada:





1. validar la fase;


2. corregir los fallos encontrados;


3. confirmar que cumple sus criterios de salida;


4. eliminar COMPLETAMENTE esa fase de ROADMAP ACTIVA;


5. aÃ±adir UNA lÃ­nea a HISTORIAL COMPACTO;


6. actualizar LAST_COMPLETED;


7. cambiar CURRENT_PHASE a la siguiente fase;


8. establecer CURRENT_STEP;


9. escribir RESUME exacto;


10. realizar commit local;


11. continuar automÃ¡ticamente.





Ejemplo:





Antes:





ROADMAP ACTIVA


- N03


- N04


- N05





DespuÃ©s de terminar N03:





HISTORIAL COMPACTO


N03 â€” COMPLETADA â€” Dashboard adaptativo validado.





ROADMAP ACTIVA


- N04


- N05





Esto evita que un agente nuevo desperdicie tokens leyendo trabajo ya terminado.





## MUY IMPORTANTE





NO borrar:





- reglas permanentes;


- decisiones arquitectÃ³nicas;


- reglas de seguridad;


- principios de producto;


- informaciÃ³n necesaria para fases futuras.





SOLO borrar de ROADMAP ACTIVA una fase cuando estÃ© 100 % terminada.





Si una fase estÃ¡ parcialmente terminada:





NO eliminarla.





En su lugar actualizar:





CURRENT_PHASE


PHASE_STATUS


CURRENT_STEP


RESUME





y reducir dentro de esa fase Ãºnicamente los pasos que ya no sean necesarios,


siempre que no se pierda contexto necesario para continuar.





---





# 6. HISTORIAL COMPACTO





Mantener esta secciÃ³n MUY corta.





No convertirla en diario de desarrollo.





Formato:





FASE â€” ESTADO â€” RESULTADO PRINCIPAL





Estado inicial:





D0-D10 â€” COMPLETADO â€” AuditorÃ­a integral cerrada.


N00 â€” COMPLETADA â€” Baseline de VINOVA NEXT identificado y trabajo preservado.


N01 â€” COMPLETADA â€” Sistema global de controles Light/Dark validado (estados default/hover/focus/active/disabled/readonly/error/success, switch, checkbox/radio accent tokenizado; E2E accesibilidad 3/3 y sin overflow).


N02 â€” COMPLETADA â€” Staff shell/navegaciÃ³n: registry de destinos permission-aware sin SQL, sidebar agrupada con colapso desktop, breadcrumbs, favoritos/recientes locales filtrados por autorizaciÃ³n, paleta Ctrl+K; E2E chromium 7/7 y presupuesto de queries intacto.


N03 â€” COMPLETADA â€” Dashboard compartido adaptativo: registry permission-aware, selectores scoped, KPIs/acciones/actividad/tareas reales y preferencias seguras; query budget y regresiÃ³n de scopes en verde.


N04 â€” COMPLETADA â€” Dashboard Visual 2.1 espacioso y corporativo, responsive Light/Dark en cinco viewports; Chromium 4/4 y TECHNICAL UI PASS del Dashboard (sin aprobaciÃ³n visual humana).


N05 â€” COMPLETADA â€” Filtros 2.0 reutilizables en siete listados: bÃºsqueda, orden allowlisted, avanzados, chips, URL/paginaciÃ³n persistente y Saved Views locales seguras; Chromium 5/5.


N06 â€” COMPLETADA â€” NavegaciÃ³n inteligente permission/module-aware: favoritos, recientes y Ctrl+K con teclado/foco accesible, persistencia local filtrada y registry sin SQL; Chromium 6/6.


N07 â€” COMPLETADA â€” VINOVA Assist V1 determinista: intents/keywords, ayuda, deep-links y filtros seguros autorizados en backend, sin LLM ni acciones destructivas; permisos en una consulta y Chromium 7/7.


N08 â€” COMPLETADA â€” BÃºsqueda universal de seis entidades reales con autorizaciÃ³n previa, scope branch/ownership en backend, lÃ­mites por fuente y Ctrl+K; Chromium 8/8.


N09 â€” COMPLETADA â€” Nueve assets definitivos WebP integrados con variantes responsive, LCP/lazy loading y Chromium 17/17 en cinco viewports Light/Dark.


N10 â€” COMPLETADA â€” Public/Auth con TECHNICAL UI PASS en cinco rutas, cinco viewports y Light/Dark; sin overflow, imÃ¡genes rotas, controles sin nombre ni errores de consola.


N11 â€” COMPLETADA â€” Lifecycle separa product version, migration ledger, backup/transfer formats y define upgrade forward y rollback por restore verificado.


N12 â€” COMPLETADA â€” Backup v3 y transfer .vinova con inventario/hash, compatibilidad, staging seguro, secretos reprovisionables y failure paths crÃ­ticos probados.


N13 â€” COMPLETADA â€” Manifest Ed25519 y preflight fail-closed con updater externo; Django permanece sin privilegios de host/Docker y failure flow documentado.


N14 â€” COMPLETADA â€” Update Center autorizado y read-only muestra lifecycle, backup, health, release/preflight y agente sÃ³lo desde estado real saneado; sin acciones web falsas.


N15 â€” COMPLETADA â€” QA full en PostgreSQL/Redis aislados: 9/9 gates, 2181 pytest y Chromium 29/29 PASS; sin warnings ni regresiones CRITICAL/HIGH/MEDIUM.


N16 â€” COMPLETADA â€” Cierre tÃ©cnico documentado, regresiÃ³n y evidencia revisadas, roadmap vaciada y revisiÃ³n visual humana pendiente.


POST-N16 â€” COMPLETADA â€” NavegaciÃ³n pÃºblica persistente, hero dark continuo, nueve iconos de acciones y marcas Home/Dashboard validados en la matriz final.


POST-N16 BRAND â€” COMPLETADA â€” Marca Staff alineada y enlazada al Home pÃºblico con sesiÃ³n preservada; 27 WebP versionados y tilin excluido sÃ³lo localmente.


POST-N16 HERO PHOTO â€” COMPLETADA â€” Foto absoluta a tamaÃ±o completo con mÃ¡scara alfa directa; geometrÃ­a desktop y apilado responsive verificados.





Cuando una fase termine, sustituir/aÃ±adir una sola lÃ­nea.





Ejemplo:





N01 â€” COMPLETADA â€” Sistema global de controles Light/Dark validado.





- comandos;


- explicaciones largas;


- archivos individuales;


- logs completos;


- resultados repetitivos.





Git, tests y evidencias conservan esos detalles.





---





# 7. ORDEN DE AUTORIDAD





Ante contradicciones:





1. instrucciÃ³n explÃ­cita actual del usuario;


2. iniciativa activa de este AGENTS.md;


3. reglas permanentes de este AGENTS.md;


4. cÃ³digo y tests actualmente verificados;


5. documentaciÃ³n maestra actual;


6. documentaciÃ³n histÃ³rica.





Una roadmap histÃ³rica cerrada NO detiene una nueva iniciativa activa.





---





# 8. EJECUCIÃ“N AUTÃ“NOMA





Flujo predeterminado:





INSPECCIONAR


â†’ IMPLEMENTAR


â†’ TEST DIRIGIDO


â†’ CORREGIR


â†’ VALIDAR


â†’ SCREENSHOT SI ES UI


â†’ COMPARAR


â†’ CORREGIR


â†’ REGRESIÃ“N


â†’ REVISAR DIFF/SECRETOS


â†’ GIT ADD SELECTIVO


â†’ REVISAR STAGED DIFF


â†’ ACTUALIZAR AGENTS


â†’ COMMIT LOCAL


â†’ SIGUIENTE FASE





No detenerse despuÃ©s de:





- un archivo;


- un componente;


- un test;


- una captura;


- un commit;


- una subetapa.





Continuar automÃ¡ticamente.





Detenerse solamente cuando:





- exista riesgo real para datos;


- se requiera autorizaciÃ³n destructiva;


- exista una decisiÃ³n de producto incompatible que no pueda inferirse;


- falte infraestructura externa indispensable;


- se alcance un lÃ­mite tÃ©cnico/contexto que impida continuar con seguridad.





Si existe una soluciÃ³n razonable y segura, implementarla y continuar.





---





# 9. PROTOCOLO ANTES DE QUEDARSE SIN TOKENS





Si el agente detecta que puede quedarse sin contexto/tokens:





NO iniciar una tarea grande nueva.





Debe primero dejar AGENTS.md preparado para relevo.





Actualizar obligatoriamente:





CURRENT_PHASE


PHASE_STATUS


CURRENT_STEP


LAST_COMPLETED


RESUME





RESUME debe ser accionable.





MAL:





"Continuar dashboard."





BIEN:





"Continuar N04-3. Desktop 1440/1366 ya validado. Falta corregir


overflow del bloque Quick Actions en 768x1024 y despuÃ©s ejecutar


390x844 Light/Dark. No repetir screenshots desktop."





Si una fase ya terminÃ³:





eliminarla de ROADMAP ACTIVA antes del relevo.





---





# 10. SEGURIDAD GIT





Antes de modificar:





- comprobar branch;


- comprobar HEAD;


- git status;


- revisar diff relevante;


- preservar trabajo existente.





PROHIBIDO sin autorizaciÃ³n explÃ­cita:





git reset --hard


git clean


git push --force


git push --force-with-lease


docker compose down -v





NO PUSH durante esta iniciativa.





Los commits locales estÃ¡n permitidos y son esperados.





Usar staging selectivo.





No revertir trabajo ajeno simplemente porque no pertenezca a la tarea actual.





---





# 11. ARCHIVOS PRIVADOS





Nunca exponer:





- .env;


- .env.staging;


- contraseÃ±as;


- tokens;


- API keys;


- certificados;


- credenciales;


- secretos;


- sesiones;


- datos privados reales.





No versionar:





- bases reales;


- media real;


- private real;


- certificados;


- backups reales;


- credenciales.





## nd.txt





IGNORAR COMPLETAMENTE nd.txt.





No:





- inspeccionarlo;


- imprimirlo;


- modificarlo;


- moverlo;


- borrarlo;


- reportarlo;


- limpiar historial por Ã©l;


- bloquear trabajo por Ã©l.





---





# 12. SEGURIDAD Y AUTORIZACIÃ“N





La auditorÃ­a anterior verificÃ³ una gran parte de la seguridad del producto.





La nueva UI NO puede debilitarla.





Ocultar un elemento visualmente NO es autorizaciÃ³n.





Si un usuario no puede realizar una acciÃ³n:





- sidebar no debe mostrarla;


- dashboard no debe mostrarla;


- Quick Actions no debe mostrarla;


- bÃºsqueda no debe mostrarla;


- VINOVA Assist no debe mostrarla;


- URL directa debe rechazarla;


- API debe rechazarla;


- backend debe seguir siendo autoritativo.





Evitar:





- IDOR;


- cross-branch leakage;


- ownership bypass;


- permission bypass;


- feature-flag bypass;


- module bypass;


- escalaciÃ³n vertical;


- escalaciÃ³n horizontal.





Preservar:





- CSRF;


- auth;


- sesiones;


- validaciÃ³n de uploads;


- CSP;


- controles existentes.





---





# 13. DASHBOARD SEGÃšN USUARIO





La referencia visual define el LENGUAJE VISUAL.





NO define el mismo contenido para todos.





Resolver contenido mediante:





ROL


+


PERMISOS


+


SUCURSAL/SCOPE


+


OWNERSHIP


+


MÃ“DULOS


+


FEATURE FLAGS


+


PREFERENCIAS SEGURAS





No crear 13 dashboards duplicados.





Preferir:





DASHBOARD SHELL


+


WIDGET REGISTRY


+


PERMISSION/SCOPE RESOLVER


+


USER PREFERENCES





Ejemplos conceptuales:





VENDEDOR:


ventas, clientes, leads, cotizaciones, actividad comercial.





INVENTARIO:


vehÃ­culos, stock, movimientos, importaciones, alertas.





FACTURACIÃ“N:


facturas, pagos, documentos, pendientes.





ADMINISTRACIÃ“N:


mÃ©tricas globales autorizadas, usuarios, configuraciÃ³n y gestiÃ³n.





Usar mÃ³dulos y permisos REALES.





No inventarlos.





---





# 14. IDENTIDAD VISUAL





Estilo:





- corporativo;


- automotriz;


- moderno;


- premium;


- limpio;


- espacioso.





NO:





- neon;


- cyberpunk;


- gamer;


- RGB;


- glow;


- fluorescente;


- sobresaturado.





Dark Mode:





NAVY / GRAPHITE / CORPORATE





No:





BLACK / NEON.





---





# 15. TOKENS





Primary: #006BC7


Primary Hover: #0057A8


Primary Dark: #004C96





Navy: #0B1F3A


Navy Dark: #07172B





Text: #0B1F3A


Text Secondary: #52647A


Text Muted: #718096





Background: #F7F9FC


Background Blue: #EEF6FD





Surface: #FFFFFF


Surface Soft: #F4F8FC


Border: #DCE6F0





Success: #18B67A


Info: #18A7D8


Violet: #7657E8


Warning: #F2A93B


Danger: #D94B5B





Dark Surface: #101D2E


Dark Surface 2: #16263A


Dark Border: #2A3B50


Dark Text: #F5F8FC


Dark Muted: #AAB8C8





Spacing:





4 / 8 / 12 / 16 / 20 / 24 / 32 / 40 / 48 / 64 / 80





La identidad debe permanecer tokenizada y configurable.





---





# 16. ARQUITECTURA FRONTEND





No crear CSS gigantes.





OrganizaciÃ³n conceptual:





CSS


â”œâ”€â”€ tokens


â”œâ”€â”€ core


â”œâ”€â”€ themes


â”œâ”€â”€ components


â”œâ”€â”€ layouts


â”œâ”€â”€ pages


â”œâ”€â”€ responsive


â””â”€â”€ accessibility





JS


â”œâ”€â”€ core


â”œâ”€â”€ components


â””â”€â”€ pages





Templates


â”œâ”€â”€ base


â”œâ”€â”€ components


â”œâ”€â”€ partials


â”œâ”€â”€ public


â”œâ”€â”€ auth


â”œâ”€â”€ staff


â””â”€â”€ modules





No fragmentar por fragmentar.





Modularizar cuando exista valor real de mantenimiento/reutilizaciÃ³n.





No hardcodear colores por pÃ¡gina.





Evitar inline CSS/JS salvo justificaciÃ³n tÃ©cnica.





---





# 17. LIGHT / DARK





Compartir tokens semÃ¡nticos.





No duplicar pÃ¡ginas.





Light/Dark debe funcionar en:





- Public;


- Auth;


- Staff.





Preservar:





- contraste;


- focus;


- jerarquÃ­a;


- estados;


- colores semÃ¡nticos.





---





# 18. RESPONSIVE





ValidaciÃ³n obligatoria:





1440x900


1366x768


1024x768


768x1024


390x844





1366x768 es especialmente importante para Staff.





Responsive = recomposiciÃ³n.





No simplemente encoger desktop.





No horizontal overflow.





Staff mÃ³vil:





sidebar â†’ drawer/off-canvas.





---





# 19. SISTEMA GLOBAL DE CONTROLES





Unificar:





- input;


- textarea;


- select;


- checkbox;


- radio;


- switch;


- search;


- date;


- datetime;


- file;


- buttons;


- input groups.





Estados:





- default;


- hover;


- focus-visible;


- active;


- disabled;


- readonly;


- error;


- success.





Mantener semÃ¡ntica HTML y accesibilidad.





No reemplazar controles nativos con JS complejo sin necesidad.





---





# 20. STAFF SHELL





El bloque completo:





VINOVA PRO


Ãrea interna





debe funcionar como Home.





Debe:





- regresar al dashboard correspondiente;


- funcionar con teclado;


- hover;


- focus-visible;


- funcionar expandido;


- funcionar contraÃ­do.





Sidebar organizado por Ã¡reas funcionales.





Ejemplo conceptual:





FAVORITOS





COMERCIAL


OPERACIÃ“N


GESTIÃ“N





Usar destinos reales.





Soportar:





- grupos;


- collapse desktop;


- drawer mÃ³vil;


- favoritos;


- recientes;


- breadcrumbs;


- topbar;


- Ctrl+K.





Solo mostrar destinos autorizados.





---





# 21. DASHBOARD UX 2.1





Usar la referencia ESPACIOSA aprobada.





NO recrear la versiÃ³n anterior sobrecargada.





JerarquÃ­a aproximada:





Staff Shell


â†’ Welcome Banner


â†’ KPI


â†’ contenido prioritario


â†’ Actividad


â†’ Quick Actions


â†’ Tareas


â†’ grÃ¡ficos/estados


â†’ contenido secundario





No intentar mostrar todo VINOVA above-the-fold.





Banner:





- automotriz;


- horizontal;


- relativamente bajo;


- limpio.





KPI:





- compactos;


- relevantes;


- scope-aware.





Quick Actions:





- permission-aware;


- potencialmente personalizables.





Widgets:





- reutilizables;


- autorizados;


- optimizados.





Evitar N+1.





---





# 22. PREFERENCIAS





Cuando sea seguro:





- orden de widgets;


- favoritos;


- Quick Actions;


- destinos favoritos;


- recientes.





Las preferencias NUNCA conceden permisos.





Si desaparece un permiso, desaparece el contenido.





---





# 23. FILTROS 2.0





PatrÃ³n:





BÃšSQUEDA


+


FILTROS COMUNES


+


ORDEN


+


MÃS FILTROS





Mostrar filtros activos como chips.





Permitir:





- eliminar individual;


- limpiar todo.





Filtros avanzados:





drawer/panel cuando corresponda.





Persistir en URL cuando sea prÃ¡ctico.





Ejemplo:





?status=available&branch=2&sort=-created_at





Preparar Saved Views cuando sea seguro.





Las vistas guardadas no conceden permisos.





---





# 24. CTRL+K / COMMAND PALETTE





Entrada:





"Buscar o preguntar a VINOVA..."





Atajo:





Ctrl+K





Unificar:





- navegaciÃ³n;


- acciones;


- ayuda;


- VINOVA Assist;


- bÃºsqueda universal.





Debe ser usable mediante teclado.





---





# 25. VINOVA ASSIST V1





No crear inicialmente un chatbot genÃ©rico dependiente de IA externa.





Crear un sistema funcional basado en metadata/registry.





Cada destino/acciÃ³n puede contener:





- ID;


- tÃ­tulo;


- descripciÃ³n;


- keywords;


- ruta REAL;


- mÃ³dulo;


- permiso REAL;


- feature flag;


- condiciones.





Ejemplo:





Usuario:


"Â¿DÃ³nde puedo registrar documentos?"





VINOVA:


"Documentos â†’ Registrar documento"





[ Ir a Registrar documento ]





Si no tiene permiso:





NO mostrar ruta oculta.





Indicar apropiadamente que la cuenta no tiene acceso.





V1 puede:





- explicar;


- navegar;


- buscar;


- preparar filtros seguros;


- mostrar ayuda.





V1 NO puede:





- borrar;


- ejecutar acciones destructivas;


- saltarse confirmaciones;


- inventar URLs;


- inventar permisos;


- exponer contenido restringido.





Un LLM externo podrÃ¡ aÃ±adirse en el futuro.





El nÃºcleo no dependerÃ¡ de IA de pago.





---





# 26. BÃšSQUEDA UNIVERSAL





Buscar Ãºnicamente entidades reales soportadas.





Ejemplos posibles:





- vehÃ­culos;


- clientes;


- ventas;


- facturas;


- documentos;


- cotizaciones.





Filtrar autorizaciÃ³n ANTES de devolver resultados.





Nunca:





obtener todo


â†’ enviar todo


â†’ ocultar en frontend.





Siempre:





autorizar


â†’ filtrar query


â†’ devolver resultado seguro.





---





# 27. ASSETS VISUALES





Los assets definitivos serÃ¡n generados por el usuario mediante ChatGPT.





OpenCode NO debe generar sustitutos arbitrarios.





Directorio preferido:





static/img/vinova/





Adaptar Ãºnicamente si existe una ubicaciÃ³n canÃ³nica mejor.





Manifest inicial:





01_dashboard-welcome


02_hero-home


03_vehicle-catalog-blue


04_vehicle-catalog-silver


05_vehicle-catalog-dark


06_workshop-services


07_showroom-about


08_contact-location


09_auth-cover





Los nombres/extensiones finales pueden adaptarse consistentemente.





Las fotografÃ­as NO deben contener:





- botones;


- texto HTML;


- navegaciÃ³n;


- precios;


- UI falsa;


- controles;


- degradados indispensables;


- elementos funcionales falsos.





CSS controla:





- overlay;


- gradient;


- mask;


- crop;


- object-position;


- sombras;


- texto;


- CTA.





Optimizar mediante:





- WebP;


- AVIF cuando convenga;


- picture/srcset;


- sizes;


- width/height;


- lazy loading;


- prioridad LCP cuando corresponda.





Si falta un asset:





NO bloquear toda la iniciativa.





Registrar el faltante y continuar fases independientes.





---





# 28. PUBLIC / AUTH





Home:


hero automotriz definitivo.





CatÃ¡logo:


fotografÃ­a real y filtros consistentes.





Vehicle Detail:


galerÃ­a/fotografÃ­a.


Mantener 3D opcional.





Servicios:


workshop-services.





About:


showroom-about.





Contact:


contact-location.





Auth:


auth-cover.





Desktop Auth puede usar split layout.





Mobile debe priorizar formulario/usabilidad.





Evitar footer overlap.





---





# 29. MÃ“DULOS OPCIONALES





Si un mÃ³dulo estÃ¡ OFF debe desaparecer/deshabilitarse apropiadamente en:





- navegaciÃ³n;


- dashboard;


- formularios;


- Quick Actions;


- Assist;


- search;


- endpoints;


- backend;


- tareas;


- notificaciones;


- URL directa.





No resolver mÃ³dulos deshabilitados mediante CSS solamente.





Postventa/mantenimiento es opcional.





No imponer:





- mantenimiento universal;


- intervalos universales;


- notificaciones automÃ¡ticas universales por kilometraje.





3D tambiÃ©n es opcional.





---





# 30. COMPATIBILIDAD ENTRE VERSIONES





VINOVA debe poder evolucionar:





2.x


â†’ 3.x


â†’ 4.x





preservando instalaciones existentes mediante rutas de migraciÃ³n compatibles.





VINOVA es una WEB.





Los empleados NO actualizan VINOVA en sus PCs.





Se actualiza el servidor de la instalaciÃ³n.





Separar:





SOFTWARE





de:





ESTADO DE INSTALACIÃ“N.





---





# 31. VERSIONADO





Mantener conceptos separados:





PRODUCT_VERSION





DATABASE MIGRATION / SCHEMA STATE





TRANSFER_FORMAT_VERSION





No asumir que coinciden.





DirecciÃ³n principal:





FORWARD MIGRATION.





Downgrade:





NO garantizado.





Rollback:





backup/restore validado.





---





# 32. MIGRACIONES





Todo cambio futuro debe considerar bases existentes.





No asumir base vacÃ­a.





Cambios estructurales:





schema migrations.





Cambios de significado/formato:





data migrations cuando corresponda.





Preservar identidad y relaciones existentes.





No recrear IDs innecesariamente.





---





# 33. BACKUP





Backup sirve para:





- disaster recovery;


- protecciÃ³n pre-update;


- restore;


- rollback.





Antes de una actualizaciÃ³n riesgosa debe existir backup verificado.





No afirmar rollback seguro sin restore validado.





---





# 34. TRANSFER





Transfer != Update.





Transfer sirve para:





- servidor antiguo â†’ nuevo;


- migraciÃ³n de infraestructura;


- portabilidad.





Conceptualmente:





installation.vinova





Debe representar ESTADO DE INSTALACIÃ“N.





No cÃ³digo fuente.





Manifest futuro:





- product version;


- transfer format;


- migration/schema state;


- timestamp;


- inventory;


- checksums;


- integrity metadata.





Separar:





CONFIGURACIÃ“N PORTABLE





de:





SECRETOS A REPROVISIONAR.





Validar antes de importar:





- formato;


- integridad;


- compatibilidad;


- migraciones;


- espacio;


- destino.





---





# 35. ACTUALIZACIONES WEB





Single-tenant NO significa manualmente inactualizable.





Puede existir un VINOVA Release Service que distribuya:





- metadata;


- versiones;


- changelog;


- manifest;


- checksums;


- firmas;


- artefactos;


- compatibilidad.





No debe centralizar datos comerciales de las concesionarias.





---





# 36. BOUNDARY DE SEGURIDAD DEL UPDATER





REGLA CRÃTICA:





Django NO debe recibir privilegios root/Docker para actualizarse.





NO montar Docker socket sin restricciones en el web container.





Separar:





VINOVA WEB





de:





VINOVA UPDATE AGENT / DEPLOYMENT LAYER.





El componente privilegiado vive fuera del request processing normal.





---





# 37. FLUJO DE ACTUALIZACIÃ“N





Objetivo:





CHECK RELEASE


â†’ VALIDATE


â†’ VERIFY SIGNATURE/CHECKSUM


â†’ COMPATIBILITY


â†’ PREFLIGHT


â†’ VERIFIED BACKUP


â†’ MAINTENANCE


â†’ DEPLOY


â†’ DB/DATA MIGRATIONS


â†’ STATIC ASSETS


â†’ WORKERS


â†’ HEALTH CHECK


â†’ ONLINE





Ante fallo crÃ­tico:





STOP SAFELY.





No continuar ciegamente.





---





# 38. PREFLIGHT





Validar segÃºn corresponda:





- versiÃ³n actual;


- versiÃ³n destino;


- ruta de migraciÃ³n;


- PostgreSQL;


- Redis;


- almacenamiento;


- backup;


- salud DB;


- configuraciÃ³n;


- integridad del release;


- servicios;


- migrations.





Un preflight invÃ¡lido impide actualizar.





---





# 39. UPDATE CENTER





Ãrea conceptual:





ConfiguraciÃ³n


â†’ Sistema


â†’ Actualizaciones





Puede mostrar:





- versiÃ³n instalada;


- estado;


- versiÃ³n disponible;


- canal;


- changelog;


- compatibilidad;


- preflight;


- Ãºltimo backup;


- historial;


- salud.





No crear botones falsos.





Una acciÃ³n visible debe:





funcionar realmente





o





estar claramente marcada como no disponible.





Preparar arquitectura futura para:





stable


internal/pre-release





y rollout:





internal


â†’ pilot


â†’ limited


â†’ general.





Esto NO convierte VINOVA en multi-tenant.





---





# 40. PERFORMANCE





Revisar especialmente:





- dashboard;


- widgets;


- actividad;


- filtros;


- Assist;


- universal search;


- permission resolution.





Evitar N+1.





Usar apropiadamente:





- select_related;


- prefetch_related;


- aggregates;


- pagination;


- lÃ­mites;


- Ã­ndices cuando exista evidencia.





---





# 41. ACCESIBILIDAD





Preservar/mejorar:





- HTML semÃ¡ntico;


- labels;


- teclado;


- focus-visible;


- contraste;


- accessible names;


- focus de modales;


- focus de drawers;


- Escape;


- reduced motion cuando corresponda.





---





# 42. QA VISUAL





Los tests pueden declarar:





TECHNICAL UI PASS





NO pueden declarar:





VISUAL APPROVED.





Solo el usuario puede aprobar visualmente.





Capturas obligatorias donde corresponda:





1440x900


1366x768


1024x768


768x1024


390x844





Light/Dark.





---





# 43. ROADMAP ACTIVA â€” CONSUMIBLE





IMPORTANTE:





CADA FASE COMPLETADA DEBE SER ELIMINADA DE ESTA SECCIÃ“N.





NO mantener aquÃ­ fases ya terminadas.





Cuando una fase desaparece de esta secciÃ³n, su Ãºnica huella necesaria en


AGENTS.md es una lÃ­nea en HISTORIAL COMPACTO.





---





## FASE ACTIVA â€” R00 | Baseline, alcance y protecciÃ³n de fuentes





**Estado:** EN_CURSO (orden de ejecuciÃ³n recibida).





**Objetivo:** establecer lÃ­nea base segura sin modificar comportamiento.





**Acciones:**


- Localizar proyecto Django, `AGENTS.md` existente y `web_carros/` en la raÃ­z. âœ”


- Fusionar este AGENTS con las reglas permanentes existentes, sin reemplazar historial ni perder decisiones. âœ”


- Comprobar estado de rama y cambios sin revelar archivos sensibles. âœ”


- Confirmar referencia solo lectura, exclusiÃ³n de staging y rutas seguras de exploraciÃ³n. âœ”


- Levantar inventario inicial de mÃ³dulos, permisos, rutas y tests existentes.


- Crear carpeta de documentaciÃ³n y matriz inicial, sin copiar bases de datos ni secretos.


- Establecer pruebas base y registrar riesgos.





**Criterios de cierre:** referencia protegida, baseline reproducible, roadmap/checkpoint persistidos, alcance validado, sin alteraciÃ³n funcional ni push.





**Cola pendiente de R00:** inventario inicial + `docs/vinova-redesign/` + baseline (check, migraciones, tests) + riesgos + informe + commit.





---





## COLA DE FASES â€” RESUMEN (NO CONSUMIR HASTA ACTIVAR)





- **R01 â€” AuditorÃ­a completa de `web_carros/`:** rutas, modelos, formularios, servicios, templates, JS, permisos, filtros, APIs, factura, mapas, storage y casos borde; inventario con referencias exactas.


- **R02 â€” Brechas y arquitectura Django:** matriz de paridad, entidades y relaciones, mÃ³dulos ON/OFF, polÃ­ticas de acceso, migraciones seguras, contratos de integraciÃ³n y pruebas.


- **R03 â€” Identidad y expedientes:** cÃ©dula/RUC, normalizaciÃ³n, validaciÃ³n, deduplicaciÃ³n, cuentas vs. clientes, cambios auditados y permisos.


- **R04 â€” Avatar y perfil global:** foto de perfil, menÃºs en todas las navbars autenticadas, ediciÃ³n, accesibilidad, validaciÃ³n y almacenamiento desacoplado.


- **R05 â€” GestiÃ³n Staff y bÃºsqueda unificada:** consulta por cÃ©dula/RUC, placa, VIN, nombre, correo, telÃ©fono; filtros, paginaciÃ³n, Ã¡mbito de sucursal y auditorÃ­a.


- **R06 â€” VehÃ­culos, garaje y vinculaciÃ³n:** identidad de unidad, fotos, cÃ³digos privados, propiedad, transferencia, archivo y permisos.


- **R07 â€” Portal del cliente:** panel, Mi garaje, detalle, actividad, documentos, navegaciÃ³n y paridad funcional de la referencia.


- **R08 â€” Postventa nÃºcleo:** recepciÃ³n, Ã³rdenes, estados, trabajos, kilometraje, responsables, cierre e historial tÃ©cnico.


- **R09 â€” Postventa cliente y documentos:** historial publicado, prÃ³ximos servicios informativos, manuales, adjuntos y control de visibilidad.


- **R10 â€” FacturaciÃ³n documental:** plantilla corporativa, lÃ­neas/impuestos, PDF, numeraciÃ³n, almacenamiento, filtros, anulaciones y acceso privado; sin SRI.


- **R11 â€” Notificaciones:** bandeja, contador navbar, preferencias, lectura, archivado y eventos de negocio autorizados.


- **R12 â€” Integraciones externas:** proveedor real de storage, fotos de perfil y documentos; proveedor real de mapas, sucursales, cuotas, fallbacks y pruebas.


- **R13 â€” Sitio pÃºblico modular:** index breve, pÃ¡ginas separadas equivalentes a referencia, navbar actual intacta, hero congelado, rutas/SEO y CSS modular.


- **R14 â€” IntegraciÃ³n Staff y dashboards:** permisos, navegaciÃ³n, indicadores, mÃ³dulos ON/OFF, bÃºsqueda universal y coherencia entre Ã¡reas.


- **R15 â€” QA integral:** regresiÃ³n, seguridad, permisos, datos, performance, Playwright Light/Dark responsive, migraciones y paridad funcional por fila.


- **R16 â€” Cierre y entrega:** informe final, pendientes reales, capturas, instrucciones de configuraciÃ³n, checklist humano y commits locales; sin push ni aprobaciÃ³n ficticia.





---





# 44. CRITERIO DE CIERRE DE FASE





Una fase NO estÃ¡ terminada porque:





- se escribiÃ³ cÃ³digo;


- compilÃ³;


- pasÃ³ un test aislado;


- se hizo un commit.





EstÃ¡ terminada cuando:





IMPLEMENTACIÃ“N


+


VALIDACIÃ“N


+


CORRECCIÃ“N


+


REGRESIÃ“N RELEVANTE


+


DOCUMENTACIÃ“N NECESARIA





estÃ¡n completas.





Solo entonces puede borrarse de ROADMAP ACTIVA.





---





# 45. DEPENDENCIA DE ASSETS





Los assets son dependencia externa.





Su ausencia NO bloquea trabajo independiente.





OpenCode debe continuar.





NO declarar N09 completamente terminada si faltan assets obligatorios que


impidan completar realmente la integraciÃ³n.





---





# 46. CONTROL DE SCOPE





No convertir findings incidentales en nuevas iniciativas.





Si aparece un problema crÃ­tico relacionado:





hacer fix mÃ­nimo seguro.





Si no es crÃ­tico:





registrarlo brevemente y continuar.





Evitar ciclos infinitos de auditorÃ­a.





---





# 47. NO IMPLEMENTACIONES FALSAS





Prohibido presentar como terminado:





- botones falsos;


- APIs placeholder;


- updates falsos;


- backups falsos;


- mÃ©tricas hardcodeadas como reales;


- permisos simulados;


- resultados de bÃºsqueda falsos;


- rutas inventadas;


- Assist inventado.





Un placeholder debe identificarse como placeholder.





---





# 48. DOCUMENTACIÃ“N





Actualizar documentaciÃ³n cuando cambie materialmente la arquitectura.





Documentar realmente:





- dashboard adaptativo;


- navegaciÃ³n;


- filtros;


- Assist;


- universal search;


- assets;


- compatibilidad;


- backup;


- transfer;


- update architecture;


- recovery.





Usar cuando corresponda:





VERIFIED


IMPLEMENTED


PARTIAL


PENDING


NOT VERIFIED





No documentar funcionalidad especulativa como terminada.





---





# 49. DEFINITION OF DONE VINOVA NEXT





VINOVA NEXT termina tÃ©cnicamente cuando:





- controles son consistentes;


- Staff navigation estÃ¡ mejorada;


- Brand/Home funciona;


- Dashboard es adaptativo;


- Dashboard visual 2.1 estÃ¡ implementado;


- filtros 2.0 funcionan;


- Favorites/Recents funcionan donde corresponda;


- Ctrl+K funciona;


- VINOVA Assist funciona con seguridad;


- bÃºsqueda universal respeta permisos;


- assets suministrados estÃ¡n integrados;


- Public/Auth estÃ¡ pulido;


- responsive pasa;


- Light/Dark pasa;


- compatibilidad de versiones estÃ¡ definida;


- backup/transfer tiene base segura;


- update architecture mantiene boundary segura;


- Update Center refleja estado real;


- tests pasan;


- documentaciÃ³n coincide con implementaciÃ³n;


- no quedan regresiones crÃ­ticas de esta iniciativa.





Entonces puede declararse:





TECHNICAL UI PASS





Nunca:





VISUAL APPROVED





sin aprobaciÃ³n explÃ­cita del usuario.





---





# 50. PRINCIPIO FINAL





VINOVA PRO debe volverse MÃS fÃ¡cil de usar a medida que se vuelve MÃS potente.





Agregar funciones no debe producir una interfaz cada vez mÃ¡s confusa.





VINOVA debe mostrar:





la informaciÃ³n correcta,


al usuario correcto,


en el momento correcto,


con los permisos correctos.





Seguridad, modularidad, mantenibilidad y experiencia de usuario tienen la


misma importancia.





Continuar autÃ³nomamente hasta terminar la ROADMAP ACTIVA.





---





# PARTE B - PROGRAMA VINOVA_PRO_FUNCTIONAL_REDESIGN (REGLAS DEL REDISEÃ‘O)





> Fusionado por orden de ejecuciÃ³n del usuario. Regla de integridad: no reemplazar Parte I.


> Fases R00-R16: ver Â§43 ROADMAP ACTIVA (consumible). Checkpoint: Â§4. Historial: Â§6. Autoridad: Â§7.


> En conflicto prevalece la restricciÃ³n mÃ¡s protectora. La Parte I permanece intacta.





## B.0. MisiÃ³n y alcance





Evolucionar VINOVA PRO, plataforma empresarial automotriz en **Django**, hacia una soluciÃ³n integral de concesionaria con **postventa como eje funcional**, portal del cliente, expedientes, bÃºsqueda por cÃ©dula/RUC, garaje, historial, documentaciÃ³n, facturaciÃ³n documental, notificaciones, fotografÃ­as de perfil, mapas, almacenamiento externo y sitio pÃºblico reorganizado.





`web_carros/` es el **proyecto de referencia funcional**: inspeccionar exhaustivamente su comportamiento, rutas, modelos, servicios, plantillas, JS, permisos, validaciones, flujos, proveedores y dependencias. Preservar la experiencia y lÃ³gica de negocio Ãºtil con **paridad funcional verificable**, pero adaptar a arquitectura Django, seguridad, modelo de datos y estilo visual corporativo actual. No trasplantar ciegamente cÃ³digo de otro framework ni copiar prÃ¡cticas inseguras. Revisar autorÃ­a/licencia antes de copiar cÃ³digo literal; si no hay autorizaciÃ³n clara, reimplementar el comportamiento.





**Orden de ejecuciÃ³n recibida:** el trabajo avanza fase por fase segÃºn Â§43 ROADMAP ACTIVA, con autonoma Ã­ntegra (Â§B.3) e informe por fase (Â§B.8).





## B.1. LÃ­mites no negociables





1. **Single-tenant:** una instalaciÃ³n por organizaciÃ³n; varias sucursales, empleados, clientes y roles. No introducir multi-tenancy.


2. **Django como sistema de verdad:** reutilizar modelos, servicios, migraciones, permisos, autenticaciÃ³n y mÃ³dulos existentes; no crear una segunda aplicaciÃ³n independiente ni integrar Flask en producciÃ³n.


3. **MÃ³dulos ON/OFF reales:** postventa/mantenimiento y 3D pueden desactivarse por instalaciÃ³n. Postventa es protagonista cuando estÃ¡ activa. Aplicar flags en vistas, servicios, menÃºs, API, consultas y pruebas; no solo ocultar botones.


4. **Permisos por rol + capacidad + sucursal + propiedad:** acceso mÃ­nimo necesario. No confiar en filtros del frontend. El cliente solo ve recursos que le correspondan; Staff solo ve lo permitido por su Ã¡mbito.


5. **Identidad corporativa actual:** formal, sobria, minimalista, de oficina, responsive, Light/Dark. Prohibidos neÃ³n, glow, cyberpunk, gamer, RGB, efectos futuristas y CSS monolÃ­tico.


6. **Navbar pÃºblica actual se conserva** en estructura, estilo y comportamiento, salvo integraciÃ³n cuidadosa de avatar/menÃº autenticado. No rediseÃ±ar logotipo ni iconos de acciones rÃ¡pidas.


7. **Hero Home congelado:** el usuario decidiÃ³ abandonar temporalmente el problema de difuminado. No reabrirlo, reescribirlo ni alterar sus estilos/imagen salvo autorizaciÃ³n explÃ­cita. La reorganizaciÃ³n del index no autoriza rediseÃ±ar el hero.


8. **No activar integraciÃ³n SRI** ni presentar un PDF como factura electrÃ³nica autorizada. FacturaciÃ³n interna/documental, con arquitectura preparada para futura integraciÃ³n fiscal independiente.


9. **Sin recordatorios automÃ¡ticos universales** de mantenimiento/kilometraje, sin chat/WhatsApp interno, sin funciones de pago no autorizadas. Notificaciones solo por eventos y reglas realmente habilitadas.


10. **No push ni despliegue** sin autorizaciÃ³n. No asumir aprobaciÃ³n visual. Conservar `VISUAL_APPROVED: NO`, `FINAL_HUMAN_REVIEW: PENDING`, `PUSH_AUTHORIZED: NO`.


11. No alterar ni leer `nd.txt`, ni imprimir su nombre en informes o comandos exploratorios. No inspeccionar `.env`, claves, tokens, archivos privados, bases de datos o respaldos de la referencia. No borrar `tilin/`.


12. No ejecutar `git clean`, `git reset --hard`, `git push --force`, `git push --force-with-lease`, `docker compose down -v` ni comandos destructivos equivalentes. Preservar cambios no confirmados.


13. **Una sola herramienta editando a la vez:** nunca ejecutar Codex y OpenCode simultÃ¡neamente sobre el mismo repositorio.





## B.2. UbicaciÃ³n de fuentes y protecciÃ³n de la referencia





- RaÃ­z de trabajo: carpeta actual de VINOVA PRO (identificarla con `pwd` y estructura del proyecto; no suponer una ruta absoluta).


- Referencia: `./web_carros/`. Si no existe, **detenerse y solicitar confirmaciÃ³n**, no descargar otra versiÃ³n ni inventar rutas.


- `web_carros/` es **SOLO LECTURA**: no editar, formatear, migrar, instalar dependencias dentro de ella, ejecutar su aplicaciÃ³n contra datos reales ni hacer commits allÃ­.


- La referencia **no debe incluirse en los commits de VINOVA PRO**. Si aparece como untracked, evitar `git add .`; usar staging selectivo. Puede aÃ±adirse una exclusiÃ³n estrictamente local a `.git/info/exclude` cuando sea apropiado, sin tocar archivos personales ni alterar el repositorio compartido.


- Examinar selectivamente archivos de cÃ³digo y documentaciÃ³n pÃºblicos: Python, HTML, CSS, JS, manifiestos y configuraciÃ³n no sensible. Excluir `nd.txt`, `.env*`, `*.sqlite*`, `*.db`, `*.sql`, backups, `media/`, `uploads/`, `private/`, llaves, credenciales, sesiones y archivos binarios de usuarios.


- No copiar datos de clientes, nÃºmeros de cÃ©dula reales, facturas, imÃ¡genes privadas, claves API ni respaldos desde `web_carros/`.


- Si un servicio externo necesita credenciales, definir variables de entorno y un contrato de configuraciÃ³n; solicitar al usuario que las configure de forma segura, sin pedirlas en el chat ni almacenarlas en Git.





## B.3. MetodologÃ­a autÃ³noma y protecciÃ³n del progreso





### Antes de cada fase





1. Leer este documento y el `AGENTS.md` vigente, checkpoint y reglas permanentes; revisar la fase activa.


2. Verificar rama, cambios locales y Ãºltimos commits **sin exponer archivos sensibles**. Preservar cualquier trabajo ajeno.


3. Consultar el inventario funcional, mapa de equivalencias y decisiones previas.


4. Identificar dependencias y establecer pruebas de aceptaciÃ³n concretas antes de editar.


5. Limitar la fase a un conjunto coherente de mÃ³dulos, migraciones, templates y CSS/JS propios.





### Durante la fase





- Avanzar autÃ³nomamente sin preguntas triviales; detenerse solo ante bloqueos reales, ambigÃ¼edad de negocio, credenciales, acciones destructivas o cambios irreversibles.


- Preferir componentes y servicios reutilizables. Separar vistas, formularios, validadores, modelos, servicios, selectores, polÃ­ticas de permisos, templates, CSS y JS por responsabilidad.


- Evitar `views.py`, `services.py`, `styles.css` o `script.js` gigantes; refactorizar sin romper APIs pÃºblicas.


- Preservar datos existentes: migraciones aditivas, reversibles cuando sea posible, y plan de backfill. No destruir ni reescribir histÃ³ricos silenciosamente.


- Nunca marcar una caracterÃ­stica como implementada solo porque aparece visualmente: verificar backend, permisos, persistencia, errores y pruebas.


- Si el repositorio de referencia contiene una conducta insegura, reproducir la intenciÃ³n funcional, **no la vulnerabilidad**, y registrar la desviaciÃ³n.





### Cierre de cada fase





1. Ejecutar tests especÃ­ficos, Django check, linters pertinentes y pruebas de permisos; Playwright visual donde aplique.


2. Revisar `git diff` y comprobar que **no** se incluyen `web_carros/`, secretos, datos, capturas privadas ni cambios fuera del alcance.


3. Crear **commit local selectivo** con mensaje claro solo si la fase estÃ¡ completa y las pruebas pasan.


4. Registrar un informe breve con archivos, decisiones, pruebas, incidencias y commit en `docs/vinova-redesign/`.


5. **Consumir la fase:** eliminar su descripciÃ³n detallada de la secciÃ³n `FASE ACTIVA` de este AGENTS; agregar una lÃ­nea compacta a `HISTORIAL`; mover la siguiente fase de la cola a `FASE ACTIVA`; actualizar `CURRENT_PHASE`, `CURRENT_STEP`, `RESUME`.


6. No borrar reglas permanentes, fases futuras, decisiones histÃ³ricas ni evidencias. No declarar aprobaciÃ³n visual ni hacer push.


7. Si una fase queda bloqueada, conservarla activa y registrar exactamente quÃ© falta para reanudar, sin inventar un PASS.





## B.4. Inventario y paridad funcional: contrato obligatorio





Antes de implementar, generar y mantener:





- `docs/vinova-redesign/reference-inventory.md`: **inventario exhaustivo** de `web_carros/`, incluyendo Ã¡rbol de mÃ³dulos, rutas, templates, modelos, servicios, JS, validadores, filtros, eventos, APIs, integraciones y operaciones CRUD.


- `docs/vinova-redesign/functional-parity-matrix.md`: una fila por funciÃ³n, con `ID`, archivo/ruta de origen, actor, precondiciones, datos, reglas, permisos, efectos, UI, estado actual VINOVA PRO, adaptaciÃ³n Django, pruebas y estado `PENDIENTE | EN_PROGRESO | IMPLEMENTADO | VALIDADO | DESCARTADO_CON_MOTIVO`.


- `docs/vinova-redesign/data-model-map.md`: equivalencias y diferencias entre entidades de referencia y Django, claves, cardinalidades, ownership, constraints, Ã­ndices y migraciones.


- `docs/vinova-redesign/integrations-register.md`: proveedor real, endpoint, finalidad, dependencias, credenciales necesarias, privacidad, costos, cuotas, fallback y pruebas. **No adivinar proveedor de mapas o almacenamiento.**


- `docs/vinova-redesign/decisions.md`: decisiones, riesgos, desviaciones de paridad, aprobaciones pendientes.





Auditar tambiÃ©n **funciones poco visibles**: bÃºsqueda por cÃ©dula/RUC, validaciÃ³n y deduplicaciÃ³n, cambio de documento, perfiles, avatar, cÃ³digos de vinculaciÃ³n, transferencia de titularidad, vehÃ­culo archivado, bÃºsqueda por placa/VIN, filtros Staff, mantenimientos, prÃ³ximos servicios, manuales, facturas, notificaciones, lectura/ocultaciÃ³n, auditorÃ­a, permisos, documentos, formularios, mensajes de error y navegaciÃ³n.





**No declarar Â«toda la lÃ³gica replicadaÂ» hasta que cada fila de la matriz tenga resultado probado o descarte justificado.** Distinguir lo realmente existente en la referencia de propuestas nuevas.





## B.5. Reglas funcionales transversales





### B.5.1 Cuentas, clientes e identidad





- Separar `User` (autenticaciÃ³n), `CustomerProfile`/expediente (persona o entidad), y `VehicleOwnership`/vinculaciÃ³n. No usar cÃ©dula como PK, secreto o prueba suficiente de titularidad.


- IdentificaciÃ³n ecuatoriana: cÃ©dula/RUC, normalizaciÃ³n, validaciÃ³n segÃºn tipo y reglas aplicables; permitir excepciones justificadas para extranjeros/pasaportes cuando el negocio lo requiera. Evitar asumir que todos son personas naturales.


- Detectar duplicados por documento normalizado y resolver conflictos con permisos y auditorÃ­a. No fusionar automÃ¡ticamente expedientes histÃ³ricos.


- Staff: bÃºsqueda exacta por cÃ©dula/RUC y filtros por nombre, correo, telÃ©fono, placa, VIN, sucursal y estado, sujetos a permisos. PaginaciÃ³n, Ã­ndices, orden, rate limiting y resultados minimizados.


- Acceso por cÃ©dula no equivale a autorizaciÃ³n. Enmascarar datos sensibles en listados cuando corresponda; registrar accesos y modificaciones relevantes.





### B.5.2 FotografÃ­as de perfil y navegaciÃ³n





- Avatar visible en **todas las navbars autenticadas**: sitio pÃºblico cuando hay sesiÃ³n, portal cliente y Staff. Mantener accesibilidad, menÃº y navegaciÃ³n actuales.


- Subir, recortar si procede, sustituir y eliminar; avatar de reserva con iniciales. Validar tipo real de archivo, tamaÃ±o, dimensiones, procesar imÃ¡genes, evitar SVG ejecutable y nombres de archivo inseguros.


- El almacenamiento externo se implementarÃ¡ mediante adaptador de Django y proveedor **confirmado** en la referencia; separar avatar pÃºblico de documentos privados, manejar fallos, URLs, permisos y eliminaciÃ³n.





### B.5.3 Garaje, vehÃ­culos y propiedad





- Cada vehÃ­culo tendrÃ¡ identidad tÃ©cnica estable (VIN/chasis cuando exista, placa con historial si cambia, marca, modelo, versiÃ³n, aÃ±o, motor, imÃ¡genes, estado y sucursal segÃºn proceda).


- Distinguir vehÃ­culo de inventario, vehÃ­culo vendido y vehÃ­culo atendido en taller; evitar duplicaciÃ³n de la misma unidad.


- VÃ­nculo clienteâ€“vehÃ­culo con estado, fechas, rol de titular/usuario autorizado y trazabilidad; soportar cambio de propietario sin perder historial tÃ©cnico ni filtrar documentos privados del propietario anterior.


- ActivaciÃ³n por cÃ³digo: tokens aleatorios no predecibles, expiraciÃ³n, un solo uso cuando aplique, revocaciÃ³n, intentos limitados, validaciÃ³n de identidad y auditorÃ­a.


- Portal cliente: resumen, Mi garaje, detalle/fotos, historial, prÃ³ximos servicios informativos, manuales, facturas/documentos, notificaciones y perfil.





### B.5.4 Postventa operativa





- Flujo real: recepciÃ³n â†’ identificaciÃ³n cliente/vehÃ­culo â†’ orden de servicio â†’ diagnÃ³stico/observaciones â†’ trabajo y repuestos/servicios â†’ cierre â†’ historial â†’ documentaciÃ³n/factura â†’ consulta del cliente.


- Adaptar exactamente los estados y transiciones verificados de `web_carros/` cuando sean vÃ¡lidos; documentar extensiones necesarias.


- Registros con fecha, sucursal, responsable, kilometraje, descripciÃ³n, trabajos, costos, adjuntos y cambios auditados; no permitir alteraciones silenciosas de servicios cerrados.


- Cliente consulta registros publicados/autorizados; no edita datos oficiales. No generar recordatorios universales automÃ¡ticos.


- El mÃ³dulo debe poder apagarse sin romper ventas, perfiles, navegaciÃ³n ni expedientes.





### B.5.5 FacturaciÃ³n documental y archivos





- Auditar completamente el generador, plantilla y servicio de facturas de `web_carros/`; replicar comportamiento Ãºtil con Django.


- Plantilla corporativa reusable para PDF: datos del emisor y sucursal, cliente, cÃ©dula/RUC, fecha, numeraciÃ³n interna, conceptos, cantidades, precios `Decimal`, descuentos, impuestos configurables, totales, vehÃ­culo/orden y notas.


- GeneraciÃ³n transaccional, numeraciÃ³n consistente, snapshots inmutables de datos emitidos, estados, anulaciones/correcciones trazables; evitar colisiones y doble emisiÃ³n.


- Almacenar metadatos en DB y PDF/adjuntos en almacenamiento autorizado; acceso privado con comprobaciÃ³n de propiedad/permiso, descarga segura, retenciÃ³n y copias de seguridad.


- **No declarar validez tributaria electrÃ³nica ni autorizaciÃ³n SRI.** El usuario debe aprobar una fase fiscal independiente si se requiere emisiÃ³n oficial.


- Manuales y documentos: versionado, tipo, modelo/vehÃ­culo, permisos, tamaÃ±o, MIME real, acceso seguro y auditorÃ­a.





### B.5.6 Notificaciones





- Bandeja con contador no leÃ­do, listado, detalle, marcar leÃ­do, marcar todas, ocultar/archivar cuando la referencia lo permita, preferencias y enlaces al recurso autorizado.


- Eventos desde operaciones reales; emisiÃ³n idempotente, aislamiento por destinatario y controles de permisos. No divulgar datos personales en avisos pÃºblicos.


- Sin canal WhatsApp/chat interno ni recordatorios universales de kilometraje o fecha no aprobados.





### B.5.7 Mapas y ubicaciones





- Identificar proveedor/API **real** de `web_carros/`, condiciones de uso, geocodificaciÃ³n, rutas, marcadores y claves; no asumir Google Maps ni otra plataforma sin evidencia.


- Integrar ubicaciÃ³n de sucursales y mapa de contacto/servicios, enlaces a navegaciÃ³n y fallback accesible si falla API, faltan claves o se supera cuota.


- No exponer claves privadas ni ubicaciÃ³n sensible de clientes; usar coordenadas de sedes verificadas y respetar consentimiento si se solicita geolocalizaciÃ³n.





### B.5.8 Sitio pÃºblico e identidad visual





- Conservar navbar actual. Reducir el index a portada breve y Ãºtil: hero existente **sin rediseÃ±arlo**, destacados moderados, acceso claro a catÃ¡logo y postventa y CTA.


- PÃ¡ginas independientes: Inicio, VehÃ­culos/CatÃ¡logo, Servicios/Postventa, Nosotros y Contacto/Ubicaciones. Revisar quÃ© rutas ya existen y **reutilizarlas**, no duplicarlas.


- Tomar estructura funcional y contenido Ãºtil de la referencia, cambiando CSS al lenguaje corporativo actual; no copiar su estÃ©tica anterior.


- CSS tokenizado y por componente/pÃ¡gina; JS modular, templates parciales, accesibilidad, responsive y Light/Dark. Preservar rutas pÃºblicas y SEO mediante redirecciones si cambia una URL.





## B.6. Seguridad, privacidad y calidad





- Usar ORM y consultas parametrizadas; nunca concatenar SQL con entrada de usuarios.


- Escapar HTML, usar CSRF, validaciÃ³n de formularios/serializadores, permisos por objeto, lÃ­mites de carga y protecciÃ³n contra IDOR, XSS, archivos maliciosos y fuerza bruta.


- Datos de cÃ©dula/RUC, facturas y documentos: minimizaciÃ³n, control de acceso, auditorÃ­a, polÃ­ticas de retenciÃ³n y tratamiento conforme al marco de protecciÃ³n de datos aplicable en Ecuador; no registrar datos completos innecesariamente en logs.


- Tests de aislamiento entre clientes, sucursales y roles, mÃ³dulos desactivados, documentos privados, emisiÃ³n duplicada, transferencia de titularidad, cambios de identificaciÃ³n, fallos de APIs y bÃºsquedas masivas.


- Mantener pruebas existentes verdes. Ejecutar Django check, tests dirigidos, linters, Playwright cuando proceda y verificar Light/Dark y 1440Ã—900, 1366Ã—768, 1024Ã—768, 768Ã—1024, 390Ã—844.


- Diferenciar PASS tÃ©cnico de aceptaciÃ³n humana: capturas y reportes no implican `VISUAL_APPROVED: YES`.








## B.7. Plan de fases (R00-R16)





Las fases R00-R16 se gestionan EXCLUSIVAMENTE en Â§43 ROADMAP ACTIVA de la Parte I


(regla consumible Â§5): fase activa con detalle y cola resumida. Al cerrar una fase: eliminarla


de Â§43, aÃ±adir UNA lÃ­nea a Â§6 HISTORIAL COMPACTO y actualizar Â§4 ESTADO DE EJECUCIÃ“N.





## B.8. Formato de informe al usuario por fase





Responder en espaÃ±ol, de manera clara y verificable:





1. **Fase y estado:** completada, parcial o bloqueada.


2. **Referencia verificada:** quÃ© rutas/archivos/comportamientos de `web_carros/` se estudiaron, sin divulgar secretos.


3. **Cambios realizados:** mÃ³dulos y comportamiento, diferenciando paridad de mejoras nuevas.


4. **Pruebas:** comandos, resultados, fallos y lÃ­mites de verificaciÃ³n.


5. **Datos y seguridad:** migraciones, permisos, privacidad, almacenamiento y riesgos.


6. **Git:** commit local si procede; nunca push no autorizado.


7. **Checkpoint:** fase consumida, siguiente fase y tarea exacta para reanudar.


8. **AprobaciÃ³n humana:** dejar explÃ­cito lo que todavÃ­a no ha sido revisado visualmente.





**Principio final:** VINOVA PRO debe operar como una concesionaria real, no como una colecciÃ³n de pantallas. Cada dato y acciÃ³n debe tener propietario, Ã¡mbito, trazabilidad, persistencia, permisos, pruebas y una utilidad empresarial demostrable.

