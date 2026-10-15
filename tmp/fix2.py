data = open('AGENTS.md','rb').read()
text = data.decode('utf-8','replace')
with open('AGENTS.md','w',encoding='utf-8',newline='\r\n') as f:
    f.write(text)
print('ok')
