class Player:
    def __init__(self, idPlayer):
        self.__id = idPlayer
        self.__is_ai = False
        self.__pawn_list = []
        self.__disk_list = []
        self.__dead = False

#id
    def get_id(self):
        return self.__id

#pawn
    def set_pawn(self, pawn):
        self.__pawn_list.append(pawn)

    def remove_pawn(self, pawn):
        if pawn in self.__pawn_list:
            self.__pawn_list.remove(pawn)

    def clear_pawns(self):
        self.__pawn_list = []

    def get_pawn_list(self):
        return self.__pawn_list

#disk
    def set_disk(self, disk):
        self.__disk_list.append(disk)

    def get_disk_list(self):
        return self.__disk_list

    def get_disk(self, index):
        return self.__disk_list[index]

    def remove_disk(self, disk):
        if disk in self.__disk_list:
            self.__disk_list.remove(disk)

    def clear_disks(self):
        self.__disk_list.clear()

#alive/dead
    def is_eliminated(self):
        return self.__dead

    def eliminate(self):
        self.__dead = True

    def check_elimination(self):
        if len(self.__pawn_list) == 0:
            self.__dead = True

#ai

    def set_is_ai(self):
        self.__is_ai = True

    def get_is_ai(self):
        return self.__is_ai