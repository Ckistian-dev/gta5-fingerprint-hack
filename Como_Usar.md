# Macro de Impressão Digital - GTA V

Este macro utiliza **Visão Computacional** (OpenCV) e **Simulação de Input Direto** (PyDirectInput) para resolver automaticamente o hack de impressões digitais no GTA V (Diamond Casino Heist e Cayo Perico).

O executável já compilado e pronto para uso está localizado em:
`dist/GTA_Fingerprint_Macro.exe`

---

## 🚀 Como Usar

### 1. Requisitos do Jogo
Para que a captura de tela e simulação funcionem perfeitamente, configure o seu GTA V com as seguintes opções:
* **Tipo de Tela:** **Modo Janela** (pode ser ativado nas configurações do jogo ou pressionando `Alt Esquerdo + Enter`). Se o jogo estiver em Tela Cheia Exclusiva, o macro não conseguirá capturar a tela.
* **Resolução Recomendada:** **1920x1080** com proporção **16:9**.
* **Executar como Administrador:** Execute o `GTA_Fingerprint_Macro.exe` clicando com o botão direito e selecionando **"Executar como Administrador"**.

### 2. Passo a Passo

1. **Abra o Macro:** Dê um duplo clique no arquivo `dist/GTA_Fingerprint_Macro.exe`.
2. **Abra o Hack no Jogo:** Fique na tela do hack de impressão digital.
3. **Resolução do Puzzle:**
   * Sempre que a tela do hack aparecer, **não clique em mais nada** além da tecla de atalho (**F9**). Mover o mouse ou clicar manualmente em outras células pode bagunçar a seleção das digitais feita pelo macro.
   * Pressione a tecla **F9** (ou clique no botão **RESOLVER (TESTE)** no painel).
   * O macro capturará a tela, identificará a digital correta, localizará os 4 componentes e fará a digitação ultrarrápida (com delay otimizado de `0.02s` para máxima velocidade). Ao terminar, ele pressionará **TAB** para enviar.

---

## 🛠️ Análise de Similaridade de Alta Precisão (Baseada em Modelos)

1. O macro realiza um crop na área da digital alvo e a compara com os 4 modelos de digitais oficiais da pasta `digitais_disponiveis/` usando **Template Matching Normalizado** (`cv2.TM_CCOEFF_NORMED`) do OpenCV.
2. Identificada a digital correta (Digital 0, 1, 2 ou 3), o macro carrega as 4 imagens de componentes correspondentes salvos em `combinacoes_para_cada_digital/X/`.
3. Cada uma das 8 imagens de componentes da tela do jogo é recortada e comparada diretamente (1:1) contra as 4 imagens de modelo corretas.
4. As 4 células com as maiores taxas de correlação são selecionadas, e o macro calcula a rota de digitação e as seleciona, seguido por um clique na tecla **TAB** para confirmar.
5. **Portabilidade:** Todos os recursos e imagens de referência são embutidos diretamente no arquivo executável final, garantindo que ele funcione como um arquivo único sem dependências externas de imagens.
