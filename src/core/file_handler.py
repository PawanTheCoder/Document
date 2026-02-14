import shutil


class FileHandler:
    def move(self, src, dst):
        shutil.move(src, dst)

    def copy(self, src, dst):
        shutil.copy2(src, dst)
