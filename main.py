import tkinter as tk
from tkinter import ttk

from db import Database
from repositories.auth_repo import AuthRepository
from repositories.rutas_repo import RutasRepository
from services.auth_service import AuthService
from services.rutas_service import RutasService
from services.excel_service import ExcelService
from ui.login_view import LoginView
from ui.rutas_view import RutasView

class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Rutas - SVP_SUPRALIVE")
        self.geometry("1250x650")
        self.minsize(1100, 600)

        self.db = Database()
        
        try:
            self.db.debug_info()
        except Exception as e:
            print("DEBUG ERROR DB =>", e)

        # DI simple
        self.auth_service = AuthService(AuthRepository(self.db))
        self.rutas_service = RutasService(RutasRepository(self.db))
        self.excel_service = ExcelService()

        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self._current_view = None
        self.show_login()

        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _set_view(self, view):
        if self._current_view:
            self._current_view.destroy()
        self._current_view = view
        self._current_view.pack(fill="both", expand=True)

    def show_login(self):
        view = LoginView(
            self.container,
            auth_service=self.auth_service,
            on_success=self.show_rutas,
        )
        self._set_view(view)

    def show_rutas(self, usuario):
        view = RutasView(
            self.container,
            usuario=usuario,
            rutas_service=self.rutas_service,
            excel_service=self.excel_service,
            on_logout=self.show_login,
        )
        self._set_view(view)

    def on_close(self):
        self.db.close()
        self.destroy()

if __name__ == "__main__":
    app = MainApp()
    app.mainloop()
