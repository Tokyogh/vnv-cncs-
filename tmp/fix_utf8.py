path = 'AGENTS.md'
data = open(path, 'rb').read()
text = data.decode('utf-8', 'replace')
with open(path, 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(text)
print('ok')
