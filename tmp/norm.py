s = open('AGENTS.md','r',encoding='utf-8').read()
clean = 'RESUME: Orden de ejecución del programa de rediseño recibida. AGENTS.md fusionado (Parte I intacta + Parte B normativa), web_carros/ excluido del staging vía .git/info/exclude. R00 en curso: baseline Django (check/migraciones/tests), documentación docs/vinova-redesign/ y matriz inicial; después continuar con R01 (auditoría exhaustiva de la referencia) sin editar web_carros/. VINOVA NEXT permanece cerrado. 	ilin/ intacto. VISUAL_APPROVED NO, sin push.'
lines = s.splitlines()
for i,l in enumerate(lines):
    if l.startswith('RESUME:') and 'Orden de ejecución' in l:
        lines[i] = clean
open('AGENTS.md','w',encoding='utf-8',newline='\r\n').write('\r\n'.join(lines))
