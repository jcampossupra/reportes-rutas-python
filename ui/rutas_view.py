import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta

from tkcalendar import DateEntry  # pip install tkcalendar


class RutasView(ttk.Frame):
    def __init__(self, master, usuario, rutas_service, excel_service, on_logout):
        super().__init__(master, padding=12)
        self.usuario = usuario
        self.rutas_service = rutas_service
        self.excel_service = excel_service
        self.on_logout = on_logout

        # NOTA: ya NO mostramos id en columnas visibles
        self.columns = [
            ("_sel", "✔", 40),  # columna visual para seleccionar
            ("fecha", "FECHA", 90),
            ("usuario_nombre", "USUARIO", 160),
            ("punto_gestion_descripcion", "LUGAR O EMPRESA", 220),
            ("direccion", "DIRECCIÓN", 260),
            ("contacto", "CONTACTO", 160),
            ("telefono", "TELÉFONO", 120),
            ("fecha_tope", "FECHA TOPE", 95),
            ("hora_tope", "HORA", 70),
            ("prioridad", "PRIORIDAD", 90),
            ("estado", "ESTADO", 110),
            ("sector_nombre", "SECTOR", 220),  # más ancho para que se vea mejor
            ("detalle", "DETALLE", 260),
            ("referencia", "REFERENCIA", 160),
            ("observacion", "OBSERVACIÓN", 260),
            ("prioridad_adm", "PRIORIDAD ADM", 120),
        ]

        # Guardamos id internamente (no visible)
        self._iid_to_id = {}      # iid(tree) -> id real
        self._selected_ids = set()  # ids seleccionados

        self._setup_style()

        top = ttk.Frame(self)
        top.pack(fill="x")

        ttk.Label(top, text="RUTAS", style="Header.TLabel").pack(side="left")
        ttk.Label(top, text=f"Usuario: {usuario.get('name')}", foreground="#333").pack(side="left", padx=18)

        ttk.Button(top, text="Cerrar sesión", command=self.on_logout).pack(side="right")

        filtros = ttk.Labelframe(self, text="Búsqueda de rutas", padding=12)
        filtros.pack(fill="x", pady=10)

        ttk.Label(filtros, text="Desde:", style="SubHeader.TLabel").grid(row=0, column=0, sticky="w")
        self.date_desde = DateEntry(
            filtros,
            width=12,
            date_pattern="yyyy-mm-dd"
        )
        self.date_desde.grid(row=0, column=1, sticky="w", padx=(8, 0))

        ttk.Label(filtros, text="Hasta:", style="SubHeader.TLabel").grid(row=0, column=2, sticky="w", padx=(18, 0))
        self.date_hasta = DateEntry(
            filtros,
            width=12,
            date_pattern="yyyy-mm-dd"
        )
        self.date_hasta.grid(row=0, column=3, sticky="w", padx=(8, 0))

        ttk.Button(filtros, text="Buscar", command=self.on_buscar).grid(row=0, column=4, padx=(18, 0))
        ttk.Button(filtros, text="Exportar seleccionados", command=self.on_exportar_seleccionados).grid(row=0, column=5, padx=(10, 0))

        ttk.Button(filtros, text="Seleccionar todo", command=self.on_seleccionar_todo).grid(row=0, column=6, padx=(10, 0))
        ttk.Button(filtros, text="Limpiar selección", command=self.on_limpiar_seleccion).grid(row=0, column=7, padx=(10, 0))

        # Defaults fechas (como antes)
        self.date_desde.set_date(datetime(2026, 2, 1).date())
        self.date_hasta.set_date(datetime.now().date())

        cont = ttk.Frame(self)
        cont.pack(fill="both", expand=True)

        # Treeview
        self.tree = ttk.Treeview(cont, columns=[c[0] for c in self.columns], show="headings", selectmode="browse")
        self.vsb = ttk.Scrollbar(cont, orient="vertical", command=self.tree.yview)
        self.hsb = ttk.Scrollbar(cont, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=self.vsb.set, xscrollcommand=self.hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        self.vsb.grid(row=0, column=1, sticky="ns")
        self.hsb.grid(row=1, column=0, sticky="ew")

        cont.rowconfigure(0, weight=1)
        cont.columnconfigure(0, weight=1)

        for key, title, width in self.columns:
            self.tree.heading(key, text=title)
            # la columna _sel no debe estirarse demasiado
            if key == "_sel":
                self.tree.column(key, width=width, minwidth=40, stretch=False, anchor="center")
            else:
                self.tree.column(key, width=width, minwidth=80, stretch=True)

        # Tags para color
        self.tree.tag_configure("ROW_ODD", background="#fbfbfb")
        self.tree.tag_configure("ROW_EVEN", background="#ffffff")
        self.tree.tag_configure("PRIORIDAD_ALTA", background="#ffecec")
        self.tree.tag_configure("ESTADO_PENDIENTE", background="#eaf3ff")

        # Click para marcar selección (columna ✔)
        self.tree.bind("<Button-1>", self._on_tree_click)

        # Data cache
        self.current_rows = []
        self.current_colnames = []

        self.on_buscar()

    def _setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"))
        style.configure("SubHeader.TLabel", font=("Segoe UI", 10, "bold"))

        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=24)

    def _clear_tree(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        self._iid_to_id.clear()

    def _format_dateentry_range(self):
        # DateEntry devuelve date; construimos rango [desde 00:00:00, hasta+1 día 00:00:00)
        desde_date = self.date_desde.get_date()
        hasta_date = self.date_hasta.get_date()

        desde_dt = datetime.combine(desde_date, datetime.min.time())
        hasta_dt = datetime.combine(hasta_date, datetime.min.time()) + timedelta(days=1)

        return desde_dt.strftime("%Y-%m-%d 00:00:00"), hasta_dt.strftime("%Y-%m-%d 00:00:00")

    def on_buscar(self):
        try:
            # tu service actual espera strings yyyy-mm-dd, aquí los damos desde DateEntry
            desde = self.date_desde.get_date().strftime("%Y-%m-%d")
            hasta = self.date_hasta.get_date().strftime("%Y-%m-%d")

            rows, colnames, _, _ = self.rutas_service.listar(desde, hasta)
            self.current_rows = rows
            self.current_colnames = colnames

            self._selected_ids.clear()
            self._clear_tree()

            # Insertar filas
            for idx, r in enumerate(rows):
                row_dict = dict(zip(colnames, r))

                # id real no visible
                id_real = row_dict.get("id")

                # visual checkbox
                sel_mark = "☐"  # no seleccionado

                values = []
                for col_key, _, _ in self.columns:
                    if col_key == "_sel":
                        values.append(sel_mark)
                    else:
                        v = row_dict.get(col_key)
                        values.append("" if v is None else str(v))

                tags = []
                tags.append("ROW_EVEN" if idx % 2 == 0 else "ROW_ODD")

                if str(row_dict.get("prioridad", "")).upper() == "ALTA":
                    tags.append("PRIORIDAD_ALTA")

                if str(row_dict.get("estado", "")).upper() == "PENDIENTE":
                    tags.append("ESTADO_PENDIENTE")

                iid = self.tree.insert("", "end", values=values, tags=tuple(tags))
                self._iid_to_id[iid] = id_real

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo consultar rutas.\n\nDetalle:\n{e}")

    def _on_tree_click(self, event):
        """
        Si el click cae en la columna de selección, alterna ☑ / ☐.
        """
        region = self.tree.identify("region", event.x, event.y)
        if region != "cell":
            return

        col = self.tree.identify_column(event.x)  # '#1' '#2' ...
        row_iid = self.tree.identify_row(event.y)
        if not row_iid:
            return

        # Columna #1 corresponde a "_sel"
        if col == "#1":
            id_real = self._iid_to_id.get(row_iid)
            if not id_real:
                return

            current_vals = list(self.tree.item(row_iid, "values"))
            is_checked = (current_vals[0] == "☑")

            if is_checked:
                current_vals[0] = "☐"
                if id_real in self._selected_ids:
                    self._selected_ids.remove(id_real)
            else:
                current_vals[0] = "☑"
                self._selected_ids.add(id_real)

            self.tree.item(row_iid, values=current_vals)

    def on_seleccionar_todo(self):
        self._selected_ids.clear()
        for iid in self.tree.get_children():
            id_real = self._iid_to_id.get(iid)
            if id_real is None:
                continue
            vals = list(self.tree.item(iid, "values"))
            vals[0] = "☑"
            self.tree.item(iid, values=vals)
            self._selected_ids.add(id_real)

    def on_limpiar_seleccion(self):
        self._selected_ids.clear()
        for iid in self.tree.get_children():
            vals = list(self.tree.item(iid, "values"))
            vals[0] = "☐"
            self.tree.item(iid, values=vals)

    def on_exportar_seleccionados(self):
        if not self.current_rows:
            messagebox.showinfo("Exportar", "No hay registros para exportar.")
            return

        if not self._selected_ids:
            messagebox.showinfo("Exportar", "No has seleccionado registros. Marca con ☑ las filas a exportar.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            initialfile=f"rutas_seleccionadas_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
        )
        if not filepath:
            return

        try:
            # Filtrar rows por ids seleccionados
            idx_id = self.current_colnames.index("id")
            filas_filtradas = [r for r in self.current_rows if r[idx_id] in self._selected_ids]

            # Exportar sin la columna _sel (solo columnas reales)
            columnas_export = [c for c in self.columns if c[0] != "_sel"]

            self.excel_service.exportar(
                filepath=filepath,
                columns=columnas_export,
                rows=filas_filtradas,
                colnames=self.current_colnames,
            )
            messagebox.showinfo("Exportar", f"Excel generado:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar.\n\nDetalle:\n{e}")