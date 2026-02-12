class Disk:
    def __init__(self, value):
        self.__value = value
        self.__hide = True

    def get_value(self):
        return self.__value

    def hide(self):
        self.__hide = True

    def reveal(self):
        self.__hide = False

    def is_hidden(self):
        return self.__hide
