class Tile:
    def __init__(self,q,r,s):
        self.__q = q
        self.__r = r
        self.__s = s
        self.__value = 0
        self.__hole = False
        self.__special = False

    def set_qrs(self, q,r,s):
        self.__q = q
        self.__r = r
        self.__s = s

    def get_qrs(self):
        return self.__q, self.__r, self.__s

    def set_q(self,q):
        self.__q = q

    def set_r (self,r):
        self.__r = r

    def set_s (self,s):
        self.__s = s

    def get_q(self):
        return self.__q

    def get_r(self):
        return self.__r

    def get_s(self):
        return self.__s

    def set_value(self, value):
        self.__value = value

    def get_value(self):
        return self.__value

    def get_hole(self):
        return self.__hole

    def set_hole(self):
        self.__hole = True
        return self.__hole

    def get_special(self):
        return self.__special

    def set_special(self):
        self.__special = True
        return self.__special