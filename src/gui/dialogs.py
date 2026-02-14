class ConfirmDialog:
    def __init__(self, parent=None):
        self.parent = parent

    def ask(self, message):
        print(message)
        return True
