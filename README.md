# motor-desenho

Motor público de desenho animado vertical (personagens 2D num mundo 3D, three.js + Playwright, 1080x1920, 30 fps).
Cada execução renderiza UM vídeo, a partir de um pacote enviado pelo canal (cenas + narração pronta), e devolve o vídeo-base e a capa como artefato de 1 dia.

- Sem segredos, tokens, roteiros futuros ou dados de canal neste repositório.
- Só dispara por `workflow_dispatch` (quem tem acesso de escrita/token do dono). Nenhum workflow roda em pull request.
- Licenças: three.js (MIT) e a biblioteca toon de github.com/mromidev/claude-animated-shorts (MIT); kit em `kit/`.
