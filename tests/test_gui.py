import tkinter as tk
import pandas as pd
from main import DashboardVendasApp

def test_gui_elements_exist():
    root = tk.Tk(); root.withdraw()
    app = DashboardVendasApp(root)

    assert hasattr(app, "tree")
    assert hasattr(app, "txt_stats")
    assert hasattr(app, "txt_relatorio")
    assert hasattr(app, "cbo_ano")
    assert hasattr(app, "cbo_categoria")
    assert hasattr(app, "cbo_produto")