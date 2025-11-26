import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import pandas as pd
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class DashboardVendasApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dashboard Vendas - Python + Pandas + Tkinter")
        self.root.geometry("1100x650")

        self.df = pd.DataFrame()
        self.filtered_df = pd.DataFrame()
        self.canvas = None

        self._build_layout()

    def _build_layout(self):
        top_frame = ttk.Frame(self.root, padding=5)
        top_frame.pack(side=tk.TOP, fill=tk.X)

        btn_carregar = ttk.Button(
            top_frame, text="Carregar dados(CSV)", command=self.carregar_dados)
        btn_carregar.pack = ttk.Button(top_frame.pack(side=tk.LEFT, padx=5))

        btn_relatorio = ttk.Button(
            top_frame, text="Gerar Relatório", command=self.carregar_dados)
        btn_relatorio.pack(side=tk.LEFT, padx=5)

        filtro_frame = ttk.LabelFrame(self.root, text="Filtros", padding=5)
        filtro_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
    
        tk.Label(filtro_frame, text="Ano:").pack(side=tk.LEFT, padx=5)
        self.cbo_ano = ttk.Combobox(filtro_frame, state="readonly", width=10)
        self.cbo_ano.pack(side=tk.LEFT)

        tk.Label(filtro_frame, text="Categoria:").pack(side=tk.LEFT, padx=5)
        self.cbo_categoria = ttk.Combobox(filtro_frame, state="readonly", width=15)
        self.cbo_categoria.pack(side=tk.LEFT)

        tk.Label(filtro_frame, text="Produto:").pack(side=tk.LEFT, padx=5)
        self.cbo_produto = ttk.Combobox(filtro_frame, state="readonly", width=20)
        self.cbo_produto.pack(side=tk.LEFT)

        btn_aplicar = tk.Button(filtro_frame, text="Aplicar Filtros", command=self.aplicar_filtros)
        btn_aplicar.pack(side=tk.LEFT, padx=10)

        btn_limpar = tk.Button(filtro_frame, text="Limpar Filtros", command=self.limpar_filtros)
        btn_limpar.pack(side=tk.LEFT)

        main_frame = ttk.Frame(self.root, padding=5)
        main_frame.pack(fill=tk.BOTH, expand=True)

        tabela_frame = ttk.Frame(main_frame)
        tabela_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(tabela_frame, show="headings")
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        vsb = ttk.Scrollbar(tabela_frame, orient="vertical", command=self.tree.yview)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.configure(yscrollcommand=vsb.set)

        right_frame = tk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        stats_frame = ttk.LabelFrame(right_frame, text="Estatísticas", padding=5)
        stats_frame.pack(fill=tk.BOTH, expand=True)
        stats_frame.pack(fill=tk.X)

        self.txt_stats = tk.Text(stats_frame, height=8, width=40)
        self.txt_stats.pack(fill=tk.X)

        rel_frame = tk.LabelFrame(right_frame, text="Relatório", padx=5, pady=5)
        rel_frame.pack(fill=tk.BOTH, expand=True)

        self.txt_relatorio = tk.Text(rel_frame, height=10)
        self.txt_relatorio.pack(fill=tk.BOTH, expand=True)

        graficos_frame = tk.LabelFrame(right_frame, text="Gráficos", pady=5)
        graficos_frame.pack(fill=tk.BOTH, expand=True)

        btn_cat = tk.Button(graficos_frame, text="Vendas por Categoria", command=self.plot_vendas_por_categoria)
        btn_cat.pack(fill=tk.X, pady=2)

        btn_mes = tk.Button(graficos_frame, text="Vendas por Mês", command=self.plot_vendas_por_mes)
        btn_mes.pack(fill=tk.X, pady=2)

        btn_top5 = tk.Button(graficos_frame, text="Top 5 Produtos", command=self.plot_top5_produtos)
        btn_top5.pack(fill=tk.X, pady=2)

        self.grafico_container = tk.Frame(graficos_frame)
        self.grafico_container.pack(fill=tk.BOTH, expand=True)

    def carregar_dados(self):
        filepath = filedialog.askopenfilename(
            title="Selecione o arquivo de vendas",
            filetypes=[("Arquivos CSV", "*.csv"), ("Todos os arquivos", "*.*")]
        )
        if not filepath:
            return

        try:
            df = pd.read_csv(filepath)
            df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce")
            df["preco"] = pd.to_numeric(df["preco"], errors="coerce")
            df["data"] = pd.to_datetime(df["data"], errors="coerce")

            df["total"] = df["preco"] * df["quantidade"]
            df.dropna(subset=["preco", "quantidade", "data"], inplace=True)

            df["ano"] = df["data"].dt.year
            df["mes"] = df["data"].dt.month

            self.df = df
            self.filtered_df = df.copy()

            self.atualizar_comboboxes()
            self.mostrar_dataframe(self.filtered_df)
            self.mostrar_estatisticas(self.filtered_df)
            self.txt_relatorio.delete("1.0", tk.END)

            messagebox.showinfo("Sucesso", "Dados carregados com sucesso!")

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar dados: {e}")

    def atualizar_comboboxes(self):
        anos = sorted(self.df["ano"].unique().tolist())
        categorias = sorted(self.df["categoria"].unique().tolist())
        produtos = sorted(self.df["produto"].unique().tolist())

        self.cbo_ano["values"] = ["(Todos)"] + [str(a) for a in anos]
        self.cbo_categoria["values"] = ["(Todos)"] + categorias
        self.cbo_produto["values"] = ["(Todos)"] + produtos

    def aplicar_filtros(self):
        df = self.df.copy()

        ano = self.cbo_ano.get()
        categoria = self.cbo_categoria.get()
        produto = self.cbo_produto.get()

        if ano != "(Todos)":
            df = df[df["ano"] == int(ano)]
        if categoria != "(Todos)":
            df = df[df["categoria"] == categoria]

        if produto != "(Todos)":
            df = df[df["produto"] == produto]

        self.filtered_df = df
        self.mostrar_dataframe(df)
        self.mostrar_estatisticas(df)

    def limpar_filtros(self):
        self.filtered_df = self.df.copy()
        self.cbo_ano.set("(Todos)")
        self.cbo_categoria.set("(Todos)")
        self.cbo_produto.set("(Todos)")
        self.mostrar_dataframe(self.filtered_df)
        self.mostrar_estatisticas(self.filtered_df)

    def mostrar_dataframe(self, df):
        for item in self.tree.get_children():
            self.tree.delete(item)

            self.tree["columns"] = list(df.columns)

        for col in df.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)

        for _, row in df.iterrows():
            self.tree.insert("", tk.END, values=list(row))

    def calcular_estatisticas(self, df):
        stats = {
            "Faturamento_total": df["total"].sum(),
            "Faturamento_medio": df["total"].mean(),
            "Qtd_itens_vendidos": df["quantidade"].sum(),
            "Registros": len(df),
            "Top5": df.groupby("produto")["total"].sum().nlargest(5)
        }
        return stats

    def mostrar_estatisticas(self, df):
        self.txt_stats.delete("1.0", tk.END)
        stats = self.calcular_estatisticas(df)

        for k, v in stats.items():
            if k != "Top5":
                self.txt_stats.insert(tk.END, f"{k}: {v}\n")

        self.txt_stats.insert(tk.END, "\nTop 5 produtos:\n")
        for p, v in stats["Top5"].items():
            self.txt_stats.insert(tk.END, f"{p}: {v}\n")

    def gerar_relatorio(self):
        df = self.filtered_df
        stats = self.calcular_estatisticas(df)

        rel = "=== RELATÓRIO DE VENDAS ===\n\n"

        rel += f"Registros: {len(df)}\n"
        rel += f"Período: {df['data'].min().date()} até {df['data'].max().date()}\n\n"
        rel += f"Faturamento Total: {stats['Faturamento_total']}\n"
        rel += f"Faturamento Médio: {stats['Faturamento_medio']}\n\n"

        rel += "Top 5 produtos:\n"
        for p, v in stats["Top5"].items():
            rel += f"{p}: {v}\n"

        self.txt_relatorio.delete("1.0", tk.END)
        self.txt_relatorio.insert(tk.END, rel)
        self.canvas.get_tk_widget() .destroy()

    def plot_vendas_por_categoria(self):
        df = self.filtered_df
        dados = df.groupby("categoria")["total"].sum()
        fig = Figure(figsize=(4,3))
        ax = fig.add_subplot(111)
        dados.plot(kind="bar", ax=ax, title="Vendas por categoria")
        self.limpar_canvas()
        self.canvas = FigureCanvasTkAgg(fig, master=self.grafico_container)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)