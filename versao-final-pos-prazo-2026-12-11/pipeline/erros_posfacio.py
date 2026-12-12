# Lista de erros de leitura do posfacio: [inicio da leitura errada, inicio da leitura limpa, descricao].
# Tempos do original; ajustados ao inicio da palavra mais proxima na transcricao em blocos de 12 s (orig.json).
import json
d=json.load(open('orig.json')); W=[w for s in d for w in s['words']]
E=[(40.31,45.7,'"No entanto, a tecnologia tem..." interrompido e relido'),
(85.4,94.0,'"Ele integra descobertas num sistema coerente de relacionamentos característicos" relido'),
(106.29,124.77,'"Um paradigma tecnológico organiza..." + "Por tecnologia, normalmente se entende-se..." relidos a partir de "Um paradigma"'),
(133.8,183.0,'"Por tecnologia, normalmente se entende o uso de conhecimento científico..." lido 4x aos pedaços; fica a última'),
(248.72,255.0,'"revoluções associadas na engenharia mecânica e metalúrgica" relido'),
(316.2,324.8,'"O capitalismo e o estatitismo industriais..." relido'),
(383.9,393.6,'"O processo de transição histórica ocorre... pela..." interrompido e relido'),
(451.6,455.8,'"Nesse sentido, o informacion..." interrompido e relido'),
(514.43,518.2,'"O que eu quero ter..." falso início de "O que é característico"'),
(550.5,594.6,'"É certo que nos últimos dois séculos... tornando possível" + "É certo?" relido'),
(603.5,609.9,'"Mas o Império Romano não pode ser entendido sem ar..." relido'),
(717.4,738.0,'"Mas as novas tecnologias de informação... apoiadas de..." lido 3x; fica a 3ª'),
(784.4,805.9,'"A revolução baseada na microeletrônica abrange..." lido 3x ("inteligência", "integralização"); fica a 3ª'),
(836.5,841.3,'"No entanto, quanto é..." interrompido e relido'),
(858.6,871.6,'"Considerando-se quaisquer das medições... nos últimos 30 anos vira..." relido'),
(888.85,896.46,'"mas eu arrisco a hipótese de que existe algo" relido'),
(915.8,925.5,'"Essa é uma hipótese." relido como "Esta é uma hipótese arriscada"'),
(934.0,940.0,'"No entanto, até agora, cada previsão catastrófica..." relido'),
(1033.8,1052.3,'"O valor real da internet... tornar a..." lido 3x; fica a 3ª'),
(1077.9,1093.3,'"Ainda que o Xanadu de Nelson... exige na..." + fala solta relidos'),
(1124.5,1142.7,'"Enquanto a geração de novos conhecimentos... tornar a combinação" lido 3x; fica a 3ª'),
(1373.0,1378.1,'"Esse tipo de reorganização é demasiado..." relido'),
(1412.2,1418.0,'"Pesquisas transgênicas e processos autogenera..." relido'),
(1516.56,1542.70,'"mas elas ganharam outra vida sob o informacionalismo... hierárquicas" relido a partir de "mas elas"'),
(1629.15,1635.65,'"Nesse sentido, a rede é um autômato" lido 2x (com pausa no meio na 1ª); fica a 2ª'),
(1701.8,1718.2,'"A economia global é construída sobre redes colaborativas... 30% do produto" relido'),
(1764.56,1835.5,'"Além disso, o que eu denomino rede empresarial... modelos de negócio dele" + 1 min de silêncio relidos'),
(1851.9,1863.4,'"A verdadeira unidade operacional de nossas economias..." relido'),
(1879.15,1886.27,'"Pronto" e murmúrio fora do texto'),
(1983.8,1988.6,'"A expressão cultural torna-se a..." relido'),
(2029.2,2034.1,'"virtual porque é baseado em circuitos eletrônicos e mensa..." relido'),
(2039.8,2053.5,'"Real porque é a nossa realidade... na construção de novos..." relido'),
(2084.5,2092.2,'"Sim, existe vida além da sociedade em rede. No fundamentalismo... comuns" relido'),
(2175.3,2180.4,'"Uma nova forma de tempo, a que eu chamo tempo sem..." relido'),
(2254.2,2286.3,'"Por outro lado, em todo o mundo, um processo de descentralização..." lido 3x; fica a 3ª'),
(2336.7,2353.4,'"O primeiro foi a revolução da tecnologia da informação... Usenet, 1969" relido (corrige 1969 -> 1979)'),
(2483.6,2488.8,'"Esses movimentos foram fundamentais..." relido'),
(2583.6,2596.5,'"Qual foi a sua gênese? A guerra... Foi um grande..." relido'),
(2757.3,2762.1,'"As empresas tiveram seu papel, mas não aqueles..." relido'),
(2765.9,2772.0,'"A AT&T trocou seus direitos de propriedade em micro..." relido'),
(2805.2,2818.4,'"E assim que a Microsoft tornou-se um quase monopólio..." lido 3x; fica a 3ª'),
(2823.4,2838.8,'"Ela não percebeu o potencial da internet até 19..." lido 3x; fica a 3ª'),
(2906.6,2914.1,'"para serem capazes de transitar... para se tornar..." relido'),
(2932.3,2937.9,'"Não existe revolução tecnológica." relido'),
(2987.3,2990.9,'"Em minha opinião..." falso início de "em minha própria análise"'),
(3013.0,3020.15,'"Fim do posfácio" dito 2x; fica a 2ª')]
out=[]
for B,S,desc in E:
  b=min(W,key=lambda w:abs(w[1]-B)); s=min(W,key=lambda w:abs(w[1]-S))
  flag='' if abs(b[1]-B)<0.6 and abs(s[1]-S)<0.6 else '  <<< CONFERIR'
  print(f"{B:8.2f}->{b[1]:8.2f} {b[0]:14} | {S:8.2f}->{s[1]:8.2f} {s[0]}{flag}")
  out.append([b[1],s[1],desc])
json.dump(out,open('plan/erros.json','w'),ensure_ascii=False)
print(len(out),'erros')
