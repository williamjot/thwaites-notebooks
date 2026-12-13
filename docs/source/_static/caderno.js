/**
 * Caderno de Demonstrações Matemáticas com suporte nativo a Mesa Digitalizadora
 * - Pointer Events API (pressão real + getCoalescedEvents + rejeição de palma + borracha de caneta)
 * - Folhas pautada, quadriculada, pontilhada e branca
 * - Múltiplas folhas por página do site com salvamento automático em IndexedDB
 * - Exportação de folha como PNG (com pauta) e backup/restauração JSON
 */
(function () {
    "use strict";

    const DB_NAME = "thwaites_caderno_db";
    const STORE_NAME = "paginas";
    const CANVAS_W = 1400;
    const CANVAS_H = 1920;

    const PAGE_KEY = (window.location.pathname || "/index.html").replace(/\/+$/, "") || "/index.html";

    // Estado do caderno para a página atual
    let estado = {
        folhas: [{ img: null, texto: "", papel: "pautado" }],
        atual: 0,
    };

    let ferramenta = "caneta"; // caneta | marcatexto | borracha
    let cor = "#111827";
    let espessura = 2.6;
    let somenteCaneta = false;
    let desenhando = false;
    let activePointerId = null;
    let ultimoPt = null;

    // Pilhas de desfazer/refazer por sessão da folha atual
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

    function exportarTudoDB() {
        return new Promise((resolve) => {
            if (!db) return resolve({ [PAGE_KEY]: estado });
            const tx = db.transaction(STORE_NAME, "readonly");
            const store = tx.objectStore(STORE_NAME);
            const out = {};
            const req = store.openCursor();
            req.onsuccess = (e) => {
                const cur = e.target.result;
                if (cur) {
                    out[cur.key] = cur.value;
                    cur.continue();
                } else {
                    resolve(out);
                }
            };
            req.onerror = () => resolve({ [PAGE_KEY]: estado });
        });
    }

    function importarTudoDB(dados) {
        return new Promise((resolve) => {
            if (!db) return resolve();
            const tx = db.transaction(STORE_NAME, "readwrite");
            const store = tx.objectStore(STORE_NAME);
            Object.entries(dados).forEach(([k, v]) => {
                if (v && Array.isArray(v.folhas)) store.put(v, k);
            });
            tx.oncomplete = () => resolve();
            tx.onerror = () => resolve();
        });
    }

    // -- Construção da interface ----------------------------------------------
    function montarUI() {
        const fab = document.createElement("button");
        fab.id = "thw-caderno-fab";
        fab.type = "button";
        fab.title = "Abrir caderno de demonstrações (suporte a mesa digitalizadora)";
        fab.innerHTML = "<span>&#9998;</span><span>Abrir Caderno</span>";
        document.body.appendChild(fab);

        const panel = document.createElement("aside");
        panel.id = "thw-caderno-panel";
        panel.setAttribute("aria-label", "Caderno de demonstrações");
        panel.innerHTML = `
            <div id="thw-caderno-resizer" title="Arraste para redimensionar"></div>
            <div class="thw-cad-header">
                <div style="display:flex;align-items:center;min-width:0;">
                    <span class="thw-cad-title">&#9998; Caderno de Demonstrações</span>
                    <span class="thw-cad-status" id="thw-cad-status">Salvo</span>
                </div>
                <div style="display:flex;gap:5px;flex-shrink:0;">
                    <button type="button" class="thw-cad-btn thw-cad-btn-header" id="thw-cad-btn-full" title="Tela cheia">Tela cheia</button>
                    <button type="button" class="thw-cad-btn thw-cad-btn-header" id="thw-cad-btn-close" title="Fechar (Esc)">Fechar</button>
                </div>
            </div>

            <div class="thw-cad-toolbar">
                <div class="thw-cad-group">
                    <button type="button" class="thw-cad-btn ativo" data-tool="caneta">Caneta</button>
                    <button type="button" class="thw-cad-btn" data-tool="marcatexto">Marca-texto</button>
                    <button type="button" class="thw-cad-btn" data-tool="borracha">Borracha</button>
                </div>

                <div class="thw-cad-group">
                    <button type="button" class="thw-cad-color ativo" data-color="#111827" style="background:#111827" title="Preto"></button>
                    <button type="button" class="thw-cad-color" data-color="#1d4ed8" style="background:#1d4ed8" title="Azul"></button>
                    <button type="button" class="thw-cad-color" data-color="#b91c1c" style="background:#b91c1c" title="Vermelho"></button>
                    <button type="button" class="thw-cad-color" data-color="#15803d" style="background:#15803d" title="Verde"></button>
                    <input type="range" id="thw-cad-size" class="thw-cad-range" min="1" max="12" step="0.5" value="2.6" title="Espessura do traço">
                </div>

                <div class="thw-cad-group">
                    <select id="thw-cad-papel" class="thw-cad-select" title="Tipo de folha">
                        <option value="pautado">Pautado</option>
                        <option value="quadriculado">Quadriculado</option>
                        <option value="pontilhado">Pontilhado</option>
                        <option value="branco">Em branco</option>
                    </select>
                    <button type="button" class="thw-cad-btn" id="thw-cad-pen-only" title="Ignora toques de dedo/palma, aceita só caneta ou mouse">Só caneta: OFF</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-toggle-texto" title="Mostrar/ocultar caixa de notas digitadas">Notas</button>
                </div>

                <div class="thw-cad-group">
                    <button type="button" class="thw-cad-btn" id="thw-cad-undo" title="Desfazer (Ctrl+Z)">&#8630;</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-redo" title="Refazer (Ctrl+Y)">&#8631;</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-clear" title="Limpar esta folha">Limpar</button>
                </div>
            </div>

            <div class="thw-cad-stage">
                <div id="thw-caderno-texto-wrap">
                    <textarea id="thw-caderno-texto" placeholder="Anotações digitadas desta folha (fórmulas em LaTeX, observações, dúvidas)..."></textarea>
                </div>
                <div class="thw-cad-sheet-wrap papel-pautado" id="thw-cad-sheet-wrap">
                    <canvas id="thw-caderno-canvas" width="${CANVAS_W}" height="${CANVAS_H}"></canvas>
                </div>
            </div>

            <div class="thw-cad-footer">
                <div style="display:flex;align-items:center;gap:5px;">
                    <button type="button" class="thw-cad-btn" id="thw-cad-prev">&lt;</button>
                    <span id="thw-cad-page-ind">Folha 1 / 1</span>
                    <button type="button" class="thw-cad-btn" id="thw-cad-next">&gt;</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-add">+ Nova folha</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-del" title="Remover folha atual">Remover</button>
                </div>
                <div style="display:flex;align-items:center;gap:5px;">
                    <button type="button" class="thw-cad-btn" id="thw-cad-png" title="Baixar esta folha como imagem PNG">Baixar PNG</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-backup" title="Exportar backup JSON de todas as páginas">Backup JSON</button>
                    <button type="button" class="thw-cad-btn" id="thw-cad-restore" title="Restaurar backup JSON">Importar</button>
                    <input type="file" id="thw-cad-file" accept=".json" style="display:none;">
                </div>
            </div>
        `;
        document.body.appendChild(panel);
        return { fab, panel };
    }

    // -- Inicialização --------------------------------------------------------
    async function iniciar() {
        const { fab, panel } = montarUI();
        const canvas = document.getElementById("thw-caderno-canvas");
        const ctx = canvas.getContext("2d", { desynchronized: true });
        const sheetWrap = document.getElementById("thw-cad-sheet-wrap");
        const textoWrap = document.getElementById("thw-caderno-texto-wrap");
        const textoEl = document.getElementById("thw-caderno-texto");
        const statusEl = document.getElementById("thw-cad-status");
        const papelSel = document.getElementById("thw-cad-papel");
        const pageInd = document.getElementById("thw-cad-page-ind");
        const sizeEl = document.getElementById("thw-cad-size");
        const penOnlyBtn = document.getElementById("thw-cad-pen-only");

        db = await abrirDB();
        const salvo = await carregarPaginaDB();
        if (salvo && Array.isArray(salvo.folhas) && salvo.folhas.length > 0) {
            estado = salvo;
            if (estado.atual >= estado.folhas.length) estado.atual = 0;
        }

        function marcarStatus(msg) {
            statusEl.textContent = msg;
        }

        function agendarSalvamento() {
            marcarStatus("Salvando...");
            clearTimeout(saveTimer);
            saveTimer = setTimeout(() => {
                const f = estado.folhas[estado.atual];
                f.img = canvas.toDataURL("image/png");
                f.texto = textoEl.value;
                salvarPaginaDB();
                marcarStatus("Salvo automaticamente");
            }, 350);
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
            papelSel.value = f.papel || "pautado";
            sheetWrap.className = "thw-cad-sheet-wrap papel-" + (f.papel || "pautado");
            textoEl.value = f.texto || "";
            pageInd.textContent = `Folha ${estado.atual + 1} / ${estado.folhas.length}`;
            undoStack = [];
            redoStack = [];
            desenharImagemNoCanvas(f.img);
        }

        function salvarFolhaImediato() {
            const f = estado.folhas[estado.atual];
            f.img = canvas.toDataURL("image/png");
            f.texto = textoEl.value;
            salvarPaginaDB();
        }

        // Coordenadas do ponteiro mapeadas para a resolução interna do canvas
        function pontoDoEvento(e) {
            const rect = canvas.getBoundingClientRect();
            const scaleX = CANVAS_W / rect.width;
            const scaleY = CANVAS_H / rect.height;
            const pressao = e.pointerType === "pen" && e.pressure > 0 ? e.pressure : 0.55;
            return {
                x: (e.clientX - rect.left) * scaleX,
                y: (e.clientY - rect.top) * scaleY,
                p: pressao,
            };
        }

        function desenharSegmento(p0, p1, modoBorracha) {
            ctx.save();
            ctx.lineCap = "round";
            ctx.lineJoin = "round";
            const fatorPressao = 0.35 + 1.35 * p1.p;

            if (modoBorracha) {
                ctx.globalCompositeOperation = "destination-out";
                ctx.strokeStyle = "rgba(0,0,0,1)";
                ctx.lineWidth = Math.max(12, espessura * 6.0 * fatorPressao);
            } else if (ferramenta === "marcatexto") {
                ctx.globalCompositeOperation = "multiply";
                ctx.strokeStyle = "rgba(250, 204, 21, 0.32)";
                ctx.lineWidth = Math.max(16, espessura * 6.5);
            } else {
                ctx.globalCompositeOperation = "source-over";
                ctx.strokeStyle = cor;
                ctx.lineWidth = Math.max(1.0, espessura * 1.45 * fatorPressao);
            }

            ctx.beginPath();
            ctx.moveTo(p0.x, p0.y);
            ctx.lineTo(p1.x, p1.y);
            ctx.stroke();
            ctx.restore();
        }

        function ehBorrachaCaneta(e) {
            return ferramenta === "borracha" || (e.pointerType === "pen" && (e.buttons === 32 || e.button === 5));
        }

        canvas.addEventListener("pointerdown", (e) => {
            if (somenteCaneta && e.pointerType === "touch") return;
            if (e.button !== 0 && e.button !== 5 && e.pointerType !== "pen") return;
            e.preventDefault();
            canvas.setPointerCapture(e.pointerId);
            empurrarUndo();
            desenhando = true;
            activePointerId = e.pointerId;
            ultimoPt = pontoDoEvento(e);
            desenharSegmento(ultimoPt, { x: ultimoPt.x + 0.1, y: ultimoPt.y + 0.1, p: ultimoPt.p }, ehBorrachaCaneta(e));
        });

        canvas.addEventListener("pointermove", (e) => {
            if (!desenhando || e.pointerId !== activePointerId) return;
            e.preventDefault();
            const modoBorracha = ehBorrachaCaneta(e);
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

        // -- Controles de interface -------------------------------------------
        fab.addEventListener("click", () => {
            panel.classList.add("aberto");
            fab.style.display = "none";
            renderizarFolhaAtual();
        });

        document.getElementById("thw-cad-btn-close").addEventListener("click", () => {
            salvarFolhaImediato();
            panel.classList.remove("aberto");
            fab.style.display = "inline-flex";
        });

        document.getElementById("thw-cad-btn-full").addEventListener("click", (e) => {
            const full = panel.classList.toggle("tela-cheia");
            e.target.textContent = full ? "Dividir tela" : "Tela cheia";
        });

        panel.querySelectorAll("[data-tool]").forEach((btn) => {
            btn.addEventListener("click", () => {
                ferramenta = btn.dataset.tool;
                panel.querySelectorAll("[data-tool]").forEach((b) => b.classList.remove("ativo"));
                btn.classList.add("ativo");
            });
        });

        panel.querySelectorAll("[data-color]").forEach((btn) => {
            btn.addEventListener("click", () => {
                cor = btn.dataset.color;
                ferramenta = "caneta";
                panel.querySelectorAll("[data-color]").forEach((b) => b.classList.remove("ativo"));
                btn.classList.add("ativo");
                panel.querySelectorAll("[data-tool]").forEach((b) => b.classList.toggle("ativo", b.dataset.tool === "caneta"));
            });
        });

        sizeEl.addEventListener("input", () => {
            espessura = parseFloat(sizeEl.value);
        });

        papelSel.addEventListener("change", () => {
            estado.folhas[estado.atual].papel = papelSel.value;
            sheetWrap.className = "thw-cad-sheet-wrap papel-" + papelSel.value;
            agendarSalvamento();
        });

        penOnlyBtn.addEventListener("click", () => {
            somenteCaneta = !somenteCaneta;
            penOnlyBtn.classList.toggle("ativo", somenteCaneta);
            penOnlyBtn.textContent = somenteCaneta ? "Só caneta: ON" : "Só caneta: OFF";
        });

        document.getElementById("thw-cad-toggle-texto").addEventListener("click", (e) => {
            const vis = textoWrap.classList.toggle("visivel");
            e.target.classList.toggle("ativo", vis);
        });

        textoEl.addEventListener("input", agendarSalvamento);

        function desfazer() {
            if (!undoStack.length) return;
            redoStack.push(canvas.toDataURL("image/png"));
            const prev = undoStack.pop();
            desenharImagemNoCanvas(prev);
            agendarSalvamento();
        }

        function refazer() {
            if (!redoStack.length) return;
            undoStack.push(canvas.toDataURL("image/png"));
            const nxt = redoStack.pop();
            desenharImagemNoCanvas(nxt);
            agendarSalvamento();
        }

        document.getElementById("thw-cad-undo").addEventListener("click", desfazer);
        document.getElementById("thw-cad-redo").addEventListener("click", refazer);

        document.getElementById("thw-cad-clear").addEventListener("click", () => {
            if (!confirm("Limpar todos os traços desta folha?")) return;
            empurrarUndo();
            ctx.clearRect(0, 0, CANVAS_W, CANVAS_H);
            agendarSalvamento();
        });

        // Navegação entre folhas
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
            const papelAtual = estado.folhas[estado.atual].papel || "pautado";
            estado.folhas.push({ img: null, texto: "", papel: papelAtual });
            estado.atual = estado.folhas.length - 1;
            renderizarFolhaAtual();
            salvarPaginaDB();
        });

        document.getElementById("thw-cad-del").addEventListener("click", () => {
            if (estado.folhas.length <= 1) {
                alert("O caderno precisa manter pelo menos uma folha.");
                return;
            }
            if (!confirm("Remover esta folha do caderno?")) return;
            estado.folhas.splice(estado.atual, 1);
            if (estado.atual >= estado.folhas.length) estado.atual = estado.folhas.length - 1;
            renderizarFolhaAtual();
            salvarPaginaDB();
        });

        // Exportar PNG com o fundo pautado/quadriculado desenhado
        document.getElementById("thw-cad-png").addEventListener("click", () => {
            const out = document.createElement("canvas");
            out.width = CANVAS_W;
            out.height = CANVAS_H;
            const octx = out.getContext("2d");
            octx.fillStyle = "#fffdf8";
            octx.fillRect(0, 0, CANVAS_W, CANVAS_H);

            const papel = estado.folhas[estado.atual].papel || "pautado";
            if (papel === "pautado") {
                octx.strokeStyle = "rgba(59, 130, 246, 0.28)";
                octx.lineWidth = 1.5;
                for (let y = 48; y < CANVAS_H; y += 48) {
                    octx.beginPath();
                    octx.moveTo(0, y);
                    octx.lineTo(CANVAS_W, y);
                    octx.stroke();
                }
                octx.strokeStyle = "rgba(220, 38, 38, 0.35)";
                octx.lineWidth = 2;
                octx.beginPath();
                octx.moveTo(82, 0);
                octx.lineTo(82, CANVAS_H);
                octx.stroke();
            } else if (papel === "quadriculado") {
                octx.strokeStyle = "rgba(100, 116, 139, 0.22)";
                octx.lineWidth = 1;
                for (let x = 36; x < CANVAS_W; x += 36) {
                    octx.beginPath(); octx.moveTo(x, 0); octx.lineTo(x, CANVAS_H); octx.stroke();
                }
                for (let y = 36; y < CANVAS_H; y += 36) {
                    octx.beginPath(); octx.moveTo(0, y); octx.lineTo(CANVAS_W, y); octx.stroke();
                }
            } else if (papel === "pontilhado") {
                octx.fillStyle = "rgba(71, 85, 105, 0.45)";
                for (let x = 36; x < CANVAS_W; x += 36) {
                    for (let y = 36; y < CANVAS_H; y += 36) {
                        octx.beginPath(); octx.arc(x, y, 1.8, 0, Math.PI * 2); octx.fill();
                    }
                }
            }

            octx.drawImage(canvas, 0, 0);
            const a = document.createElement("a");
            const slug = PAGE_KEY.replace(/[^a-zA-Z0-9_-]+/g, "_").replace(/^_|_$/g, "") || "pagina";
            a.download = `caderno_${slug}_folha${estado.atual + 1}.png`;
            a.href = out.toDataURL("image/png");
            a.click();
        });

        // Backup e restauração JSON
        document.getElementById("thw-cad-backup").addEventListener("click", async () => {
            salvarFolhaImediato();
            const tudo = await exportarTudoDB();
            const blob = new Blob([JSON.stringify(tudo)], { type: "application/json" });
            const a = document.createElement("a");
            a.download = `thwaites_caderno_backup_${new Date().toISOString().slice(0, 10)}.json`;
            a.href = URL.createObjectURL(blob);
            a.click();
            URL.revokeObjectURL(a.href);
        });

        const fileInput = document.getElementById("thw-cad-file");
        document.getElementById("thw-cad-restore").addEventListener("click", () => fileInput.click());
        fileInput.addEventListener("change", async () => {
            const file = fileInput.files[0];
            if (!file) return;
            try {
                const json = JSON.parse(await file.text());
                await importarTudoDB(json);
                const rec = await carregarPaginaDB();
                if (rec && Array.isArray(rec.folhas) && rec.folhas.length > 0) {
                    estado = rec;
                    renderizarFolhaAtual();
                }
                marcarStatus("Backup importado!");
            } catch (err) {
                alert("Arquivo de backup inválido.");
            }
            fileInput.value = "";
        });

        // Redimensionamento lateral arrastando a borda esquerda
        const resizer = document.getElementById("thw-caderno-resizer");
        let redim = false;
        resizer.addEventListener("pointerdown", (e) => {
            redim = true;
            resizer.setPointerCapture(e.pointerId);
        });
        resizer.addEventListener("pointermove", (e) => {
            if (!redim) return;
            const novaLargura = Math.max(340, Math.min(window.innerWidth, window.innerWidth - e.clientX));
            panel.classList.remove("tela-cheia");
            panel.style.width = novaLargura + "px";
        });
        resizer.addEventListener("pointerup", () => { redim = false; });

        // Atalhos de teclado quando o caderno está aberto
        window.addEventListener("keydown", (e) => {
            if (!panel.classList.contains("aberto")) return;
            if (document.activeElement === textoEl) return;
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
