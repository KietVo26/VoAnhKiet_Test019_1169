import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ui.ecc import Ui_ECCWindow
import requests

class ECCApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_ECCWindow()
        self.ui.setupUi(self)
        self.ui.btn_gen_keys.clicked.connect(self.call_api_gen_keys)
        self.ui.btn_encrypt.clicked.connect(self.call_api_encrypt)
        self.ui.btn_decrypt.clicked.connect(self.call_api_decrypt)

    def show_error(self, message):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Critical)
        msg.setText(str(message))
        msg.exec_()

    def call_api_gen_keys(self):
        try:
            response = requests.get("http://127.0.0.1:5000/api/ecc/generate_keys")
            print("Status:", response.status_code)
            print("Response:", response.text)
            if response.status_code == 200:
                msg = QMessageBox()
                msg.setIcon(QMessageBox.Information)
                msg.setText(response.json()["message"])
                msg.exec_()
            else:
                self.show_error("API Error: " + response.text)
        except Exception as e:
            print("Exception:", e)
            self.show_error(str(e))

    def call_api_encrypt(self):
        try:
            payload = {"message": self.ui.txt_plain_text.toPlainText()}
            response = requests.post("http://127.0.0.1:5000/api/ecc/encrypt", json=payload)
            print("Status:", response.status_code)
            print("Response:", response.text)
            if response.status_code == 200:
                self.ui.txt_cipher_text.setText(response.json()["encrypted_message"])
                msg = QMessageBox()
                msg.setIcon(QMessageBox.Information)
                msg.setText("Encrypted Successfully")
                msg.exec_()
            else:
                self.show_error("API Error: " + response.text)
        except Exception as e:
            print("Exception:", e)
            self.show_error(str(e))

    def call_api_decrypt(self):
        try:
            payload = {"ciphertext": self.ui.txt_cipher_text.toPlainText()}
            response = requests.post("http://127.0.0.1:5000/api/ecc/decrypt", json=payload)
            print("Status:", response.status_code)
            print("Response:", response.text)
            if response.status_code == 200:
                self.ui.txt_plain_text.setText(response.json()["decrypted_message"])
                msg = QMessageBox()
                msg.setIcon(QMessageBox.Information)
                msg.setText("Decrypted Successfully")
                msg.exec_()
            else:
                self.show_error("API Error: " + response.text)
        except Exception as e:
            print("Exception:", e)
            self.show_error(str(e))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ECCApp()
    window.show()
    sys.exit(app.exec_())