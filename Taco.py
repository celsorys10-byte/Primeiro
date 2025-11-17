import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import pandas as pd

class AutocompleteCombobox(ttk.Combobox):
    def set_completion_list(self, completion_list):
        self._completion_list = sorted(completion_list, key=str.lower)
        self._hits = []
        self._position = 0
        self.bind('<KeyRelease>', self.handle_keyrelease)
        self['values'] = self._completion_list

    def autocomplete(self, delta=0):
        if delta:
            self._position += delta
        else:
            self._position = 0
        typed = self.get().lower()
        if not typed:
            self['values'] = self._completion_list
            return
        self._hits = [item for item in self._completion_list if typed in item.lower()]
        if self._hits:
            self['values'] = self._hits
        else:
            self['values'] = self._completion_list

    def handle_keyrelease(self, event):
        if event.keysym in ("BackSpace", "Left", "Right", "Up", "Down"):
            self.autocomplete()
        elif len(event.keysym) == 1 or event.keysym == "space":
            self.autocomplete()


class TacoViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Visualizador Tabela TACO - Composição de Alimentos")
        self.root.geometry("1200x750")

        self.load_data()
        self.create_widgets()

    def load_data(self):
        try:
            self.df = pd.read_excel(r'C:\Taco4a.xlsx', sheet_name='CMVCol taco3 - com categoria')
            self.df = self.df.iloc[2:]
            self.df.columns = ['Categoria', 'Numero', 'Alimento', 'Umidade(%)', 'Energia(kcal)', 
                              'Energia(kJ)', 'Proteina(g)', 'Lipideos(g)', 'Colesterol(mg)', 
                              'Carboidrato(g)', 'Fibra(g)', 'Cinzas(g)', 'Calcio(mg)', 
                              'Magnesio(mg)', 'Manganes(mg)', 'Fosforo(mg)', 'Ferro(mg)', 
                              'Sodio(mg)', 'Potassio(mg)', 'Cobre(mg)', 'Zinco(mg)', 
                              'Retinol(mcg)', 'RE(mcg)', 'RAE(mcg)', 'Tiamina(mg)', 
                              'Riboflavina(mg)', 'Piridoxina(mg)', 'Niacina(mg)', 'VitaminaC(mg)']
            self.df = self.df.dropna(subset=['Alimento'])
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar arquivo: {str(e)}")
            self.df = pd.DataFrame()

    def create_widgets(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.frame_individual = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_individual, text="Seleção Individual")
        self.create_individual_tab()

        self.frame_listagem = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_listagem, text="Listagem Completa")
        self.create_listagem_tab()

    def create_individual_tab(self):
        main_frame = ttk.Frame(self.frame_individual, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.frame_individual.columnconfigure(0, weight=1)
        self.frame_individual.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)

        ttk.Label(main_frame, text="Selecione um alimento:", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2,
                                                                                             sticky=tk.W, pady=(0, 10))

        self.combo_alimentos = AutocompleteCombobox(main_frame, width=70)
        self.combo_alimentos.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 20))

        limpar_btn = ttk.Button(main_frame, text="Limpar", width=8, command=self.limpar_pesquisa)
        limpar_btn.grid(row=1, column=1, sticky=tk.W, padx=(5, 0))

        if not self.df.empty:
            alimentos_lista = [f"{row['Alimento']}" for _, row in self.df.iterrows()]
            self.combo_alimentos.set_completion_list(alimentos_lista)
        self.combo_alimentos.bind('<<ComboboxSelected>>', self.on_select_alimento)

        info_frame = ttk.LabelFrame(main_frame, text="Informações Nutricionais", padding="10")
        info_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        info_frame.columnconfigure(0, weight=1)
        info_frame.rowconfigure(0, weight=1)

        self.info_text = scrolledtext.ScrolledText(info_frame, width=100, height=30, font=("Courier", 10), wrap=tk.WORD)
        self.info_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.info_text.insert(tk.END, "Digite para filtrar e selecione um alimento para ver suas informações nutricionais.")
        self.info_text.config(state=tk.DISABLED)

    def limpar_pesquisa(self):
        self.combo_alimentos.set("")
        if not self.df.empty:
            alimentos_lista = [f"{row['Alimento']}" for _, row in self.df.iterrows()]
            self.combo_alimentos.set_completion_list(alimentos_lista)
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(tk.END, "Digite para filtrar e selecione um alimento para ver suas informações nutricionais.")
        self.info_text.config(state=tk.DISABLED)

    def create_listagem_tab(self):
        top_frame = ttk.Frame(self.frame_listagem, padding="5")
        top_frame.pack(side=tk.TOP, fill=tk.X)

        all_cols = ['Categoria', 'Alimento', 'Umidade(%)', 'Energia(kcal)', 'Proteina(g)', 'Lipideos(g)', 'Colesterol(mg)',
                    'Carboidrato(g)', 'Fibra(g)', 'Cinzas(g)', 'Calcio(mg)', 'Magnesio(mg)', 'Manganes(mg)', 'Fosforo(mg)',
                    'Ferro(mg)', 'Sodio(mg)', 'Potassio(mg)', 'Cobre(mg)', 'Zinco(mg)', 'Tiamina(mg)',
                    'Riboflavina(mg)', 'Piridoxina(mg)', 'Niacina(mg)', 'VitaminaC(mg)']

        self.column_vars = {}
        for col in all_cols:
            var = tk.BooleanVar(value=True)
            chk = ttk.Checkbutton(top_frame, text=col, variable=var, command=self.update_treeview_columns)
            chk.pack(side=tk.LEFT, padx=3)
            self.column_vars[col] = var

        tree_frame = ttk.Frame(self.frame_listagem)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        self.tree_columns = all_cols
        self.tree = ttk.Treeview(tree_frame, columns=self.tree_columns, show='headings')
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        vsb.pack(side='right', fill='y')
        self.tree.configure(yscrollcommand=vsb.set)

        hsb = ttk.Scrollbar(self.frame_listagem, orient="horizontal", command=self.tree.xview)
        hsb.pack(side='bottom', fill='x')
        self.tree.configure(xscrollcommand=hsb.set)

        # Define largura inicial apenas aqui, permite redimensionamento independente pelo usuário
        for col in self.tree_columns:
            self.tree.heading(col, text=col, command=lambda _col=col: self.sort_tree(_col))
            self.tree.column(col, width=100, anchor=tk.E)

        self.update_treeview_columns()

    def update_treeview_columns(self):
        cols_to_show = [col for col, var in self.column_vars.items() if var.get()]
        self.tree.config(displaycolumns=cols_to_show)
        self.populate_treeview()

    def populate_treeview(self):
        self.tree.delete(*self.tree.get_children())

        def fmt(value):
            try:
                return f"{float(value):.3f}"
            except:
                return str(value)

        cols_to_show = self.tree['displaycolumns']
        for _, row in self.df.iterrows():
            values = []
            for col in cols_to_show:
                val = row[col] if col in row else ''
                values.append(fmt(val))
            self.tree.insert('', 'end', values=values)

    def sort_tree(self, col):
        ascending = True
        if hasattr(self, 'last_sort_col') and self.last_sort_col == col:
            ascending = not self.last_sort_asc
        self.last_sort_col = col
        self.last_sort_asc = ascending

        column_data = self.df[col]
        try:
            numeric_data = pd.to_numeric(column_data, errors='coerce')
            if numeric_data.notna().sum() / len(numeric_data) >= 0.5:
                self.df['_sort_key'] = numeric_data
            else:
                self.df['_sort_key'] = column_data.astype(str).str.lower()
        except Exception:
            self.df['_sort_key'] = column_data.astype(str).str.lower()

        self.df = self.df.sort_values(by='_sort_key', ascending=ascending, na_position='last').drop(columns=['_sort_key']).reset_index(drop=True)
        self.populate_treeview()

        for c in self.tree_columns:
            text = c
            if c == col:
                text += ' ▲' if ascending else ' ▼'
            self.tree.heading(c, text=text, command=lambda _col=c: self.sort_tree(_col))

    def on_select_alimento(self, event=None):
        if self.df.empty:
            return
        selected_text = self.combo_alimentos.get()
        selected_rows = self.df[self.df['Alimento'] == selected_text]
        if not selected_rows.empty:
            alimento_data = selected_rows.iloc[0]

            def fmt(value):
                try:
                    return f"{float(value):.3f}"
                except:
                    return str(value)

            self.info_text.config(state=tk.NORMAL)
            self.info_text.delete(1.0, tk.END)

            info_text = f"ALIMENTO: {alimento_data['Alimento']}\n"
            info_text += f"CATEGORIA: {alimento_data['Categoria']}\n"
            info_text += "=" * 60 + "\n\n"

            info_text += "COMPOSIÇÃO CENTESIMAL (por 100g):\n"
            info_text += f"• Umidade: {fmt(alimento_data['Umidade(%)'])}%\n"
            info_text += f"• Energia (kcal): {fmt(alimento_data['Energia(kcal)'])} kcal\n"
            info_text += f"• Proteína: {fmt(alimento_data['Proteina(g)'])} g\n"
            info_text += f"• Lipídeos: {fmt(alimento_data['Lipideos(g)'])} g\n"
            info_text += f"• Carboidrato: {fmt(alimento_data['Carboidrato(g)'])} g\n"
            info_text += f"• Fibra Alimentar: {fmt(alimento_data['Fibra(g)'])} g\n"
            info_text += f"• Cinzas: {fmt(alimento_data['Cinzas(g)'])} g\n\n"

            info_text += "MINERAIS (por 100g):\n"
            info_text += f"• Cálcio: {fmt(alimento_data['Calcio(mg)'])} mg\n"
            info_text += f"• Magnésio: {fmt(alimento_data['Magnesio(mg)'])} mg\n"
            info_text += f"• Manganês: {fmt(alimento_data['Manganes(mg)'])} mg\n"
            info_text += f"• Fósforo: {fmt(alimento_data['Fosforo(mg)'])} mg\n"
            info_text += f"• Ferro: {fmt(alimento_data['Ferro(mg)'])} mg\n"
            info_text += f"• Sódio: {fmt(alimento_data['Sodio(mg)'])} mg\n"
            info_text += f"• Potássio: {fmt(alimento_data['Potassio(mg)'])} mg\n"
            info_text += f"• Cobre: {fmt(alimento_data['Cobre(mg)'])} mg\n"
            info_text += f"• Zinco: {fmt(alimento_data['Zinco(mg)'])} mg\n\n"

            info_text += "VITAMINAS (por 100g):\n"
            info_text += f"• Retinol: {fmt(alimento_data['Retinol(mcg)'])} mcg\n"
            info_text += f"• Tiamina (B1): {fmt(alimento_data['Tiamina(mg)'])} mg\n"
            info_text += f"• Riboflavina (B2): {fmt(alimento_data['Riboflavina(mg)'])} mg\n"
            info_text += f"• Piridoxina (B6): {fmt(alimento_data['Piridoxina(mg)'])} mg\n"
            info_text += f"• Niacina: {fmt(alimento_data['Niacina(mg)'])} mg\n"
            info_text += f"• Vitamina C: {fmt(alimento_data['VitaminaC(mg)'])} mg\n\n"

            info_text += f"COLESTEROL: {fmt(alimento_data['Colesterol(mg)'])} mg\n"

            self.info_text.insert(tk.END, info_text)
            self.info_text.config(state=tk.DISABLED)

def main():
    root = tk.Tk()
    app = TacoViewer(root)
    root.mainloop()

if __name__ == "__main__":
    main()
