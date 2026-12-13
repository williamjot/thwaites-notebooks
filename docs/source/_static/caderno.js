/**
 * Caderno minimalista de demonstrações matemáticas
 * - Folha branco leite (#faf8f2) com pautas vermelhas transparentes desenhadas em canvas dedicado
 * - Somente 3 cores (preto, azul, vermelho), borracha e espessura ajustável
 * - Sensibilidade real à pressão da mesa digitalizadora (Pointer Events + getCoalescedEvents + palm rejection)
 * - Salvamento automático por página do site em IndexedDB
 */
(function () {
    "use strict";

    const DB_NAME = "thwaites_caderno_db";
    const STORE_NAME = "paginas";
    const CANVAS_W = 1400;
    const CANVAS_H = 2000;
    const LINHA_PASSO = 52;      // Espaçamento das pautas horizontais
    const MARGEM_X = 110;        // Margem vertical discreta à esquerda
    const TOPO_PAUTA = 96;       // Cabeçalho da folha

    const PAGE_KEY = (window.location.pathname || "/index.html").replace(/\/+$/, "") || "/index.html";

    let estado = {
        folhas: [{ img: null }],
        atual: 0,
    };

    let ferramenta = "caneta"; // caneta | borracha
    let cor = "#18181b";
    let espessura = 2.8;
    let desenhando = false;
    let activePointerId = null;
    let ultimoPt = null;
    let pressaoSuave = 0.5;
    let viuCaneta = false;

    let undoStack = [];
    let redoStack = [];
    const MAX_UNDO = 30;

    let db = null;
    let saveTimer = null;

    // -- IndexedDB ------------------------------------------------------------
    function abrirDB() {
        return new Promise((resolve) => {
            if (!window.indexedDB) return resolve(null);
            const req = indexedDB.open(DB_NAME, 1);
            req.onupgradeneeded = (e) => {
                const d = e.target.result;
                if (!d.objectStoreNames.contains(STORE_NAME)) {
                    d.createObjectStore(STORE_NAME);
                }
            };
            req.onsuccess = (e) => resolve(e.target.result);
            req.onerror = () => resolve(null);
        });
    }

    function carregarPaginaDB() {
        return new Promise((resolve) => {
            if (!db) return resolve(null);
            const tx = db.transaction(STORE_NAME, "readonly");
            const req = tx.objectStore(STORE_NAME).get(PAGE_KEY);
            req.onsuccess = () => resolve(req.result || null);
            req.onerror = () => resolve(null);
        });
    }

    function salvarPaginaDB() {
        if (!db) return;
        const tx = db.transaction(STORE_NAME, "readwrite");
        tx.objectStore(STORE_NAME).put(estado, PAGE_KEY);
    }

    // -- Desenho da folha branco leite + pautas vermelhas transparentes -------
    function desenharPauta(bgCtx) {
        bgCtx.clearRect(0, 0, CANVAS_W, CANVAS_H);

        // Fundo branco leite
        bgCtx.fillStyle = "#faf8f2";
        bgCtx.fillRect(0, 0, CANVAS_W, CANVAS_H);

        // Pautas horizontais vermelhas transparentes
        bgCtx.strokeStyle = "rgba(185, 28, 28, 0.20)";
        bgCtx.lineWidth = 1.6;
        for (let y = TOPO_PAUTA; y < CANVAS_H - 30; y += LINHA_PASSO) {
            bgCtx.beginPath();
            bgCtx.moveTo(0, y + 0.5);
            bgCtx.lineTo(CANVAS_W, y + 0.5);
            bgCtx.stroke();
        }

        // Margem vertical esquerda vermelha transparente
        bgCtx.strokeStyle = "rgba(185, 28, 28, 0.30)";
        bgCtx.lineWidth = 1.8;
        bgCtx.beginPath();
        bgCtx.moveTo(MARGEM_X + 0.5, 0);
        bgCtx.lineTo(MARGEM_X + 0.5, CANVAS_H);
        bgCtx.stroke();
    }

    // -- Interface minimalista ------------------------------------------------
    function montarUI() {
        const fab = document.createElement("button");
        fab.id = "thw-caderno-fab";
        fab.type = "button";
        fab.title = "Abrir caderno de demonstrações";
        fab.innerHTML = "<span>&#9998;</span><span>Caderno</span>";
        document.body.appendChild(fab);

        const panel = document.createElement("aside");
        panel.id = "thw-caderno-panel";
        panel.setAttribute("aria-label", "Caderno de demonstrações");
        panel.innerHTML = `
            <div id="thw-caderno-resizer" title="Arraste para redimensionar"></div>
            <div class="thw-cad-bar">
                <div class="thw-cad-left">
                    <button type="button" class="thw-cad-color ativo" data-color="#18181b" style="background:#18181b" title="Preto"></button>
                    <button type="button" class="thw-cad-color" data-color="#1d4ed8" style="background:#1d4ed8" title="Azul"></button>
                    <button type="button" class="thw-cad-color" data-color="#b91c1c" style="background:#b91c1c" title="Vermelho"></button>
                    <span class="thw-cad-sep"></span>
                    <span class="thw-cad-dot-wrap"><span id="thw-cad-dot"></span></span>
                    <input type="range" id="thw-cad-size" class="thw-cad-range" min="0.8" max="9" step="0.2" value="2.8" title="Espessura da caneta">
                    <span class="thw-cad-sep"></span>
                    <button type="button" class="thw-cad-btn" id="thw-cad-eraser" title="Borracha">Borracha</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-undo" title="Desfazer (Ctrl+Z)">&#8630;</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-redo" title="Refazer (Ctrl+Y)">&#8631;</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-clear" title="Limpar folha">Limpar</button>
                </div>
                <div class="thw-cad-right">
                    <button type="button" class="thw-cad-btn" id="thw-cad-prev" title="Folha anterior">&lt;</button>
                    <span class="thw-cad-page-ind" id="thw-cad-page-ind">1/1</span>
                    <button type="button" class="thw-cad-btn" id="thw-cad-next" title="Próxima folha">&gt;</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-add" title="Nova folha">+</button>
                    <span class="thw-cad-sep"></span>
                    <button type="button" class="thw-cad-btn" id="thw-cad-png" title="Baixar folha como PNG">PNG</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-full" title="Tela cheia">&#9974;</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-close" title="Fechar (Esc)">&#10005;</button>
                </div>
            </div>

            <div class="thw-cad-stage">
                <div class="thw-cad-sheet">
                    <canvas id="thw-caderno-bg" width="${CANVAS_W}" height="${CANVAS_H}"></canvas>
                    <canvas id="thw-caderno-canvas" width="${CANVAS_W}" height="${CANVAS_H}"></canvas>
                </div>
            </div>
        `;
        document.body.appendChild(panel);
        return { fab, panel };
    }

    // -- Inicialização --------------------------------------------------------
    async function iniciar() {
        const { fab, panel } = montarUI();
        const bgCanvas = document.getElementById("thw-caderno-bg");
        const bgCtx = bgCanvas.getContext("2d");
        const canvas = document.getElementById("thw-caderno-canvas");
        const ctx = canvas.getContext("2d", { desynchronized: true });

        const dotEl = document.getElementById("thw-cad-dot");
        const sizeEl = document.getElementById("thw-cad-size");
        const eraserBtn = document.getElementById("thw-cad-eraser");
        const pageInd = document.getElementById("thw-cad-page-ind");

        desenharPauta(bgCtx);

        function atualizarIndicadorEspessura() {
            const d = Math.max(3, Math.min(14, espessura * 1.55));
            dotEl.style.width = d + "px";
            dotEl.style.height = d + "px";
            dotEl.style.background = ferramenta === "borracha" ? "#a1a1aa" : cor;
        }
        atualizarIndicadorEspessura();

        db = await abrirDB();
        const salvo = await carregarPaginaDB();
        if (salvo && Array.isArray(salvo.folhas) && salvo.folhas.length > 0) {
            estado = salvo;
            if (estado.atual >= estado.folhas.length) estado.atual = 0;
        }

        function agendarSalvamento() {
            clearTimeout(saveTimer);
            saveTimer = setTimeout(() => {
                estado.folhas[estado.atual].img = canvas.toDataURL("image/png");
                salvarPaginaDB();
            }, 300);
        }

        function salvarFolhaImediato() {
            estado.folhas[estado.atual].img = canvas.toDataURL("image/png");
            salvarPaginaDB();
        }

        function empurrarUndo() {
            undoStack.push(canvas.toDataURL("image/png"));
            if (undoStack.length > MAX_UNDO) undoStack.shift();
            redoStack = [];
        }

        function desenharImagemNoCanvas(dataUrl) {
            ctx.clearRect(0, 0, CANVAS_W, CANVAS_H);
            if (!dataUrl) return;
            const img = new Image();
            img.onload = () => {
                ctx.clearRect(0, 0, CANVAS_W, CANVAS_H);
                ctx.drawImage(img, 0, 0, CANVAS_W, CANVAS_H);
            };
            img.src = dataUrl;
        }

        function renderizarFolhaAtual() {
            const f = estado.folhas[estado.atual];
            pageInd.textContent = `${estado.atual + 1}/${estado.folhas.length}`;
            undoStack = [];
            redoStack = [];
            desenharImagemNoCanvas(f.img);
        }

        // Mapeamento preciso de coordenadas + curva real de pressão da caneta
        function pontoDoEvento(e) {
            const rect = canvas.getBoundingClientRect();
            const scaleX = CANVAS_W / rect.width;
            const scaleY = CANVAS_H / rect.height;
            const ehCaneta = e.pointerType === "pen";
            if (ehCaneta) viuCaneta = true;

            // Pressão real para caneta (0..1); fallback neutro para mouse
            const pBruta = ehCaneta ? (e.pressure > 0 ? e.pressure : 0.05) : 0.48;
            pressaoSuave = 0.35 * pressaoSuave + 0.65 * pBruta;

            return {
                x: (e.clientX - rect.left) * scaleX,
                y: (e.clientY - rect.top) * scaleY,
                p: pressaoSuave,
                ehCaneta,
            };
        }

        function larguraPorPressao(p, ehCaneta, modoBorracha) {
            if (modoBorracha) {
                const fator = ehCaneta ? 0.5 + 1.8 * p : 1.0;
                return Math.max(14, espessura * 6.5 * fator);
            }
            if (!ehCaneta) {
                return Math.max(1.2, espessura * 1.45);
            }
            // Resposta exponencial perceptível: toque leve = bem fino; pressão forte = grosso
            const pCurva = Math.pow(Math.max(0.02, p), 1.35);
            return Math.max(0.7, espessura * (0.20 + 2.60 * pCurva));
        }

        function desenharSegmento(p0, p1, modoBorracha) {
            ctx.save();
            ctx.lineCap = "round";
            ctx.lineJoin = "round";
            const pMedio = 0.5 * (p0.p + p1.p);
            const w = larguraPorPressao(pMedio, p1.ehCaneta, modoBorracha);

            if (modoBorracha) {
                ctx.globalCompositeOperation = "destination-out";
                ctx.strokeStyle = "rgba(0,0,0,1)";
            } else {
                ctx.globalCompositeOperation = "source-over";
                ctx.strokeStyle = cor;
            }
            ctx.lineWidth = w;
            ctx.beginPath();
            ctx.moveTo(p0.x, p0.y);
            ctx.lineTo(p1.x, p1.y);
            ctx.stroke();
            ctx.restore();
        }

        function ehBorrachaAtiva(e) {
            return ferramenta === "borracha" || (e.pointerType === "pen" && (e.buttons === 32 || e.button === 5));
        }

        canvas.addEventListener("pointerdown", (e) => {
            // Rejeição automática de palma quando uma mesa digitalizadora já foi detectada
            if (viuCaneta && e.pointerType === "touch") return;
            if (e.button !== 0 && e.button !== 5 && e.pointerType !== "pen") return;
            e.preventDefault();
            canvas.setPointerCapture(e.pointerId);
            empurrarUndo();
            desenhando = true;
            activePointerId = e.pointerId;
            pressaoSuave = e.pointerType === "pen" && e.pressure > 0 ? e.pressure : 0.48;
            ultimoPt = pontoDoEvento(e);
            desenharSegmento(
                ultimoPt,
                { x: ultimoPt.x + 0.1, y: ultimoPt.y + 0.1, p: ultimoPt.p, ehCaneta: ultimoPt.ehCaneta },
                ehBorrachaAtiva(e)
            );
        });

        canvas.addEventListener("pointermove", (e) => {
            if (!desenhando || e.pointerId !== activePointerId) return;
            e.preventDefault();
            const modoBorracha = ehBorrachaAtiva(e);
            const eventos = typeof e.getCoalescedEvents === "function" ? e.getCoalescedEvents() : [e];
            const lista = eventos.length ? eventos : [e];
            for (const ev of lista) {
                const pt = pontoDoEvento(ev);
                desenharSegmento(ultimoPt, pt, modoBorracha);
                ultimoPt = pt;
            }
        });

        function finalizarTraco(e) {
            if (!desenhando || e.pointerId !== activePointerId) return;
            desenhando = false;
            activePointerId = null;
            ultimoPt = null;
            agendarSalvamento();
        }

        canvas.addEventListener("pointerup", finalizarTraco);
        canvas.addEventListener("pointercancel", finalizarTraco);

        // -- Controles --------------------------------------------------------
        fab.addEventListener("click", () => {
            panel.classList.add("aberto");
            fab.style.display = "none";
            renderizarFolhaAtual();
        });

        document.getElementById("thw-cad-close").addEventListener("click", () => {
            salvarFolhaImediato();
            panel.classList.remove("aberto");
            fab.style.display = "inline-flex";
        });

        document.getElementById("thw-cad-full").addEventListener("click", () => {
            panel.classList.toggle("tela-cheia");
        });

        panel.querySelectorAll("[data-color]").forEach((btn) => {
            btn.addEventListener("click", () => {
                cor = btn.dataset.color;
                ferramenta = "caneta";
                eraserBtn.classList.remove("ativo");
                panel.querySelectorAll("[data-color]").forEach((b) => b.classList.remove("ativo"));
                btn.classList.add("ativo");
                atualizarIndicadorEspessura();
            });
        });

        eraserBtn.addEventListener("click", () => {
            ferramenta = ferramenta === "borracha" ? "caneta" : "borracha";
            eraserBtn.classList.toggle("ativo", ferramenta === "borracha");
            atualizarIndicadorEspessura();
        });

        sizeEl.addEventListener("input", () => {
            espessura = parseFloat(sizeEl.value);
            atualizarIndicadorEspessura();
        });

        function desfazer() {
            if (!undoStack.length) return;
            redoStack.push(canvas.toDataURL("image/png"));
            desenharImagemNoCanvas(undoStack.pop());
            agendarSalvamento();
        }

        function refazer() {
            if (!redoStack.length) return;
            undoStack.push(canvas.toDataURL("image/png"));
            desenharImagemNoCanvas(redoStack.pop());
            agendarSalvamento();
        }

        document.getElementById("thw-cad-undo").addEventListener("click", desfazer);
        document.getElementById("thw-cad-redo").addEventListener("click", refazer);

        document.getElementById("thw-cad-clear").addEventListener("click", () => {
            if (!confirm("Limpar esta folha?")) return;
            empurrarUndo();
            ctx.clearRect(0, 0, CANVAS_W, CANVAS_H);
            agendarSalvamento();
        });

        document.getElementById("thw-cad-prev").addEventListener("click", () => {
            if (estado.atual === 0) return;
            salvarFolhaImediato();
            estado.atual -= 1;
            renderizarFolhaAtual();
        });

        document.getElementById("thw-cad-next").addEventListener("click", () => {
            if (estado.atual >= estado.folhas.length - 1) return;
            salvarFolhaImediato();
            estado.atual += 1;
            renderizarFolhaAtual();
        });

        document.getElementById("thw-cad-add").addEventListener("click", () => {
            salvarFolhaImediato();
            estado.folhas.push({ img: null });
            estado.atual = estado.folhas.length - 1;
            renderizarFolhaAtual();
            salvarPaginaDB();
        });

        document.getElementById("thw-cad-png").addEventListener("click", () => {
            const out = document.createElement("canvas");
            out.width = CANVAS_W;
            out.height = CANVAS_H;
            const octx = out.getContext("2d");
            octx.drawImage(bgCanvas, 0, 0);
            octx.drawImage(canvas, 0, 0);
            const a = document.createElement("a");
            const slug = PAGE_KEY.replace(/[^a-zA-Z0-9_-]+/g, "_").replace(/^_|_$/g, "") || "pagina";
            a.download = `caderno_${slug}_f${estado.atual + 1}.png`;
            a.href = out.toDataURL("image/png");
            a.click();
        });

        // Redimensionamento lateral
        const resizer = document.getElementById("thw-caderno-resizer");
        let redim = false;
        resizer.addEventListener("pointerdown", (e) => {
            redim = true;
            resizer.setPointerCapture(e.pointerId);
        });
        resizer.addEventListener("pointermove", (e) => {
            if (!redim) return;
            panel.classList.remove("tela-cheia");
            panel.style.width = Math.max(340, Math.min(window.innerWidth, window.innerWidth - e.clientX)) + "px";
        });
        resizer.addEventListener("pointerup", () => { redim = false; });

        // Atalhos
        window.addEventListener("keydown", (e) => {
            if (!panel.classList.contains("aberto")) return;
            if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z") {
                e.preventDefault();
                if (e.shiftKey) refazer(); else desfazer();
            } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "y") {
                e.preventDefault();
                refazer();
            } else if (e.key === "Escape") {
                salvarFolhaImediato();
                panel.classList.remove("aberto");
                fab.style.display = "inline-flex";
            }
        });
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", iniciar);
    } else {
        iniciar();
    }
})();
