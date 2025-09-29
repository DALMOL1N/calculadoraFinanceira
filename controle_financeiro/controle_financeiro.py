import csv
import os
from datetime import datetime
from decimal import Decimal, InvalidOperation

DATA_FILE = 'transactions.csv'
DATE_FMT = '%Y-%m-%d'
CATEGORIES = ['Salário', 'Alimentação', 'Transporte', 'Moradia', 'Lazer', 'Outros']

class Transaction:
    def __init__(self, date, description, category, ttype, value):
        self.date = date
        self.description = description
        self.category = category
        self.ttype = ttype
        self.value = value

    def to_row(self):
        return [self.date, self.description, self.category, self.ttype, str(self.value)]

    @staticmethod
    def from_row(row):
        date, description, category, ttype, value = row
        return Transaction(date, description, category, ttype, Decimal(value))

class FinanceManager:
    def __init__(self):
        self.transactions = []
        self.load_transactions()

    def parse_value(self, raw):
        raw = str(raw).strip().replace(',', '.')
        try:
            val = Decimal(raw)
        except InvalidOperation:
            raise ValueError('Valor inválido')
        return val

    def add_transaction(self, date, description, category, ttype, value):
        tx = Transaction(date, description, category, ttype, value)
        self.transactions.append(tx)
        self.save_transactions()

    def list_transactions(self, month_filter=None):
        renda = Decimal('0')
        despesas = Decimal('0')
        for i, tx in enumerate(self.transactions):
            if month_filter and not tx.date.startswith(month_filter):
                continue
            print(f'{i}: {tx.date} | {tx.description} | {tx.category} | {tx.ttype} | {tx.value}')
            if tx.value >= 0:
                renda += tx.value
            else:
                despesas += tx.value
        lucro = renda + despesas
        print(f'\nRenda: {renda} | Despesas: {despesas} | Lucro: {lucro}')

    def remove_transaction(self, index):
        if 0 <= index < len(self.transactions):
            del self.transactions[index]
            self.save_transactions()

    def save_transactions(self):
        with open(DATA_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            for tx in self.transactions:
                writer.writerow(tx.to_row())

    def load_transactions(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', newline='', encoding='utf-8') as f:
                reader = csv.reader(f)
                self.transactions = [Transaction.from_row(row) for row in reader if row]

    def export_csv(self, path):
        with open(path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Data','Descrição','Categoria','Tipo','Valor'])
            for tx in self.transactions:
                writer.writerow(tx.to_row())

try:
    import tkinter as tk
    from tkinter import ttk, messagebox, filedialog
    GUI_AVAILABLE = True
except ModuleNotFoundError:
    GUI_AVAILABLE = False

if GUI_AVAILABLE:
    class FinanceApp:
        def __init__(self, root, fm):
            self.fm = fm
            self.root = root
            root.title('Controle Financeiro')
            self.setup_ui()

        def setup_ui(self):
            self.tree = ttk.Treeview(self.root, columns=('Data','Descrição','Categoria','Tipo','Valor'), show='headings')
            for col in ('Data','Descrição','Categoria','Tipo','Valor'):
                self.tree.heading(col, text=col)
            self.tree.pack(fill='both', expand=True)

            add_btn = ttk.Button(self.root, text='Adicionar Lançamento', command=self.add_transaction_gui)
            add_btn.pack(pady=10)

            summary_btn = ttk.Button(self.root, text='Mostrar Renda, Despesas e Lucro', command=self.show_summary)
            summary_btn.pack(pady=5)

            self.refresh_tree()

        def refresh_tree(self):
            for item in self.tree.get_children():
                self.tree.delete(item)
            for tx in self.fm.transactions:
                self.tree.insert('', 'end', values=(tx.date, tx.description, tx.category, tx.ttype, tx.value))

        def add_transaction_gui(self):
            top = tk.Toplevel(self.root)
            tk.Label(top, text='Descrição:').grid(row=0, column=0)
            desc = tk.Entry(top)
            desc.grid(row=0, column=1)

            tk.Label(top, text='Categoria:').grid(row=1, column=0)
            cat = ttk.Combobox(top, values=CATEGORIES)
            cat.grid(row=1, column=1)
            cat.current(0)

            tk.Label(top, text='Tipo:').grid(row=2, column=0)
            tipo = ttk.Combobox(top, values=['Renda','Despesa'])
            tipo.grid(row=2, column=1)
            tipo.current(0)

            tk.Label(top, text='Valor:').grid(row=3, column=0)
            val = tk.Entry(top)
            val.grid(row=3, column=1)

            def save():
                try:
                    value = self.fm.parse_value(val.get())
                    if tipo.get() == 'Despesa' and value > 0:
                        value = -value
                    self.fm.add_transaction(datetime.today().strftime(DATE_FMT), desc.get(), cat.get(), tipo.get(), value)
                    self.refresh_tree()
                    top.destroy()
                except Exception as e:
                    messagebox.showerror('Erro', str(e))

            ttk.Button(top, text='Salvar', command=save).grid(row=4, column=0, columnspan=2, pady=5)

        def show_summary(self):
            renda = sum(tx.value for tx in self.fm.transactions if tx.value >= 0)
            despesas = sum(tx.value for tx in self.fm.transactions if tx.value < 0)
            lucro = renda + despesas
            messagebox.showinfo('Resumo Financeiro', f'Renda: {renda}\nDespesas: {despesas}\nLucro: {lucro}')

if __name__ == '__main__':
    fm = FinanceManager()
    if GUI_AVAILABLE:
        root = tk.Tk()
        app = FinanceApp(root, fm)
        root.mainloop()
    else:
        while True:
            print('\n1. Adicionar lançamento\n2. Listar lançamentos\n3. Remover lançamento\n4. Exportar CSV\n5. Sair')
            choice = input('Escolha: ')
            if choice == '1':
                date = input('Data (YYYY-MM-DD, enter para hoje): ') or datetime.today().strftime(DATE_FMT)
                description = input('Descrição: ') or '---'
                category = input(f'Categoria {CATEGORIES}: ') or CATEGORIES[0]
                tipo = input('Tipo (renda/despesas: ').strip().lower()
                value = fm.parse_value(input('Valor: '))
                if tipo == 'Despesas' and value > 0:
                    value = -value
                fm.add_transaction(date, description, category, tipo, value)
            elif choice == '2':
                month = input('Filtrar por mês (YYYY-MM, enter para todos): ').strip() or None
                fm.list_transactions(month_filter=month)
            elif choice == '3':
                idx = int(input('Index do lançamento a remover: '))
                fm.remove_transaction(idx)
            elif choice == '4':
                path = input('Caminho para exportar CSV: ')
                fm.export_csv(path)
                print('Exportado com sucesso.')
            elif choice == '5':
                break
            else:
                print('Opção inválida.')