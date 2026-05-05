import json
import os
import tkinter as tk
from tkinter import ttk, messagebox

data_file = "movies.json"
movies = []

entry_title = None
entry_genre = None
entry_year = None
entry_rating = None
tree = None
filter_genre_var = None
filter_genre_combo = None
filter_year_var = None

def load_data():
    global movies
    if os.path.exists(data_file):
        try:
            with open(data_file, "r", encoding="utf-8") as f:
                movies = json.load(f)
        except (json.JSONDecodeError, IOError):
            movies = []
    else:
        movies = []

def save_data():
    with open(data_file, "w", encoding="utf-8") as f:
        json.dump(movies, f, ensure_ascii=False, indent=4)

def validate_input(title, genre, year_str, rating_str):
    if not title.strip():
        return False, "Название фильма не может быть пустым."
    if not genre.strip():
        return False, "Жанр не может быть пустым."
    try:
        year = int(year_str)
        if year < 1888 or year > 2026:
            return False, "Год должен быть в диапазоне 1888–2026."
    except ValueError:
        return False, "Год должен быть целым числом."
    try:
        rating = float(rating_str)
        if rating < 0 or rating > 10:
            return False, "Рейтинг должен быть числом от 0 до 10."
    except ValueError:
        return False, "Рейтинг должен быть числом (например, 8.5)."
    return True, ""

def update_table(movies_to_show=None):
    global tree
    if movies_to_show is None:
        movies_to_show = movies
    for row in tree.get_children():
        tree.delete(row)
    for movie in movies_to_show:
        tree.insert("", tk.END, values=(
            movie["title"],
            movie["genre"],
            movie["year"],
            movie["rating"]
        ))

def update_genre_filter_combobox():
    global filter_genre_combo
    genres = sorted(set(m["genre"] for m in movies))
    filter_genre_combo["values"] = genres
    if not genres:
        filter_genre_combo["values"] = [""]

def add_movie():
    global entry_title, entry_genre, entry_year, entry_rating
    title = entry_title.get()
    genre = entry_genre.get()
    year = entry_year.get()
    rating = entry_rating.get()

    ok, msg = validate_input(title, genre, year, rating)
    if not ok:
        messagebox.showerror("Ошибка ввода", msg)
        return

    new_movie = {
        "title": title.strip(),
        "genre": genre.strip(),
        "year": int(year),
        "rating": float(rating)
    }
    movies.append(new_movie)
    save_data()
    messagebox.showinfo("Успех", f"Фильм \"{title}\" добавлен!")

    entry_title.delete(0, tk.END)
    entry_genre.delete(0, tk.END)
    entry_year.delete(0, tk.END)
    entry_rating.delete(0, tk.END)

    update_table()
    update_genre_filter_combobox()

def delete_selected():
    global tree
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Внимание", "Выберите фильм для удаления.")
        return
    item = selected[0]
    values = tree.item(item, "values")
    if not values:
        return
    title = values[0]
    for i, m in enumerate(movies):
        if m["title"] == title and m["year"] == int(values[2]):
            del movies[i]
            break
    save_data()
    update_table()
    update_genre_filter_combobox()
    messagebox.showinfo("Удалено", f"Фильм \"{title}\" удалён.")

def apply_filter():
    global filter_genre_var, filter_year_var
    genre_filter = filter_genre_var.get().strip()
    year_filter = filter_year_var.get().strip()

    filtered = movies[:]

    if genre_filter:
        filtered = [m for m in filtered if genre_filter.lower() in m["genre"].lower()]
    if year_filter:
        try:
            year_int = int(year_filter)
            filtered = [m for m in filtered if m["year"] == year_int]
        except ValueError:
            if year_filter:
                messagebox.showwarning("Фильтр по году", "Год должен быть числом. Фильтр по году не применяется.")

    update_table(filtered)

def clear_filters():
    global filter_genre_var, filter_year_var
    filter_genre_var.set("")
    filter_year_var.set("")
    update_table()

def create_widgets(root):
    global entry_title, entry_genre, entry_year, entry_rating, tree, filter_genre_var, filter_genre_combo, filter_year_var

    frame_add = ttk.LabelFrame(root, text="Добавить новый фильм", padding=5)
    frame_add.pack(fill="x", padx=10, pady=5)

    ttk.Label(frame_add, text="Название:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
    entry_title = ttk.Entry(frame_add, width=25)
    entry_title.grid(row=0, column=1, padx=5, pady=2)

    ttk.Label(frame_add, text="Жанр:").grid(row=0, column=2, sticky="w", padx=5, pady=2)
    entry_genre = ttk.Entry(frame_add, width=15)
    entry_genre.grid(row=0, column=3, padx=5, pady=2)

    ttk.Label(frame_add, text="Год:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
    entry_year = ttk.Entry(frame_add, width=10)
    entry_year.grid(row=1, column=1, padx=5, pady=2)

    ttk.Label(frame_add, text="Рейтинг (0-10):").grid(row=1, column=2, sticky="w", padx=5, pady=2)
    entry_rating = ttk.Entry(frame_add, width=10)
    entry_rating.grid(row=1, column=3, padx=5, pady=2)

    btn_add = ttk.Button(frame_add, text="Добавить фильм", command=add_movie)
    btn_add.grid(row=0, column=4, rowspan=2, padx=10, pady=2, sticky="ns")

    frame_filter = ttk.LabelFrame(root, text="Фильтрация", padding=5)
    frame_filter.pack(fill="x", padx=10, pady=5)

    ttk.Label(frame_filter, text="Жанр:").grid(row=0, column=0, padx=5, pady=2)
    filter_genre_var = tk.StringVar()
    filter_genre_combo = ttk.Combobox(frame_filter, textvariable=filter_genre_var, width=20)
    filter_genre_combo.grid(row=0, column=1, padx=5, pady=2)
    update_genre_filter_combobox()

    ttk.Label(frame_filter, text="Год выпуска:").grid(row=0, column=2, padx=5, pady=2)
    filter_year_var = tk.StringVar()
    filter_year_entry = ttk.Entry(frame_filter, textvariable=filter_year_var, width=10)
    filter_year_entry.grid(row=0, column=3, padx=5, pady=2)

    btn_apply = ttk.Button(frame_filter, text="Применить фильтр", command=apply_filter)
    btn_apply.grid(row=0, column=4, padx=5, pady=2)

    btn_clear = ttk.Button(frame_filter, text="Сбросить фильтр", command=clear_filters)
    btn_clear.grid(row=0, column=5, padx=5, pady=2)

    frame_table = ttk.Frame(root, padding=5)
    frame_table.pack(fill="both", expand=True, padx=10, pady=5)

    scroll_y = ttk.Scrollbar(frame_table, orient="vertical")
    scroll_y.pack(side="right", fill="y")

    columns = ("Название", "Жанр", "Год", "Рейтинг")
    tree = ttk.Treeview(frame_table, columns=columns, show="headings", yscrollcommand=scroll_y.set)
    scroll_y.config(command=tree.yview)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=150, anchor="center")
    tree.column("Название", width=250, anchor="w")
    tree.pack(fill="both", expand=True)

    btn_delete = ttk.Button(root, text="Удалить выбранный фильм", command=delete_selected)
    btn_delete.pack(pady=5)

def main():
    global movies
    root = tk.Tk()
    root.title("Movie Library - Личная кинотека")
    root.geometry("800x500")
    root.resizable(True, True)

    load_data()
    create_widgets(root)
    update_table()

    root.mainloop()

if __name__ == "__main__":
    main()