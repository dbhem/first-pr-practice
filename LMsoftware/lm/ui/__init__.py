"""Qt GUI package. Import ``run`` to launch the app."""


def run(argv=None):
    """Launch the GUI. Imports Qt lazily so the core package stays importable."""
    import sys
    from PySide6.QtWidgets import QApplication
    from .app import MainWindow

    app = QApplication.instance() or QApplication(argv or sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()
