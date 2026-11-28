import re
paper = open('paper/paper.tex', encoding='utf-8').read()
# Remove comments
paper_clean = re.sub(r'(?<!\\)%.*', '', paper)

# Check R1.5: English phrase still present
if 'underwent extensive gene duplication' in paper:
    print('R1.5: FAIL - English phrase still present')
else:
    print('R1.5: OK - English phrase removed')

# Check R1.3: subcellular localization discussion
if 'ядерный' in paper and 'хлоропласт' in paper and ('вместе' in paper or 'лизат' in paper or 'непрям' in paper):
    print('R1.3: OK - subcellular discussion present')
else:
    print('R1.3: FAIL - subcellular localization discussion missing')

# Check R1.6: biological replicates detail
if 'объединённ' in paper or 'нескольк' in paper and 'растени' in paper:
    print('R1.6a: OK - biological replicates detail present')
else:
    print('R1.6a: FAIL - biological replicates detail missing')

# Check R1.6: FLAG control
if 'FLAG-мечен' in paper or 'FLAG-эпитоп' in paper:
    print('R1.6b: OK - FLAG control mentioned')
else:
    print('R1.6b: FAIL - FLAG control not mentioned')

# Check R1.6: LFQ as secondary
if 'вторичн' in paper or 'дополнителн' in paper and 'LFQ' in paper:
    print('R1.6c: OK - LFQ as secondary mentioned')
else:
    print('R1.6c: FAIL - LFQ role not clarified')

# Check Table 1 has 8 entries
table1 = re.search(r'\\begin\{tabular\}.*?\\end\{tabular\}', paper, re.DOTALL)
if table1:
    lines = table1.group().split('\\')
    entries = [l for l in lines if l.strip() and 'toprule' not in l and 'bottomrule' not in l and 'Белок' not in l and 'Функция' not in l and 'Локализация' not in l]
    print(f'Table 1: {len(entries)} entries (expected 8)')

# Check Table 2 exists
if 'Serrate' in paper:
    print('Table 2: OK - Serrate table present')
else:
    print('Table 2: FAIL')

# Check conclusion language
conclusion_match = re.search(r'\\section\*?\{Заключение\}(.*?)(?=\\begin\{aiusage|\\begin\{thebibliography)', paper, re.DOTALL)
if conclusion_match:
    concl = conclusion_match.group(1)
    if 'гипотез' in concl or 'предполож' in concl or 'вероятн' in concl:
        print('Conclusion: OK - cautious language')
    else:
        print('Conclusion: FAIL - too strong language')
else:
    print('Conclusion: could not find')