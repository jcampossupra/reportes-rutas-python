from openpyxl import Workbook
from openpyxl.utils import get_column_letter

class ExcelService:
    def exportar(self, filepath: str, columns, rows, colnames):
        wb = Workbook()
        ws = wb.active
        ws.title = "RUTAS"

        headers = [c[1] for c in columns]
        keys = [c[0] for c in columns]

        ws.append(headers)

        for r in rows:
            row_dict = dict(zip(colnames, r))
            ws.append([row_dict.get(k, "") for k in keys])

        # Congelar primera fila
        ws.freeze_panes = "A2"

        # AutoFilter
        ws.auto_filter.ref = ws.dimensions

        # Ajuste simple de anchos (máx 45)
        for col_idx, header in enumerate(headers, start=1):
            max_len = len(str(header))
            for row_idx in range(2, ws.max_row + 1):
                val = ws.cell(row=row_idx, column=col_idx).value
                if val is None:
                    continue
                max_len = max(max_len, len(str(val)))
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 2, 45)

        wb.save(filepath)