class Disk :
    def __init__(self, value):
        self.__value = value
        self.__hide = True

    def get_value(self):
        return self.__value

    def set_hide(self):
        self.__hide = True

    def set_reveal(self):
        self.__hide = False

    def get_hide(self):
        return self.__hide