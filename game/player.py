class Player:
    def __init__(self, id):
        self.__id = id
        self.__pawn_list = []
        self.__disk_list = []
        self.__statue = False

    def get_id(self):
        return self.__id

    def set_pawn(self, pawn):
        self.__pawn_list.append(pawn)

    def remove_pawn(self, pawn):
        if pawn in self.__pawn_list:
            self.__pawn_list.remove(pawn)

    def get_pawn_list(self):
        return self.__pawn_list

    def get_pawn(self, index):
        return self.__pawn_list[index]

    def set_disk(self, disk):
        self.__disk_list.append(disk)

    def get_disk_list(self):
        return self.__disk_list

    def get_disk(self, index):
        return self.__disk_list[index]

    def remove_disk(self, disk):
        if disk in self.__disk_list:
            self.__disk_list.remove(disk)

    def is_eliminated(self):
        return self.__statue

    def check_elimination(self):
        if len(self.__pawn_list) == 0:
            self.__statue = True
