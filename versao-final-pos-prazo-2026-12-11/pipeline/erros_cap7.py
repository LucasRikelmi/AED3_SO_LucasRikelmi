# Lista de erros de leitura do capitulo 7 (refeito): [inicio da leitura errada, inicio da leitura limpa, descricao].
# Tempos do original; ajustados ao inicio da palavra mais proxima na transcricao em blocos de 12 s (orig.json).
import json
d=json.load(open('orig.json')); W=[w for s in d for w in s['words']]
E=[(34.4,68.4,'"Podemos agora resumir os sete valores da ética dos hackers..." lido 3x; fica a 3ª'),
(121.8,133.8,'"Os hackers não organizam sua vida... continuamente otimizados, mas" interrompido e relido'),
(171.0,180.7,'"Na ética do dinheiro dos hackers, discutido no ca..." interrompido e relido'),
(219.2,239.3,'"Embora grande parte do desenvolvimento tecnológico..." lido 3x (1 falso início); fica a 3ª'),
(251.70,269.1,'"incluindo símbolos de nosso tempo... não existiriam sem hackers..." relido'),
(277.9,286.7,'"Como vimos, um terceiro crucial aspecto... em relação a re..." relido'),
(321.2,341.0,'"Cuidar significa aqui a preocupação com o próximo..." lido 3x; fica a 3ª'),
(354.6,359.4,'"Isso inclui o objetivo de levar todos os pa..." relido'),
(375.5,380.6,'"Esses ainda são os desafios..." relido'),
(407.4,418.7,'"Tal nível apareceu ao longo de todo este livro..." lido 2x; fica a 2ª'),
(465.75,472.27,'"Nossa... se..." falso início antes de "Na sua atitude"'),
(544.2,552.6,'"Na era do pré-protestantismo, Santo Agostinho ocu..." relido'),
(610.7,647.2,'"Considerando o trabalho como um valor intrínseco... Milton indaga..." lido 2x com tropeço ("Milton e Daga"); fica a 2ª'),
(658.4,669.3,'"Em Paraíso Perdido, épico protestante do século XVII, Milton indaga-se..." relido'),
(699.1,704.2,'"Não é..." falso início de "Na evolução da ética do protestantismo"'),
(739.5,749.6,'"O trabalho oferece uma resposta. O significado da vida é soldar..." interrompido e relido'),
(767.8,784.2,'"Quando você está trabalhando, ninguém precisa acordar..." + "Quantos?" relido'),
(892.6,902.5,'"Primeiro. Abertura da reunião. Deus abriu a reunião e deu boa..." interrompido e relido'),
(953.57,972.82,'"Quarto, outros assuntos. Ficou decidido trocar os bolinhos por rosquinhas..." lido 3x; fica a 3ª'),
(1092.04,1103.70,'"Segundo, criação da luz" lido 2x; fica a 2ª'),
(1160.68,1187.3,'"O Criador do mundo, doravante Deus, e as demais partes... concordaram nesses dias" lido 3x; fica a 3ª'),
(1214.3,1224.4,'"Arrependimento e penitência devem ser concluídos no prazo acordado. A duração da vida de cá..." relido'),
(1230.44,1238.92,'"Segundo. Deus concede aos seres humanos a graça composta." relido'),
(1323.4,1336.9,'"Deus reserva-se o direito de torturá-los... por toda..." relido'),
(1358.25,1363.12,'"Quais querem..." falso início de "Quaisquer conflitos"'),
(1505.2,1517.2,'"O resultado dessa atitude pode ser observado... primeiro milênio e meio" relido'),
(1596.35,1620.81,'"Hackers querem fazer algo significativo... aquele em que..." + "Ao mesmo tempo que evitam fazer..." interrompidos e relidos'),
(1624.00,1636.28,'"ao mesmo tempo que evitam atividades... quanto aquele..." interrompido e relido; fica a última leitura a partir de "ao mesmo tempo"'),
(1686.18,1692.13,'"do ponto de vista de um ativo" falso início de "Do ponto de vista de uma vida significativa"'),
(1808.63,1812.87,'"E elas..." falso início de "E ele fica tão entusiasmado"')]
out=[]
for B,S,desc in E:
  b=min(W,key=lambda w:abs(w[1]-B)); s=min(W,key=lambda w:abs(w[1]-S))
  flag='' if abs(b[1]-B)<0.6 and abs(s[1]-S)<0.6 else '  <<< CONFERIR'
  print(f"{B:8.2f}->{b[1]:8.2f} {b[0]:14} | {S:8.2f}->{s[1]:8.2f} {s[0]}{flag}")
  sv=1187.72 if B==1160.68 else s[1]  # o "o" antes de "Criador" (1187,76) tem tempo errado na transcricao; inicio pela energia
  out.append([b[1],sv,desc])
json.dump(out,open('plan/erros.json','w'),ensure_ascii=False)
print(len(out),'erros')
