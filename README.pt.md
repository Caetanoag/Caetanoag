<p align="center">
  <img src="assets/caetanoag-logo.svg" alt="Caetanoag — Software Developer | Web & Systems — Founder @ Paraelio" width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> · <b>Português</b>
</p>

Sou Caetano A. Gonçalves, desenvolvedor de software e fundador da [Paraelio](https://github.com/Paraelio), uma organização independente dedicada a aplicações e ferramentas de desenvolvimento práticas, eficientes e confiáveis.

Trabalho com aplicações nativas para Linux, software web self-hosted, computação científica e automação de engenharia. Estudo Informática para Internet no IFRS e tenho experiência em tecnologia educacional, matemática aplicada e fabricação digital.

**Disponível para oportunidades de estágio e desenvolvimento de software júnior.**

[LinkedIn](https://linkedin.com/in/caetanoag) · [Paraelio](https://github.com/Paraelio) · [Repositórios](https://github.com/Caetanoag?tab=repositories)

## Projetos selecionados

### [Math2STL](https://github.com/Paraelio/Math2STL)

**De equações matemáticas a modelos físicos.**

Desenvolvido para atender demandas educacionais no IFRS, o Math2STL combina geometria computacional, análise simbólica e visualização científica para gerar modelos destinados à impressão 3D e ao corte a laser.

<p align="center">
  <a href="https://github.com/Paraelio/Math2STL">
    <img src="https://raw.githubusercontent.com/Paraelio/Math2STL/main/assets/mount_with_paraelio_logo.png" alt="Superfície matemática montada sobre base de MDF" width="80%">
  </a>
</p>

- Superfícies explícitas, paramétricas e implícitas; malhas adaptativas e validação geométrica.
- Interfaces desktop e CLI, análise interativa e exportação para fabricação.
- Testes automatizados, análise estática e binários para Linux e Windows.

**Resultado de engenharia:** em uma superfície com pico localizado, a malha adaptativa reduziu a quantidade de triângulos de 66.560 para 7.848 (88,2% a menos), com erro máximo de altura medido passando de 0,0152 mm para 0,0162 mm. [Benchmark](https://github.com/Paraelio/Math2STL#adaptive-meshing).

Python · PyVista · VTK · Tkinter

[Código-fonte](https://github.com/Paraelio/Math2STL) · [Download](https://github.com/Paraelio/Math2STL/releases/latest)

### [Paraelio Music](https://github.com/Paraelio/music-player)

**Cliente desktop nativo do YouTube Music para Linux.**

Uma experiência dedicada à descoberta de músicas, reprodução, acesso à biblioteca e gerenciamento de filas.

<p align="center">
  <a href="https://github.com/Paraelio/music-player">
    <img src="https://raw.githubusercontent.com/Paraelio/music-player/main/assets/queue.png" alt="Fila de reprodução do Paraelio Music" width="80%">
  </a>
</p>

- Interface nativa em C++ e Qt/QML com backend de reprodução separado.
- IPC por sockets Unix, gerenciamento do ciclo de vida do backend e reconexão automática.
- Testes automatizados, builds com CMake, empacotamento, checksums e atualização integrada.

C++17 · Qt · QML · Linux · IPC

[Código-fonte](https://github.com/Paraelio/music-player) · [Download](https://github.com/Paraelio/music-player/releases/latest)

### [Agent Toolkit](https://github.com/Paraelio/agent-toolkit)

**Camada de execução determinística para agentes de programação com IA.**

Transfere tarefas repetitivas de engenharia do ciclo de raciocínio do modelo para ferramentas CLI estruturadas de inspeção Git, diagnóstico, análise de testes e verificação.

- Saída JSON limitada, fluxos reproduzíveis e evidências locais.
- Integração independente de provedor com agentes capazes de executar comandos.

**Resultado de engenharia:** em uma amostra de diagnóstico C++, a saída padrão caiu de 30.685 para 1.896 bytes (94%); um fluxo de verificação passou de sete chamadas para uma. As métricas representam tamanho da saída e quantidade de chamadas, não economia de tokens. [Metodologia](https://github.com/Paraelio/agent-toolkit/blob/main/docs/benchmarks/results.md).

Go · CLI · Ferramentas de desenvolvimento · Automação

[Código-fonte](https://github.com/Paraelio/agent-toolkit) · [Download](https://github.com/Paraelio/agent-toolkit/releases/latest)

### [Axioma](https://github.com/Paraelio/axioma)

**Editor LaTeX self-hosted para escrita acadêmica e científica.**

Ambiente web para organizar, escrever e compilar documentos LaTeX em infraestrutura controlada pelo usuário.

<p align="center">
  <a href="https://github.com/Paraelio/axioma">
    <img src="https://raw.githubusercontent.com/Paraelio/axioma/main/assets/editor-dark.png" alt="Editor Axioma e visualização de PDF" width="80%">
  </a>
</p>

- API REST, validação de requisições, autenticação por tokens e controle de acesso por papéis.
- Compilação de PDF no servidor, espaços de trabalho, histórico de arquivos e comentários.
- Testes de integração, builds de contêineres e implantação self-hosted.

TypeScript · Bun · Express · PostgreSQL · Docker

[Código-fonte](https://github.com/Paraelio/axioma) · [Releases](https://github.com/Paraelio/axioma/releases)

### [Vectra](https://github.com/Caetanoag/Vectra)

Biblioteca TypeScript para computação gráfica 2D no navegador, com operações vetoriais e matriciais, transformações geométricas e primitivas de desenho sobre a Canvas API.

TypeScript · Computação gráfica · Álgebra linear

## Contribuições open source

- **[Kalker](https://github.com/PaddiM8/kalker)** — Melhorias na notação de engenharia, tratamento de casos numéricos e overflow, com testes de regressão. [PR #190](https://github.com/PaddiM8/kalker/pull/190) · [PR #192](https://github.com/PaddiM8/kalker/pull/192).
- **[ytm-player](https://github.com/peternaame-boop/ytm-player)** — Implementação de `ytm play-index`, adicionando suporte CLI e IPC à seleção de músicas pela posição na fila. [PR #198](https://github.com/peternaame-boop/ytm-player/pull/198).

## Pesquisa e formação

**IFRS — Cultura Maker / CITec · Bolsista de tecnologia (2025–2026)**

- Apoio a atividades de programação, robótica, eletrônica e fabricação digital que alcançaram mais de 100 estudantes em 2025.
- Participação em 15 oficinas que ofereceram 225 vagas em 2026.
- Desenvolvimento de software educacional e protótipos, levantamento de requisitos e documentação técnica.
- Contribuição para quatro resumos científicos apresentados entre 2025 e 2026.

**Formação e conquistas**

- IFRS, Campus Rio Grande — Técnico integrado em Informática para Internet (2025–2028, previsão).
- IMPA — Programa de Iniciação Científica Jr. em matemática, PIC/OBMEP (2025 e 2026).
- OBMEP — Duas medalhas de bronze estaduais.
- OBA — Uma medalha de prata nacional.

## Competências técnicas

| Área | Tecnologias e práticas |
| --- | --- |
| Linguagens | TypeScript, JavaScript, C, C++, Python, Go |
| Web e backend | HTML, CSS, Bun, Node.js, Express, APIs REST |
| Bancos de dados | SQL, PostgreSQL, Redis |
| Sistemas | Linux, Qt, QML, CMake, Bash, IPC |
| Infraestrutura | Docker, Docker Compose, GitHub Actions, CI/CD |
| Engenharia | Algoritmos, estruturas de dados, Git, testes automatizados, documentação técnica |

**Idiomas:** Português (nativo) · Inglês (avançado)

**Interesses:** Programação de sistemas · Computação científica · Matemática aplicada · Computação gráfica · Ferramentas de desenvolvimento

## Contato

[LinkedIn](https://linkedin.com/in/caetanoag) · [E-mail](mailto:caetanogoncalves.alves@gmail.com) · [Paraelio](https://github.com/Paraelio)
