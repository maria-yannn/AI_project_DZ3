with open(r'C:\Users\Пользователь\Documents\AI_project\paper\paper.tex', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace roy2005 with mellacheruvu2013
old_roy = r'''\bibitem{roy2005}
\textit{Roy C.~J.} Review of Code and Solution Verification Procedures for Computational Simulation // \textit{Journal of Computational Physics}. 2005. Vol.~205, No~1. P.~131--156. DOI:~10.1016/j.jcp.2004.11.025.'''

new_mell = r'''\bibitem{mellacheruvu2013}
\textit{Mellacheruvu D., Wright Z., Couzens A., et al.} The Target Landscape of Affinity Purification-Mass Spectrometry Studies // \textit{Nature Biotechnology}. 2013. Vol.~31. P.~28--40. DOI:~10.1038/nbt.2455.'''

content = content.replace(old_roy, new_mell)

# Add hanton2008 after sasaki2010
old_sasaki2 = r'''\bibitem{sasaki2010}
\textit{Sasaki N., Odawara T., Deguchi M., Matsushita Y., Nyunoya H.} Interference with Cell-to-Cell Movement of Tomato Mosaic Virus by Transient Overexpression of \textit{Arabidopsis thaliana} KELP Homologs from Different Plant Species // \textit{Journal of General Plant Pathology}. 2010. Vol.~76. P.~46--51. DOI:~10.1007/s10327-009-0214-9.'''

new_sasaki2 = r'''\bibitem{sasaki2010}
\textit{Sasaki N., Odawara T., Deguchi M., Matsushita Y., Nyunoya H.} Interference with Cell-to-Cell Movement of Tomato Mosaic Virus by Transient Overexpression of \textit{Arabidopsis thaliana} KELP Homologs from Different Plant Species // \textit{Journal of General Plant Pathology}. 2010. Vol.~76. P.~46--51. DOI:~10.1007/s10327-009-0214-9.

\bibitem{hanton2008}
\textit{Hanton S.~L., Connor A.~M., Francis E., et al.} Arabidopsis SAR1B and SAR2 Are Required for Secretion and Plant Growth // \textit{Plant Physiology}. 2008. Vol.~146. P.~1260--1273. DOI:~10.1104/pp.107.115487.'''

content = content.replace(old_sasaki2, new_sasaki2)

with open(r'C:\Users\Пользователь\Documents\AI_project\paper\paper.tex', 'w', encoding='utf-8') as f:
    f.write(content)

print("Done. Bibliography updated.")