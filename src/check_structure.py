import re
paper = open('paper/paper.tex', encoding='utf-8').read()
sections = re.findall(r'\\section\*?\{([^}]+)\}', paper)
print('Разделы:', sections)
cited = set(re.findall(r'\\cite\{([^}]*)\}', paper))
bibitems = set(re.findall(r'\\bibitem\{([^}]*)\}', paper))
missing = cited - bibitems
print('Ссылки без bibitem:', missing if missing else 'все на месте')
print('aiusage present:', '\\begin{aiusage}' in paper)
print('porozhdeno count:', len(re.findall(r'\\porozhdeno', paper)))
print('istochnik count:', len(re.findall(r'\\istochnik', paper)))