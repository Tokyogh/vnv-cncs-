import sys
text=open('AGENTS.md',encoding='utf-8',errors='replace').read()
print(repr(text.splitlines()[135][:90]))
