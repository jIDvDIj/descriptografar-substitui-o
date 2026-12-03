"""Interface gráfica (tkinter) do decifrador de César do Grupo 4."""

import sys
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from typing import Dict, Sequence

from cesar import (
    CHAVE_MAX,
    CHAVE_MIN,
    ChaveInvalidaError,
    descriptografar,
    forca_bruta,
    validar_chave,
)

TITULO = "Grupo 4 - Descriptografia por Substituição (César)"
LIMITE_PREVIA = 200

# Paleta clara com um único tom de destaque (índigo) para ações e foco.
FUNDO = "#f3f4f8"
CARTAO = "#ffffff"
BORDA = "#dfe2ea"
TEXTO = "#1d2433"
SUAVE = "#667085"
DESTAQUE = "#4f46e5"
DESTAQUE_ESCURO = "#4338ca"
DESTAQUE_CLARO = "#e0e7ff"
FUNDO_RESULTADO = "#f6f7ff"
LISTRA = "#f8f9fc"
ERRO = "#d92d20"

# A primeira fonte instalada de cada lista é usada; Segoe UI e Consolas cobrem o Windows.
FONTES_INTERFACE = ("Segoe UI", "Inter", "Cantarell", "Noto Sans", "DejaVu Sans", "Liberation Sans")
FONTES_MONO = (
    "Cascadia Mono",
    "Consolas",
    "JetBrains Mono",
    "Noto Sans Mono",
    "DejaVu Sans Mono",
    "Liberation Mono",
)

FONTE_INTERFACE = ""
FONTE_MONO = ""


def _escolher_fonte(candidatas: Sequence[str], fonte_padrao: str) -> str:
    instaladas = set(tkfont.families())
    escolhida = next((nome for nome in candidatas if nome in instaladas), None)
    # Sem nenhuma candidata, usa a família real da fonte padrão do Tk (não o nome "TkDefaultFont",
    # que não é uma família e faria o Tk cair numa fonte bitmap).
    return escolhida or tkfont.nametofont(fonte_padrao).actual("family")


def _preparar(raiz: tk.Tk) -> None:
    """Escolhe as fontes e registra os estilos ttk usados pelas abas."""
    global FONTE_INTERFACE, FONTE_MONO
    FONTE_INTERFACE = _escolher_fonte(FONTES_INTERFACE, "TkDefaultFont")
    FONTE_MONO = _escolher_fonte(FONTES_MONO, "TkFixedFont")
    raiz.configure(background=FUNDO)

    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    bordas = {"bordercolor": BORDA, "lightcolor": BORDA, "darkcolor": BORDA}
    estilo.configure(
        ".",
        background=FUNDO,
        foreground=TEXTO,
        font=(FONTE_INTERFACE, 10),
        focuscolor=DESTAQUE,
        **bordas,
    )

    estilo.configure("Cabecalho.TFrame", background=CARTAO)
    estilo.configure("Titulo.TLabel", background=CARTAO, font=(FONTE_INTERFACE, 15, "bold"))
    estilo.configure("Subtitulo.TLabel", background=CARTAO, foreground=SUAVE)
    estilo.configure(
        "Rotulo.TLabel", background=CARTAO, foreground=SUAVE, font=(FONTE_INTERFACE, 9, "bold")
    )
    estilo.configure("Dica.TLabel", foreground=SUAVE)
    estilo.configure("Status.TLabel", foreground=SUAVE, font=(FONTE_INTERFACE, 9))
    estilo.configure("Erro.TLabel", foreground=ERRO, font=(FONTE_INTERFACE, 9))

    estilo.configure("TNotebook", background=FUNDO, borderwidth=0, tabmargins=(16, 10, 16, 0))
    estilo.configure(
        "TNotebook.Tab",
        padding=(18, 8),
        background=FUNDO,
        foreground=SUAVE,
        borderwidth=0,
        lightcolor=FUNDO,
        bordercolor=FUNDO,
    )
    estilo.map(
        "TNotebook.Tab",
        background=[("selected", CARTAO), ("active", DESTAQUE_CLARO)],
        foreground=[("selected", DESTAQUE)],
        lightcolor=[("selected", CARTAO)],
        bordercolor=[("selected", BORDA)],
        expand=[("selected", (0, 0, 0, 1))],
    )
    estilo.configure("Aba.TFrame", background=CARTAO)
    estilo.configure("Aba.TLabel", background=CARTAO)

    estilo.configure("TButton", padding=(14, 7), background=CARTAO)
    estilo.map(
        "TButton",
        background=[("pressed", BORDA), ("active", LISTRA)],
        bordercolor=[("focus", DESTAQUE)],
    )
    estilo.configure(
        "Principal.TButton",
        background=DESTAQUE,
        foreground="#ffffff",
        bordercolor=DESTAQUE,
        lightcolor=DESTAQUE,
        darkcolor=DESTAQUE,
        font=(FONTE_INTERFACE, 10, "bold"),
    )
    estilo.map(
        "Principal.TButton",
        background=[("pressed", DESTAQUE_ESCURO), ("active", DESTAQUE_ESCURO)],
        lightcolor=[("active", DESTAQUE_ESCURO)],
        darkcolor=[("active", DESTAQUE_ESCURO)],
        bordercolor=[("focus", DESTAQUE_ESCURO)],
    )

    estilo.configure("TEntry", padding=(8, 5), fieldbackground=CARTAO)
    estilo.map("TEntry", bordercolor=[("focus", DESTAQUE)], lightcolor=[("focus", DESTAQUE)])
    estilo.configure("Invalido.TEntry", bordercolor=ERRO, lightcolor=ERRO, darkcolor=ERRO)
    estilo.map("Invalido.TEntry", bordercolor=[("focus", ERRO)], lightcolor=[("focus", ERRO)])

    estilo.configure(
        "Treeview",
        background=CARTAO,
        fieldbackground=CARTAO,
        rowheight=26,
        font=(FONTE_MONO, 10),
        borderwidth=0,
    )
    estilo.map(
        "Treeview",
        background=[("selected", DESTAQUE_CLARO)],
        foreground=[("selected", TEXTO)],
    )
    estilo.configure(
        "Treeview.Heading",
        background=FUNDO,
        foreground=SUAVE,
        font=(FONTE_INTERFACE, 9, "bold"),
        relief="flat",
        padding=(8, 6),
    )
    estilo.map("Treeview.Heading", background=[("active", FUNDO)])
    estilo.configure("TScrollbar", background=FUNDO, troughcolor=CARTAO, arrowcolor=SUAVE)


def _campo_texto(pai: tk.Misc, altura: int, fundo: str = CARTAO, **opcoes) -> tk.Text:
    # tk.Text não é um widget ttk, então as cores vêm direto nas opções.
    return tk.Text(
        pai,
        height=altura,
        wrap="word",
        font=(FONTE_MONO, 11),
        background=fundo,
        foreground=TEXTO,
        insertbackground=TEXTO,
        selectbackground=DESTAQUE_CLARO,
        selectforeground=TEXTO,
        relief="flat",
        borderwidth=0,
        highlightthickness=1,
        highlightbackground=BORDA,
        highlightcolor=DESTAQUE,
        padx=12,
        pady=10,
        **opcoes,
    )


def _ler_texto(campo: tk.Text) -> str:
    # "end-1c" descarta a quebra de linha que o widget Text sempre acrescenta no fim.
    return campo.get("1.0", "end-1c")


def _atalho(acao):
    # Retornar "break" impede o Tk de também inserir a quebra de linha no campo de texto.
    def tratar(_evento: tk.Event) -> str:
        acao()
        return "break"

    return tratar


def _copiar(widget: tk.Misc, texto: str) -> None:
    widget.clipboard_clear()
    widget.clipboard_append(texto)


class AbaDescriptografar(ttk.Frame):
    """Fluxo do contrato entre os grupos: texto cifrado + a mesma chave K do Grupo 3."""

    def __init__(self, pai: tk.Misc) -> None:
        super().__init__(pai, padding=20, style="Aba.TFrame")
        self.resultado = ""

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.rowconfigure(5, weight=1)

        ttk.Label(self, text="TEXTO CIFRADO", style="Rotulo.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.campo_cifrado = _campo_texto(self, altura=6, undo=True)
        self.campo_cifrado.grid(row=1, column=0, sticky="nsew", pady=(6, 14))

        linha_chave = ttk.Frame(self, style="Aba.TFrame")
        linha_chave.grid(row=2, column=0, sticky="ew")
        linha_chave.columnconfigure(2, weight=1)
        ttk.Label(linha_chave, text="Chave K", style="Aba.TLabel").grid(
            row=0, column=0, sticky="w", padx=(0, 8)
        )
        # Campo de texto simples, sem setas: um Spinbox corrigiria sozinho valores inválidos
        # (30 viraria 25), o que o contrato entre os grupos proíbe.
        self.campo_chave = ttk.Entry(linha_chave, width=5, font=(FONTE_MONO, 11))
        self.campo_chave.grid(row=0, column=1, sticky="w")
        ttk.Button(linha_chave, text="Limpar", command=self.limpar).grid(
            row=0, column=3, padx=(0, 8)
        )
        ttk.Button(
            linha_chave,
            text="Descriptografar",
            style="Principal.TButton",
            command=self.descriptografar,
        ).grid(row=0, column=4)
        self.dica_chave = ttk.Label(
            linha_chave,
            text=f"Inteiro de {CHAVE_MIN} a {CHAVE_MAX}, a mesma chave usada na cifragem.",
            style="Status.TLabel",
            background=CARTAO,
        )
        self.dica_chave.grid(row=1, column=0, columnspan=3, sticky="w", pady=(6, 0))

        cabecalho_resultado = ttk.Frame(self, style="Aba.TFrame")
        cabecalho_resultado.grid(row=4, column=0, sticky="ew", pady=(18, 0))
        cabecalho_resultado.columnconfigure(0, weight=1)
        ttk.Label(cabecalho_resultado, text="TEXTO ORIGINAL", style="Rotulo.TLabel").grid(
            row=0, column=0, sticky="sw"
        )
        ttk.Button(
            cabecalho_resultado, text="Copiar resultado", command=self.copiar_resultado
        ).grid(row=0, column=1)

        self.campo_resultado = _campo_texto(self, altura=6, fundo=FUNDO_RESULTADO, state="disabled")
        self.campo_resultado.grid(row=5, column=0, sticky="nsew", pady=(6, 8))

        self.status = ttk.Label(self, text="", style="Status.TLabel", background=CARTAO)
        self.status.grid(row=6, column=0, sticky="w")

        self.campo_cifrado.bind("<Control-Return>", _atalho(self.descriptografar))
        self.campo_chave.bind("<Return>", _atalho(self.descriptografar))

    def _mostrar_resultado(self, texto: str) -> None:
        self.resultado = texto
        self.campo_resultado.configure(state="normal")
        self.campo_resultado.delete("1.0", "end")
        self.campo_resultado.insert("1.0", texto)
        self.campo_resultado.configure(state="disabled")

    def _mostrar_erro_chave(self, mensagem: str) -> None:
        # O erro aparece embaixo do campo, no lugar da dica, em vez de num popup.
        self.campo_chave.configure(style="Invalido.TEntry")
        self.dica_chave.configure(text=mensagem, style="Erro.TLabel")

    def _limpar_erro_chave(self) -> None:
        self.campo_chave.configure(style="TEntry")
        self.dica_chave.configure(
            text=f"Inteiro de {CHAVE_MIN} a {CHAVE_MAX}, a mesma chave usada na cifragem.",
            style="Status.TLabel",
        )

    def descriptografar(self) -> None:
        try:
            k = validar_chave(self.campo_chave.get())
        except ChaveInvalidaError as erro:
            self._mostrar_resultado("")
            self.status.configure(text="")
            self._mostrar_erro_chave(str(erro))
            self.campo_chave.focus_set()
            return

        self._limpar_erro_chave()
        texto_cifrado = _ler_texto(self.campo_cifrado)
        self._mostrar_resultado(descriptografar(texto_cifrado, k))
        if texto_cifrado == "":
            self.status.configure(text="Texto cifrado vazio: o resultado também é vazio.")
        else:
            self.status.configure(
                text=f"Descriptografado com K={k} ({len(texto_cifrado)} caracteres)."
            )

    def copiar_resultado(self) -> None:
        # Copia a string guardada, não o conteúdo do widget, para não levar
        # quebras de linha extras para a área de transferência.
        _copiar(self, self.resultado)
        self.status.configure(text="Resultado copiado para a área de transferência.")

    def limpar(self) -> None:
        self.campo_cifrado.delete("1.0", "end")
        self.campo_chave.delete(0, "end")
        self._mostrar_resultado("")
        self._limpar_erro_chave()
        self.status.configure(text="")
        self.campo_cifrado.focus_set()


class AbaForcaBruta(ttk.Frame):
    """Demonstração da fraqueza da cifra: decifra com as 26 chaves de uma vez."""

    def __init__(self, pai: tk.Misc) -> None:
        super().__init__(pai, padding=20, style="Aba.TFrame")
        self.resultados: Dict[int, str] = {}

        self.columnconfigure(0, weight=1)
        self.rowconfigure(5, weight=1)

        self.explicacao = ttk.Label(
            self,
            text=(
                "A cifra de César tem só 26 chaves possíveis. Sem conhecer K, basta "
                "testar todas e procurar a tentativa que forma um texto legível."
            ),
            style="Dica.TLabel",
            background=CARTAO,
            justify="left",
        )
        self.explicacao.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        self.explicacao.bind("<Configure>", lambda e: self.explicacao.configure(wraplength=e.width))

        ttk.Label(self, text="TEXTO CIFRADO", style="Rotulo.TLabel").grid(
            row=1, column=0, sticky="w"
        )
        self.campo_cifrado = _campo_texto(self, altura=3, undo=True)
        self.campo_cifrado.grid(row=2, column=0, sticky="ew", pady=(6, 12))

        botoes = ttk.Frame(self, style="Aba.TFrame")
        botoes.grid(row=3, column=0, sticky="ew", pady=(0, 16))
        ttk.Button(
            botoes,
            text="Testar as 26 chaves",
            style="Principal.TButton",
            command=self.testar_todas,
        ).pack(side="left")
        ttk.Button(botoes, text="Copiar tentativa selecionada", command=self.copiar).pack(
            side="left", padx=8
        )

        ttk.Label(self, text="TENTATIVAS", style="Rotulo.TLabel").grid(row=4, column=0, sticky="w")
        tabela_quadro = tk.Frame(
            self, background=CARTAO, highlightthickness=1, highlightbackground=BORDA
        )
        tabela_quadro.grid(row=5, column=0, sticky="nsew", pady=(6, 8))
        tabela_quadro.columnconfigure(0, weight=1)
        tabela_quadro.rowconfigure(0, weight=1)

        self.tabela = ttk.Treeview(
            tabela_quadro, columns=("k", "texto"), show="headings", selectmode="browse"
        )
        self.tabela.heading("k", text="K")
        self.tabela.heading("texto", text="TEXTO DECIFRADO", anchor="w")
        self.tabela.column("k", width=48, minwidth=48, stretch=False, anchor="center")
        self.tabela.column("texto", width=480)
        self.tabela.tag_configure("listra", background=LISTRA)
        self.tabela.grid(row=0, column=0, sticky="nsew")
        rolagem = ttk.Scrollbar(tabela_quadro, orient="vertical", command=self.tabela.yview)
        rolagem.grid(row=0, column=1, sticky="ns")
        self.tabela.configure(yscrollcommand=rolagem.set)

        self.status = ttk.Label(self, text="", style="Status.TLabel", background=CARTAO)
        self.status.grid(row=6, column=0, sticky="w")

        self.campo_cifrado.bind("<Control-Return>", _atalho(self.testar_todas))
        self.tabela.bind("<Double-1>", _atalho(self.copiar))

    @staticmethod
    def _previa(texto: str) -> str:
        # A tabela mostra uma linha por chave; quebras viram "⏎" só na exibição.
        previa = texto.replace("\r\n", "⏎").replace("\n", "⏎").replace("\t", " ")
        if len(previa) > LIMITE_PREVIA:
            previa = previa[:LIMITE_PREVIA] + "…"
        return previa

    def testar_todas(self) -> None:
        self.tabela.delete(*self.tabela.get_children())
        self.resultados = dict(forca_bruta(_ler_texto(self.campo_cifrado)))
        for k, texto in self.resultados.items():
            self.tabela.insert(
                "",
                "end",
                iid=str(k),
                values=(k, self._previa(texto)),
                tags=("listra",) if k % 2 else (),
            )
        self.status.configure(
            text="Selecione a tentativa legível e copie (ou dê dois cliques na linha)."
        )

    def copiar(self) -> None:
        selecionada = self.tabela.selection()
        if not selecionada:
            self.status.configure(text="Selecione uma tentativa na tabela primeiro.")
            return
        k = int(selecionada[0])
        _copiar(self, self.resultados[k])
        self.status.configure(text=f"Tentativa com K={k} copiada para a área de transferência.")


class JanelaDecifrador:
    def __init__(self, raiz: tk.Tk) -> None:
        self.raiz = raiz
        raiz.title(TITULO)
        raiz.minsize(640, 560)

        cabecalho = ttk.Frame(raiz, padding=(24, 18), style="Cabecalho.TFrame")
        cabecalho.pack(fill="x")
        ttk.Label(cabecalho, text="Decifrador de César", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(
            cabecalho,
            text="Grupo 4 · Segurança em Sistemas Computacionais",
            style="Subtitulo.TLabel",
        ).pack(anchor="w", pady=(2, 0))
        tk.Frame(raiz, height=1, background=BORDA).pack(fill="x")

        abas = ttk.Notebook(raiz)
        abas.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.aba_descriptografar = AbaDescriptografar(abas)
        self.aba_forca_bruta = AbaForcaBruta(abas)
        abas.add(self.aba_descriptografar, text="Descriptografar")
        abas.add(self.aba_forca_bruta, text="Força bruta")

        self.aba_descriptografar.campo_cifrado.focus_set()


def _ativar_dpi_windows() -> None:
    # Sem isso o Windows amplia a janela como bitmap e as letras ficam borradas.
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass


def executar() -> None:
    _ativar_dpi_windows()
    raiz = tk.Tk()
    _preparar(raiz)
    JanelaDecifrador(raiz)
    raiz.mainloop()
