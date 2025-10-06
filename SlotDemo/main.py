# Vị trí: src/main.py
 
import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication
from src.MainWindow import MainWindow
 
def main():
    """Main entry point for the application."""
   
    app = QApplication(sys.argv)
   
    # Create and show the main window (MainWindow)
    window = MainWindow()
    window.show()
   
    # Start the application event loop and exit the system when finished
    sys.exit(app.exec())
 
if __name__ == '__main__':
    main()