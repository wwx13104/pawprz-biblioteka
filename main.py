class Book:
    def __init__(self, title, author, total_copies):
        self._title = title
        self._author = author
        self._total_copies = total_copies
        self._available_copies = total_copies
        self._reservations = []

    def borrow(self):
        if self._available_copies > 0:
            self._available_copies -= 1
            return True
        return False

    def return_book(self):
        if self._available_copies < self._total_copies:
            self._available_copies += 1

    def __str__(self):
        return f"{self._title} - {self._author} | dostępne: {self._available_copies}"

    @property
    def title(self):
        return self._title

    @property
    def author(self):
        return self._author

    @property
    def available_copies(self):
        return self._available_copies

    @property
    def total_copies(self):
        return self._total_copies

    @property
    def reservations(self):
        return self._reservations


class User:
    def __init__(self, login, password, role):
        self._login = login
        self._password = password
        self._role = role

    def check_password(self, password):
        return self._password == password

    @property
    def login(self):
        return self._login

    @property
    def role(self):
        return self._role


class Reader(User):
    def __init__(self, login, password):
        super().__init__(login, password, "reader")
        self._borrowed = []

    def borrow_book(self, book):
        if book.borrow():
            self._borrowed.append(book)
            return True
        return False

    def get_borrowed(self):
        return self._borrowed


class Librarian(User):
    def __init__(self, login, password):
        super().__init__(login, password, "librarian")


# ==========================
# LIBRARY
# ==========================
class Library:
    def __init__(self):
        self._books = []
        self._users = []
        self._extension_requests = []

    def add_book(self, book):
        self._books.append(book)

    def add_user(self, user):
        self._users.append(user)

    def find_user(self, login):
        return next((u for u in self._users if u.login == login), None)

    # --------------------------
    # KSIĄŻKI
    # --------------------------
    def list_books(self):
        list(map(lambda x: print(f"{x[0]}. {x[1]}"), enumerate(self._books)))

    def get_book_by_index(self, index):
        try:
            return self._books[index]
        except IndexError:
            return None

    def borrow_book(self, reader, book):
        if reader.borrow_book(book):
            return "Wypożyczono"
        return "Brak dostępnych egzemplarzy"

    def reserve_book(self, reader, book):
        if book.available_copies > 0:
            return "Książka jest dostępna"

        if reader.login not in book.reservations:
            book.reservations.append(reader.login)
            return "Zarezerwowano"

        return "Już zarezerwowano"

    # --------------------------
    # FILTER
    # --------------------------
    def filter_books(self, phrase="", available_only=False):
        result = filter(
            lambda b: phrase.lower() in b.title.lower()
            or phrase.lower() in b.author.lower(),
            self._books
        )

        if available_only:
            result = filter(lambda b: b.available_copies > 0, result)

        return list(result)

    # --------------------------
    # SORT
    # --------------------------
    def sort_books(self, key):
        keys = {
            "title": lambda b: b.title.lower(),
            "author": lambda b: b.author.lower(),
            "copies": lambda b: b.available_copies
        }
        return sorted(self._books, key=keys.get(key, lambda b: b.title))

    # --------------------------
    # HOF
    # --------------------------
    def display_books(self, predicate):
        list(map(print, filter(predicate, self._books)))

    # --------------------------
    # STATYSTYKI (NAPRAWIONE)
    # --------------------------
    def most_popular_book(self):
        if not self._books:
            return None

        return max(
            self._books,
            key=lambda b: b.total_copies - b.available_copies
        )

    def active_borrowings_count(self):
        readers = list(filter(lambda u: isinstance(u, Reader), self._users))
        return sum(map(lambda r: len(r.get_borrowed()), readers))

    def readers_by_books(self):
        readers = list(filter(lambda u: isinstance(u, Reader), self._users))
        return sorted(readers, key=lambda r: len(r.get_borrowed()), reverse=True)

    def list_all_borrowings(self):
        readers = filter(lambda u: isinstance(u, Reader), self._users)

        borrowings = [
            f"{book.title} - {reader.login}"
            for reader in readers
            for book in reader.get_borrowed()
        ]

        list(map(print, borrowings))


# ==========================
# SAFE INPUT
# ==========================
def safe_int(prompt):
    try:
        return int(input(prompt))
    except ValueError:
        print("❌ Podaj liczbę!")
        return None


# ==========================
# MENUS
# ==========================
def reader_menu(user):
    while True:
        print("\n1. Katalog")
        print("2. Wypożycz")
        print("3. Moje książki")
        print("4. Rezerwuj")
        print("5. Filtruj")
        print("6. Sortuj")
        print("7. Wyloguj")

        c = input("Wybór: ")

        if c == "1":
            library.list_books()

        elif c == "2":
            library.list_books()
            idx = safe_int("Wybierz numer: ")
            if idx is None:
                continue
            book = library.get_book_by_index(idx)
            if not book:
                print("❌ Zły numer")
                continue
            print(library.borrow_book(user, book))

        elif c == "3":
            list(map(print, user.get_borrowed()))

        elif c == "4":
            library.list_books()
            idx = safe_int("Wybierz numer: ")
            if idx is None:
                continue
            book = library.get_book_by_index(idx)
            if not book:
                print("❌ Zły numer")
                continue
            print(library.reserve_book(user, book))

        elif c == "5":
            phrase = input("Fraza: ")
            only = input("Dostępne? (t/n): ") == "t"
            list(map(print, library.filter_books(phrase, only)))

        elif c == "6":
            key = input("title / author / copies: ")
            list(map(print, library.sort_books(key)))

        elif c == "7":
            break

        else:
            print("❌ Zły wybór")


def librarian_menu(user):
    while True:
        print("\n1. Wypożyczenia")
        print("2. Statystyki")
        print("3. Wyloguj")

        c = input("Wybór: ")

        if c == "1":
            library.list_all_borrowings()

        elif c == "2":
            print("\nNajpopularniejsza:", library.most_popular_book())
            print("Aktywne wypożyczenia:", library.active_borrowings_count())

            list(map(
                lambda r: print(f"{r.login} - {len(r.get_borrowed())}"),
                library.readers_by_books()
            ))

        elif c == "3":
            break

        else:
            print("❌ Zły wybór")


# ==========================
# INIT
# ==========================
library = Library()

library.add_book(Book("Wiedźmin", "Sapkowski", 3))
library.add_book(Book("Lalka", "Prus", 2))
library.add_book(Book("1984", "Orwell", 1))
library.add_book(Book("Hobbit", "Tolkien", 5))

library.add_user(Reader("ala", "1234"))
library.add_user(Reader("jan", "abcd"))
library.add_user(Librarian("admin", "admin"))


def login():
    for _ in range(3):
        l = input("Login: ")
        p = input("Hasło: ")

        user = library.find_user(l)

        if user and user.check_password(p):
            return user

        print("Błędne dane")

    return None


def main():
    while True:
        user = login()
        if not user:
            break

        if user.role == "reader":
            reader_menu(user)
        else:
            librarian_menu(user)


if __name__ == "__main__":
    main()