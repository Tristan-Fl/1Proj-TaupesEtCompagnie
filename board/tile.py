class Tile:
    def __init__(self,q,r,s):
        self.__q = q
        self.__r = r
        self.__s = s
        self.__statue = 0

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

    def set_statue(self, statue):
        self.__statue = statue

    def get_statue(self):
        return self.__statue