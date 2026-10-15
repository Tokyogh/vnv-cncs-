s = open('AGENTS.md', encoding='utf-8').read()
s = s.replace('FASE ACTIVA � R00', 'FASE ACTIVA — R00')
open('AGENTS.md', 'w', encoding='utf-8', newline='\r\n').write(s)
