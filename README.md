# Quando o login volta, a operação já voltou?

**Avaliação do impacto de falhas de autenticação na recuperação de um supervisório industrial**  
Projeto para o bootcamp Santander + DIO: Cibersegurança do Zero à Prática.

## A pergunta do projeto

Minha formação em Engenharia Mecatrônica e meu trabalho com automação e redes industriais me levaram a olhar para o desafio de força bruta pelo lado de quem opera o sistema. Na minha linha de pesquisa no CIn/UFPE, avalio desempenho e confiabilidade de sistemas críticos. Aqui aplico esse raciocínio a uma pergunta: **se o operador perde acesso ao supervisório, quanto tempo passa entre a volta do login e a retomada da supervisão?**

## Cenário e estados

Considere uma estação de bombeamento fictícia. O CLP mantém o controle local; o estudo supõe que as proteções locais continuam funcionando. O operador perde acesso à supervisão remota, o que impede verificar a telemetria atual e lidar com alarmes pelo supervisório. Isso não implica que a bomba parou.

```text
Supervisão normal
  → Operador sem acesso            [t0: perda do acesso]
  → Login recuperado              [t1: sessão legítima restabelecida]
  → Supervisão retomada           [t2: telemetria atual e alarme de teste visíveis]
```

No estudo, o retorno da tela de login ou a criação de uma sessão não conta como retomada operacional. Os tempos representam eventos imaginados num cenário didático; não são eventos medidos no campo.

## Do desafio DIO ao ambiente industrial

| Tema do desafio | Sinal defensivo | Aplicação e mitigação |
| --- | --- | --- |
| Força bruta em FTP | Muitas falhas na mesma conta | Em transferência de arquivos de engenharia, restringir acesso à rede necessária; preferir SFTP com chaves quando o ambiente comportar. |
| Tentativas em formulário web | Falhas registradas pela aplicação, separadas por conta e origem | No portal de supervisão, considerar proteção em camadas: limitação progressiva, MFA em acesso remoto quando suportado e mensagens que não revelem se a conta existe. |
| Password spraying em SMB | Falhas na mesma origem distribuídas entre contas | Em compartilhamentos de manutenção, restringir SMB à rede necessária, revisar acesso anônimo e correlacionar eventos de autenticação. O padrão sozinho não identifica a senha usada nem confirma um ataque. |

Kali, Medusa, Metasploitable 2 e DVWA são referências do enunciado, não ferramentas executadas neste projeto. A entrega usa a modalidade documental, com análise offline de dados sintéticos. Não envolve credenciais, VMs vulneráveis, tráfego ou dados de empresa.

## Comparação entre duas respostas

- **Bloqueio fixo:** o operador aguarda o desbloqueio previsto na política geral e então reconecta a sessão.
- **Resposta contextual:** a equipe usa o alerta e a segmentação para conter o acesso suspeito e segue um procedimento de recuperação supervisionada, com identidade verificada, acesso autorizado e registro. Não há desativação de MFA, contas compartilhadas nem exceção automática para operadores.

São cinco casos pareados: cada caso tem uma linha para cada resposta. O arquivo CSV define os tempos hipotéticos. O script reproduz os cálculos e testa a sensibilidade ao prazo. Não simula o comportamento de uma rede ou a eficácia das políticas contra um invasor.

### Métricas

- **Tempo para recuperar o login:** t1 − t0.
- **Atraso entre login e retomada:** t2 − t1.
- **Tempo total de recuperação:** t2 − t0.
- **Violações do prazo:** número de casos com tempo total estritamente maior que o limite. O limite de 60 s é didático; não é requisito de segurança de uma instalação real.

## Resultado com a amostra incluída

| Métrica | Bloqueio fixo | Resposta contextual |
| --- | ---: | ---: |
| Tempo médio até a retomada | 62,2 s | 39,8 s |
| Violações em 30 s | 4/5 | 4/5 |
| Violações em 45 s | 3/5 | 2/5 |
| Violações em 60 s | 2/5 | 0/5 |
| Violações em 90 s | 1/5 | 0/5 |

No **caso C2 com bloqueio fixo**, o operador volta a autenticar aos **55 s**, mas a supervisão só fica utilizável aos **85 s**. Se eu medisse só o login, concluiria que o prazo de 60 s foi cumprido. No caso C5, a resposta contextual demora mais do que o bloqueio fixo (25 s contra 20 s): verificação e coordenação também custam tempo.

O resultado demonstra **como medir** recuperação e comparar cenários. Não prova superioridade de uma política, não estima a probabilidade real de falha nem a disponibilidade da planta. A vantagem observada depende dos tempos assumidos. Um próximo passo seria coletar tempos autorizados em bancada, estimar suas distribuições e, se a pergunta exigir, representar as transições em uma rede de Petri estocástica.

## Como reproduzir

Na pasta que contém os arquivos, rode:

```bash
python analisar.py cenarios_sinteticos.csv
```

Use Python 3, sem dependências externas. Em algumas instalações, o comando é `python3`. O script valida a ordem dos eventos e exige as duas respostas para cada caso.

## Referências

- [NIST SP 800-82 Rev. 3: Guide to Operational Technology (OT) Security](https://csrc.nist.gov/pubs/sp/800/82/r3/final)
- [OWASP: Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
