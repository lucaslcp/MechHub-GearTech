# Notas de versão

## v1.2.0 — 30/11/2026

MechHub online, sem instalar nada: **https://lucaslcp.github.io/MechHub-GearTech/**

### Novidades
- Versão web no GitHub Pages. O site carrega o Pyodide (Python no navegador) e roda o mesmo código do MechHub dentro da página, inclusive no celular.
- Todas as telas funcionam: painel, conjuntos, simulação, comparação, calculadoras, MechCalc, relatório PDF e planilha CSV.
- Os dados cadastrados ficam salvos no navegador de cada pessoa, e o login continua ao recarregar a página.
- Tela de carregamento com as etapas, para mostrar que o sistema está sendo preparado.

### Arquivos novos
- `web/`: página, ponte entre o navegador e o Flask, e os scripts `build_site.py` e `publicar_site.py`.

## v1.1.1 — 30/11/2026

Correção: o MechHub não abria em outros computadores ("127.0.0.1 se recusou a se conectar").

### Correções
- As bibliotecas agora aceitam faixas de versão, e o projeto funciona do Python 3.10 ao 3.14. Antes, as versões fixas exigiam Python 3.12 ou mais novo, e a instalação falhava em computadores com Python mais antigo.
- O `iniciar.bat` confere se as bibliotecas estão instaladas toda vez que roda. Se a primeira instalação foi interrompida ou falhou, ele termina a instalação em vez de tentar ligar o servidor sem elas.
- O `iniciar.bat` recria o ambiente `.venv` se ele estiver danificado ou tiver sido criado com Python antigo, e avisa (abrindo o site do Python) quando não há Python 3.10+ instalado.
- O navegador só abre quando o servidor já está pronto, e a janela fica aberta mostrando o erro se o servidor parar.
- O atalho MechHub (`abrir_mechhub.pyw`) percebe na hora quando o servidor não consegue ligar e abre o `iniciar.bat` para consertar, em vez de abrir uma página que não carrega.

### Testes
- 72 testes passando com Python 3.10 e 3.14, com as versões mínimas e as mais novas das bibliotecas.
- Instalação testada numa cópia limpa do projeto com um `.venv` sem bibliotecas.

## v1.1.0 — 17/11/2026

Novo visual e acesso rápido.

### Visual
- Nova paleta "Oficina": grafite, cinza aço e laranja segurança como único acento. Gráficos e PDFs usam as mesmas cores.
- Nova fonte (IBM Plex Sans), menu lateral, barra superior e tela de login redesenhados.
- Hierarquia: o torque na saída é o número principal do conjunto; o painel destaca o GearTech e os últimos conjuntos.
- Proximidade: cada alerta de projeto aparece na linha do estágio, com o botão "Corrigir este estágio". No formulário, cada erro aparece embaixo do campo.
- Reconhecimento: cada tipo de estágio tem um ícone próprio, usado em todas as telas.

### Acesso rápido
- Atalho **MechHub** na Área de Trabalho e no Menu Iniciar (`criar_atalho.py`), que liga o servidor sem janela e abre o navegador.
- `parar_mechhub.pyw` para desligar o servidor.
- `iniciar.bat` também funciona quando só o comando `py` está instalado.

### Qualidade
- 72 testes automatizados (2 novos, para os erros e alertas exibidos no lugar certo).

## v1.0.0 — 17/11/2026

Primeira entrega do Módulo 3 (GearTech) na plataforma MechHub.

### Plataforma (base comum)
- Login, cadastro com organização e saída; senhas com hash.
- Painel com os 10 módulos, indicadores e atividade recente.
- Serviços compartilhados: gráficos (Plotly), relatórios PDF (ReportLab), histórico e integração.
- Números e datas no padrão brasileiro.

### GearTech
- Cadastro de conjuntos de transmissão com até 10 estágios (engrenagens retas e helicoidais, polias e correia, corrente, sem-fim).
- Cálculo de relação de transmissão, rotação, torque e potência por eixo.
- Diâmetros primitivos, velocidade periférica e forças no dente (Ft, Fr, Fa).
- Simulação estágio a estágio com pré-visualização sem salvar.
- Simulação de operação variando rotação ou potência do motor (NumPy).
- Calculadoras rápidas com histórico salvo.
- Comparação de configurações com destaques e gráficos.
- Relatórios em PDF e exportação CSV.
- Alertas de projeto: interferência, relação alta, velocidade excessiva, sem-fim autotravante.

### Integração GearTech → MechCalc
- Publicação dos esforços por eixo pelo contrato `TransmissionLoad`.
- Versão mínima do MechCalc que verifica eixos à torção com os dados recebidos.
- Republicação automática ao editar e retirada ao excluir.

### Qualidade
- 70 testes automatizados (Pytest).
- Documentação de fórmulas, integração e guia para a defesa.
