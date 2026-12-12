# Lista de erros de leitura do apendice: [inicio da leitura errada, inicio da leitura limpa, descricao].
# Tempos do original; ajustados ao inicio da palavra mais proxima na transcricao em blocos de 12 s (orig.json).
import json
d=json.load(open('orig.json')); W=[w for s in d for w in s['words']]
E=[(61.7,73.3,'"Agora eu os lhe digo" interrompido e relido'),
(149.3,164.0,'"Nos últimos anos, o Linux atrai... como um dos maiores" relido'),
(178.8,186.0,'"O que dis... Que distingue..." falsos inícios de "O que distingue o Linux"'),
(323.76,327.32,'"O grande pringuin..." tropeço antes de "O grande pinguim que viste"'),
(346.17,353.22,'"E o peixe que o pinguim devora... que nada sobe" interrompido; a releitura trocou "o pinguim que o peixe devora". Emenda: 1ª leitura até "nada" + "sob todos os sistemas da Terra" da 2ª'),
(403.4,413.4,'"Stallman, que começou no AI Lab do MIT... daquele primeiro ne..." relido'),
(485.14,498.9,'"Entretanto, a extensão e o significado desse estímulo governamental exa..." lido 3x; fica a 3ª'),
(558.7,566.3,'"Hoje em dia é conhecido como a Internet Engineering Task Force. Funciona dentro da internet" relido'),
(661.3,671.1,'"Por trás de um aparente descaso... permaneceu insuperável em sua visão sobre a web" relido'),
(680.8,685.16,'"A web é mais que uma criação social" relido'),
(725.65,735.8,'"Quando isso se expandiu" + "Quando o grupo se expandiu... Internet Societal e chave" relidos; fica a 3ª'),
(758.56,770.7,'"À medida em que profissionais... ou juntamente... Companhias" relido'),
(779.0,789.61,'"Como posso fazer para que a web seja minha? Enquanto isso, Tim estava perguntando. Como posso fazer para que a web se..." relido'),
(869.5,874.4,'"Constra... constra..." falsos inícios de "Contrastando"'),
(929.4,931.9,'"Peter Simons" relido como "Peter Samson"'),
(955.4,960.8,'"O avanço final do computador foi o nosso impossível por..." relido'),
(992.9,1003.9,'"Para avaliar a importância... máquinas de tamanho de geleiras" relido'),
(1013.8,1031.7,'"Os CEOs das maiores empresas... Thomas Watson, presidente da IBM" relido'),
(1092.9,1114.1,'"Nelson é mais conhecido... e de fato ele é o..." lido 3x; fica a 3ª'),
(1164.75,1174.9,'"O computador que ele criou, o melhor estilo hacker... estão conosco" relido')]
out=[]
for B,S,desc in E:
  b=min(W,key=lambda w:abs(w[1]-B)); s=min(W,key=lambda w:abs(w[1]-S))
  flag='' if abs(b[1]-B)<0.6 and abs(s[1]-S)<0.6 else '  <<< CONFERIR'
  print(f"{B:8.2f}->{b[1]:8.2f} {b[0]:14} | {S:8.2f}->{s[1]:8.2f} {s[0]}{flag}")
  out.append([b[1],s[1],desc])
json.dump(out,open('plan/erros.json','w'),ensure_ascii=False)
print(len(out),'erros')
