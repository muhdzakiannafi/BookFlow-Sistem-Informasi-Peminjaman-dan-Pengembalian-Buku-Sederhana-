import tkinter as tk
from tkinter import ttk, messagebox
import json, os
from datetime import datetime, timedelta

# STYLE THEME
STYLE = {
    "bg_main": "#F4F6F9",
    "bg_sidebar": "#DCE6F2",
    "bg_topbar": "#1E88E5",
    "card_blue": "#64B5F6",
    "card_green": "#81C784",
    "card_orange": "#FFB74D",
    "card_grey": "#9E9E9E",
    "text_dark": "#333",
    "text_light": "white"
}

# MAIN APPLICATION
class BookFlowApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BookFlow: Sistem Informasi Perpustakaan")
        self.root.geometry("1100x700")
        self.root.configure(bg=STYLE["bg_main"])

        # Load JSON data
        self.load_data()

        # Top Navigation Bar
        self.create_topbar(root)

        # Main Layout
        main_frame = tk.Frame(root, bg=STYLE["bg_main"])
        main_frame.pack(fill="both", expand=True)

        # Sidebar
        sidebar = tk.Frame(main_frame, bg=STYLE["bg_sidebar"], width=200)
        sidebar.pack(side="left", fill="y")

        tk.Label(
            sidebar, text="📘 BookFlow",
            bg=STYLE["bg_sidebar"], fg="#1E3A8A",
            font=("Arial", 18, "bold")
        ).pack(pady=25)

        self.create_sidebar_btn(sidebar, "Dashboard", self.show_dashboard)
        self.create_sidebar_btn(sidebar, "Book List", self.show_book_list)
        self.create_sidebar_btn(sidebar, "Members", self.show_members)
        self.create_sidebar_btn(sidebar, "Transactions", self.show_transactions)

        # Content Area
        self.content_frame = tk.Frame(main_frame, bg=STYLE["bg_main"])
        self.content_frame.pack(side="right", fill="both", expand=True)

        # Default Page
        self.show_dashboard()

    # TOPBAR
    def create_topbar(self, parent):
        top = tk.Frame(parent, bg=STYLE["bg_topbar"], height=60)
        top.pack(fill="x", side="top")

        tk.Label(
            top,
            text="BookFlow: Sistem Informasi Peminjaman dan Pengembalian Buku",
            fg="white", bg=STYLE["bg_topbar"],
            font=("Arial", 14, "bold")
        ).pack(side="left", padx=20)

    # SIDEBAR BUTTON
    def create_sidebar_btn(self, parent, text, cmd):
        btn = tk.Button(
            parent,
            text=text,
            command=cmd,
            bg=STYLE["bg_sidebar"],
            bd=0,
            anchor="w",
            padx=20,
            font=("Arial", 12)
        )
        btn.pack(fill="x", pady=5)

    # =======================
    # LOAD / SAVE JSON
    # =======================
    def load_data(self):
        self.books = self.load_json("books.json")
        self.members = self.load_json("members.json")
        self.transactions = self.load_json("transactions.json")

        # FIX data lama tanpa email
        for m in self.members:
            if "email" not in m:
                m["email"] = ""

    def load_json(self, filename):
        if os.path.exists(filename):
            with open(filename, "r") as f:
                return json.load(f)
        return []

    def save_data(self):
        json.dump(self.books, open("books.json", "w"), indent=4)
        json.dump(self.members, open("members.json", "w"), indent=4)
        json.dump(self.transactions, open("transactions.json", "w"), indent=4)

    # UTILITY
    def clear_content(self):
        for w in self.content_frame.winfo_children():
            w.destroy()

    # DASHBOARD
    def show_dashboard(self):
        self.clear_content()

        tk.Label(
            self.content_frame, text="Dashboard",
            font=("Arial", 22, "bold"),
            fg=STYLE["text_dark"], bg=STYLE["bg_main"]
        ).pack(pady=10)

        card_frame = tk.Frame(self.content_frame, bg=STYLE["bg_main"])
        card_frame.pack(pady=20)

        # Hitung Data
        total_books = len(self.books)

        borrowed = len([
            t for t in self.transactions
            if t["tanggal_kembali"] is None
        ])

        due_soon = len([
            t for t in self.transactions
            if t["tanggal_kembali"] is None and
               datetime.strptime(t["jatuh_tempo"], "%Y-%m-%d") < datetime.today()
        ])

        total_members = len(self.members)

        # Cards
        self.create_card(card_frame, "Total Books", total_books, STYLE["card_blue"], 0)
        self.create_card(card_frame, "Borrowed Books", borrowed, STYLE["card_green"], 1)
        self.create_card(card_frame, "Due Soon", due_soon, STYLE["card_orange"], 2)
        self.create_card(card_frame, "Members", total_members, STYLE["card_grey"], 3)

    def create_card(self, parent, title, value, color, col):
    # Ukuran semua card sama: width=250, height=140 misalnya
        card = tk.Frame(parent, bg=color, width=100, height=100)
        card.grid(row=0, column=col, padx=20)
        card.grid_propagate(False)
        card.pack_propagate(False)

        tk.Label(
            card, text=title, bg=color, fg="white",
            font=("Arial", 12, "bold")
            ).pack(pady=10)
        tk.Label(
            card, text=str(value), bg=color, fg="white",
            font=("Arial", 28, "bold")
            ).pack()

    # BOOK LIST
    def show_book_list(self):
        self.clear_content()

        tk.Label(self.content_frame, text="📚 Daftar Buku",
                 font=("Arial", 20, "bold"),
                 bg=STYLE["bg_main"]).pack(pady=10)

        ttk.Button(self.content_frame, text="Tambah Buku", command=self.open_add_book).pack(pady=10)

        columns = ("ID", "Judul", "Penulis", "Tahun", "Stok")
        self.book_table = ttk.Treeview(self.content_frame, columns=columns, show="headings")
        for col in columns:
            self.book_table.heading(col, text=col)
            self.book_table.column(col, width=150)

        self.book_table.pack(fill="both", expand=True)
        self.refresh_book_table()

        ttk.Button(self.content_frame, text="Hapus Buku", command=self.delete_book).pack(pady=5)

    def refresh_book_table(self):
        for row in self.book_table.get_children():
            self.book_table.delete(row)
        for b in self.books:
            self.book_table.insert("", "end",
                                   values=(b["id"], b["judul"], b["penulis"], b["tahun"], b["stok"]))

    def open_add_book(self):
        win = tk.Toplevel()
        win.title("Tambah Buku")
        win.geometry("350x300")

        ttk.Label(win, text="Judul:").pack()
        judul = ttk.Entry(win)
        judul.pack()

        ttk.Label(win, text="Penulis:").pack()
        penulis = ttk.Entry(win)
        penulis.pack()

        ttk.Label(win, text="Tahun:").pack()
        tahun = ttk.Entry(win)
        tahun.pack()

        ttk.Label(win, text="Stok:").pack()
        stok = ttk.Entry(win)
        stok.pack()

        def save():
            if not judul.get():
                return messagebox.showerror("Error", "Judul tidak boleh kosong")

            new_book = {
                "id": len(self.books) + 1,
                "judul": judul.get(),
                "penulis": penulis.get(),
                "tahun": tahun.get(),
                "stok": int(stok.get())
            }

            self.books.append(new_book)
            self.save_data()
            self.refresh_book_table()
            win.destroy()

        ttk.Button(win, text="Simpan", command=save).pack(pady=10)

    def delete_book(self):
        selected = self.book_table.selection()
        if not selected:
            return messagebox.showwarning("Pilih Buku", "Pilih buku yang akan dihapus")

        values = self.book_table.item(selected)["values"]
        book_id = values[0]

        self.books = [b for b in self.books if b["id"] != book_id]
        self.save_data()
        self.refresh_book_table()

    # MEMBERS
    def show_members(self):
        self.clear_content()

        tk.Label(self.content_frame, text="👤 Daftar Anggota",
                 font=("Arial", 20, "bold"),
                 bg=STYLE["bg_main"]).pack(pady=10)

        ttk.Button(self.content_frame, text="Tambah Anggota", command=self.open_add_member).pack(pady=10)

        cols = ("ID", "Nama", "Email")
        self.member_table = ttk.Treeview(self.content_frame, columns=cols, show="headings")
        for c in cols:
            self.member_table.heading(c, text=c)
            self.member_table.column(c, width=200)
        self.member_table.pack(fill="both", expand=True)

        self.refresh_member_table()

        ttk.Button(self.content_frame, text="Hapus Anggota", command=self.delete_member).pack(pady=5)

    def refresh_member_table(self):
        for row in self.member_table.get_children():
            self.member_table.delete(row)
        for m in self.members:
            self.member_table.insert("", "end", values=(m["id"], m["nama"], m["email"]))

    def open_add_member(self):
        win = tk.Toplevel()
        win.title("Tambah Anggota")
        win.geometry("320x240")

        ttk.Label(win, text="Nama:").pack()
        nama = ttk.Entry(win)
        nama.pack()

        ttk.Label(win, text="Email:").pack()
        email = ttk.Entry(win)
        email.pack()

        def save():
            if not nama.get():
                return messagebox.showerror("Error", "Nama wajib diisi")

            if not email.get() or "@gmail.com" not in email.get():
                return messagebox.showerror("Error", "Email harus valid & berakhiran @gmail.com")

            new_member = {
                "id": len(self.members) + 1,
                "nama": nama.get(),
                "email": email.get()
            }

            self.members.append(new_member)
            self.save_data()
            self.refresh_member_table()
            win.destroy()

        ttk.Button(win, text="Simpan", command=save).pack(pady=10)

    def delete_member(self):
        selected = self.member_table.selection()
        if not selected:
            return messagebox.showwarning("Error", "Pilih anggota dahulu")

        member_id = self.member_table.item(selected)["values"][0]
        self.members = [m for m in self.members if m["id"] != member_id]
        self.save_data()
        self.refresh_member_table()

    # TRANSACTIONS
    def show_transactions(self):
        self.clear_content()

        tk.Label(self.content_frame, text="🔄 Transaksi Peminjaman",
                 font=("Arial", 20, "bold"),
                 bg=STYLE["bg_main"]).pack(pady=10)

        ttk.Button(self.content_frame, text="Buat Peminjaman Baru",
                   command=self.open_borrow_form).pack(pady=10)

        cols = ("ID", "Anggota", "Buku", "Pinjam", "Tempo", "Kembali")
        self.trx_table = ttk.Treeview(self.content_frame, columns=cols, show="headings")

        for c in cols:
            self.trx_table.heading(c, text=c)
            self.trx_table.column(c, width=150)

        self.trx_table.pack(fill="both", expand=True)
        self.refresh_trx_table()

        ttk.Button(self.content_frame, text="Konfirmasi Pengembalian",
                   command=self.return_book).pack(pady=10)

    def refresh_trx_table(self):
        for row in self.trx_table.get_children():
            self.trx_table.delete(row)

        for t in self.transactions:
            member = next(m["nama"] for m in self.members if m["id"] == t["member_id"])
            book = next(b["judul"] for b in self.books if b["id"] == t["book_id"])
            self.trx_table.insert("", "end", values=(
                t["id"], member, book, t["tanggal_pinjam"], t["jatuh_tempo"],
                t["tanggal_kembali"] or "-"
            ))

    def open_borrow_form(self):
        win = tk.Toplevel()
        win.title("Peminjaman Buku")
        win.geometry("350x250")

        ttk.Label(win, text="Pilih Anggota").pack()
        member_cb = ttk.Combobox(win, values=[f"{m['id']} - {m['nama']}" for m in self.members])
        member_cb.pack()

        ttk.Label(win, text="Pilih Buku").pack()
        book_cb = ttk.Combobox(win, values=[f"{b['id']} - {b['judul']}" for b in self.books])
        book_cb.pack()

        def borrow():
            member_id = int(member_cb.get().split(" - ")[0])
            book_id = int(book_cb.get().split(" - ")[0])

            today = datetime.today().strftime("%Y-%m-%d")
            tempo = (datetime.today() + timedelta(days=7)).strftime("%Y-%m-%d")

            trx = {
                "id": len(self.transactions) + 1,
                "member_id": member_id,
                "book_id": book_id,
                "tanggal_pinjam": today,
                "jatuh_tempo": tempo,
                "tanggal_kembali": None
            }

            self.transactions.append(trx)
            self.save_data()
            self.refresh_trx_table()
            win.destroy()

        ttk.Button(win, text="Pinjam", command=borrow).pack(pady=10)

    def return_book(self):
        selected = self.trx_table.selection()
        if not selected:
            return messagebox.showwarning("Error", "Pilih transaksi dahulu")

        trx_id = self.trx_table.item(selected)["values"][0]

        for t in self.transactions:
            if t["id"] == trx_id:
                t["tanggal_kembali"] = datetime.today().strftime("%Y-%m-%d")

        self.save_data()
        self.refresh_trx_table()

# RUN PROGRAM
if __name__ == "__main__":
    root = tk.Tk()
    BookFlowApp(root)
    root.mainloop()
