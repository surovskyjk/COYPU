import sys
from PySide6.QtWidgets import QApplication
import design_look
from gui import MainWindow

# Main Function
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Set application icon
    app.setWindowIcon(design_look.applicationIcon())

    window = MainWindow()
    window.show()
    sys.exit(app.exec())

# Run the application
if __name__ == "__main__":
    main()