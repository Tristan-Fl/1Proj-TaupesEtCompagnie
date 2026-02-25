class Disk:
    def __init__(self, value):
        self.__value = value
        self.__hide = True

    # value
    def get_value(self):
        return self.__value

    # hide/reveal
    def hide(self):
        self.__hide = True

    def reveal(self):
        self.__hide = False

    def is_hidden(self):
        return self.__hide