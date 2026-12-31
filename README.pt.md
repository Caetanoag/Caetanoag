# Caetano A. Gonçalves

**Desenvolvedor de software | Computação científica · Computação gráfica · Robótica**

[English](README.md) · [LinkedIn](https://linkedin.com/in/caetanoag) · [Repositórios](https://github.com/Caetanoag?tab=repositories)

Sou desenvolvedor de software e estudante do curso técnico em Informática para Internet no IFRS, Campus Rio Grande.

Exploro como modelos matemáticos e algoritmos podem ser transformados em simulações computacionais, visualizações científicas e ferramentas de engenharia. Meus interesses atuais incluem métodos numéricos, geometria computacional, percepção robótica e sistemas autônomos.

Também sou fundador da [Paraelio](https://github.com/Paraelio), uma organização independente de desenvolvimento de software open source.

**Disponível para oportunidades de estágio, desenvolvimento de software júnior e pesquisa aplicada.**

## Projeto em destaque

### [Math2STL](https://github.com/Paraelio/Math2STL)

De equações matemáticas a modelos físicos.

Desenvolvido para atender demandas educacionais no IFRS, o Math2STL combina geometria computacional, análise simbólica e visualização científica para gerar modelos destinados à impressão 3D e ao corte a laser.

<p align="center">
  <a href="https://github.com/Paraelio/Math2STL">
    <img src="https://raw.githubusercontent.com/Paraelio/Math2STL/main/assets/mount_with_paraelio_logo.png" alt="Superfície matemática montada sobre base de MDF" width="80%">
  </a>
</p>

- Modelagem de superfícies explícitas, paramétricas e implícitas, malhas adaptativas e validação geométrica.
- Análise matemática interativa, interfaces desktop e CLI e exportação para fabricação.
- Testes automatizados e binários para Linux e Windows.

**Resultado de engenharia:** no benchmark documentado de uma superfície com pico localizado, a malha adaptativa reduziu a quantidade de triângulos de 66.560 para 7.848 (88,2% a menos), enquanto o erro máximo de altura medido passou de 0,0152 mm para 0,0162 mm. [Benchmark e instruções de reprodução](https://github.com/Paraelio/Math2STL#adaptive-meshing).

Python · PyVista · VTK · Tkinter

[Código-fonte](https://github.com/Paraelio/Math2STL) · [Download](https://github.com/Paraelio/Math2STL/releases/latest)

## Computação científica e computação gráfica

Implementações pessoais desenvolvidas para estudar modelos matemáticos, métodos numéricos e algoritmos.

| Demonstração | Projeto |
| --- | --- |
| <a href="https://github.com/Caetanoag/gray-scott-diffusion"><img src="https://raw.githubusercontent.com/Caetanoag/gray-scott-diffusion/main/assets/demonstration.gif" width="220" alt="Padrões emergentes na simulação de Gray-Scott"></a> | **[Gray-Scott Reaction-Diffusion](https://github.com/Caetanoag/gray-scott-diffusion)**<br>Simulação interativa de equações acopladas de reação-difusão, utilizando integração explícita de Euler, um Laplaciano discreto e buffer duplo.<br><br>C# · .NET · Raylib |
| <a href="https://github.com/Caetanoag/raycasting-dda"><img src="https://raw.githubusercontent.com/Caetanoag/raycasting-dda/main/assets/preview.png" width="220" alt="Travessia de raios por DDA em um ambiente com obstáculos"></a> | **[DDA Raycasting](https://github.com/Caetanoag/raycasting-dda)**<br>Travessia de uma grade com o algoritmo Digital Differential Analyzer para calcular interseções entre raios e obstáculos, como base para simulação de sensores e percepção robótica.<br><br>Lua · LÖVE |
| <a href="https://github.com/Caetanoag/lua-marcher"><img src="https://raw.githubusercontent.com/Caetanoag/lua-marcher/main/assets/preview.png" width="220" alt="Visualização de metaballs com Marching Squares"></a> | **[Lua Marcher](https://github.com/Caetanoag/lua-marcher)**<br>Implementação reutilizável de Marching Squares para extrair contornos de campos escalares, demonstrada com metaballs em tempo real e interpolação linear.<br><br>Lua · LÖVE |

### Bibliotecas e experimentos

- **[GraphiCS](https://github.com/Caetanoag/GraphiCS):** biblioteca C# em desenvolvimento para computação científica, computação gráfica e simulações numéricas, expandida conforme as necessidades dos meus projetos pessoais.
- **[Vectra](https://github.com/Caetanoag/Vectra):** biblioteca TypeScript para computação gráfica 2D, álgebra linear e transformações geométricas sobre a Canvas API.
- **[LiDAR Visualizer](https://github.com/Caetanoag/lidar-visualizer):** experimento inicial de simulação de um sensor LiDAR simplificado, baseado na minha implementação de raycasting por DDA.

## Outros projetos de engenharia de software

Aplicações selecionadas desenvolvidas na Paraelio.

| Projeto | Aspectos de engenharia |
| --- | --- |
| **[Paraelio Music](https://github.com/Paraelio/music-player)** | Cliente desktop nativo para Linux em C++ e Qt/QML, com backend de reprodução separado, IPC por sockets Unix, builds automatizados e empacotamento de versões. |
| **[Axioma](https://github.com/Paraelio/axioma)** | Editor LaTeX self-hosted com compilação de PDF no servidor, controle de acesso por papéis, APIs REST, PostgreSQL e implantação com Docker. |

## Contribuições open source

- **[Kalker](https://github.com/PaddiM8/kalker):** correções na notação de engenharia, incluindo zero, valores imaginários e expoentes pequenos. [PR #190](https://github.com/PaddiM8/kalker/pull/190) · [PR #192](https://github.com/PaddiM8/kalker/pull/192).
- **[ytm-player](https://github.com/peternaame-boop/ytm-player):** implementação da seleção de músicas pela posição na fila, com suporte via CLI e IPC. [PR #198](https://github.com/peternaame-boop/ytm-player/pull/198).

## Competências técnicas

| Área | Tecnologias e práticas |
| --- | --- |
| Programação | C#, C, C++, Python, Lua, TypeScript, JavaScript, Go |
| Computação científica e gráfica | Simulação numérica, álgebra linear, geometria computacional, Raylib, LÖVE, PyVista, VTK |
| Sistemas e desktop | Linux, Qt/QML, CMake, Bash, IPC |
| Web e backend | HTML, CSS, APIs REST, Bun, Node.js, Express, SQL, PostgreSQL, Redis |
| Engenharia de software | Git, testes automatizados, documentação técnica, Docker, GitHub Actions, CI/CD |

**Idiomas:** Português (nativo) · Inglês (avançado)

## Contato

[LinkedIn](https://linkedin.com/in/caetanoag) · [E-mail](mailto:caetanogoncalves.alves@gmail.com) · [Paraelio](https://github.com/Paraelio)
