class TranspositionCipher:
    def encrypt(self, message, key):
        key = int(key)
        ciphertext = [''] * key
        for col in range(key):
            pointer = col
            while pointer < len(message):
                ciphertext[col] += message[pointer]
                pointer += key
        return ''.join(ciphertext)

    def decrypt(self, ciphertext, key):
        key = int(key)
        num_cols = key
        num_rows = len(ciphertext) // key
        num_extra = len(ciphertext) % key
        plaintext = [''] * num_cols
        col, row = 0, 0
        for char in ciphertext:
            plaintext[col] += char
            row += 1
            if (row == num_rows + (1 if col < num_extra else 0)):
                col += 1
                row = 0
        result = ''
        for row in range(num_rows + 1):
            for col in range(num_cols):
                if row < len(plaintext[col]):
                    result += plaintext[col][row]
        return result