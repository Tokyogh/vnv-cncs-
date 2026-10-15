s = open('AGENTS.md','r',encoding='utf-8').read()
lines = s.splitlines()
for i,l in enumerate(lines):
    if l.startswith('CURRENT_PHASE:') and 500 < i < 2000:
        lines[i]='CURRENT_PHASE: R00'
    if l.startswith('PHASE_STATUS:') and 500 < i < 2000:
        lines[i]='PHASE_STATUS: IN_PROGRESS'
    if l.startswith('CURRENT_STEP:') and 500 < i < 2000:
        lines[i]='CURRENT_STEP: R00-BASELINE-EN-CURSO'
    if l.startswith('RESUME:') and 500 < i < 2000 and 'Orden de ejecución' in l:
        lines[i]='RESUME: Orden de ejecución del programa de rediseño recibida. AGENTS.md fusionado (Parte I intacta + Parte B normativa), web_carros/ excluido del staging vía .git/info/exclude. R00 en curso: baseline Django (check/migraciones/tests), documentación docs/vinova-redesign/ y matriz inicial; después continuar con R01 (auditoría exhaustiva de la referencia) sin editar web_carros/. VINOVA NEXT permanece cerrado. 	ilin/ intacto. VISUAL_APPROVED NO, sin push.'
    if l.startswith('LAST_COMPLETED:') and 500 < i < 2000:
        lines[i]='LAST_COMPLETED: POST-N16 HERO PHOTO GEOMETRY — Capa absoluta y máscara alfa directa validadas en Light/Dark responsive.'
open('AGENTS.md','w',encoding='utf-8',newline='\r\n').write('\r\n'.join(lines))
