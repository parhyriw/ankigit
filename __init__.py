import csv
import json
import os
import uuid
from array import typecodes

from anki.scheduler.base import CardId, Sequence
from aqt import mw

# import all of the Qt GUI library
from aqt.qt import *

# import the "show info" tool from utils.py
from aqt.utils import getText, qconnect, showInfo

# We're going to add a menu item below. First we want to create a function to
# be called when the menu item is activated.
config = mw.addonManager.getConfig(__name__)
user_files = mw.addonManager._userFilesPath("ankigit")
id_table_file = os.path.join(user_files, "id_table.csv")
cards_folder = os.path.join(user_files, "cards")
types_folder = os.path.join(user_files, "types")
mw.addonManager.writeConfig(__name__, {"deck": "Physique"})
# if mw.col is None:
#     exit()
deck_name = "acide-base"


# deck_id = mw.col.decks.id_for_name(deck_name)
# card_ids = mw.col.find_cards(f"deck:{deck_name}")
# print(card_ids)
class IdTable:
    def __init__(self):
        self.uuid = []
        self.id = []

    def import_file(self, file_csv):
        with open(file_csv, "r") as file:
            reader = csv.reader(file)
            for lines in reader:
                self.id.append(lines[0])
                self.uuid.append(lines[1])

    def append_ids(self, ids: tuple[CardId, uuid.UUID]):
        id, uuid = ids
        self.uuid.append(uuid)
        self.id.append(id)

    def delete(self, id: str):
        indice = self.id.index(id)
        self.id.pop(indice)
        self.uuid.pop(indice)

    def save(self, file_path):
        with open(file_path, "w") as file:
            for i in range(len(self.id)):
                file.write(f"{self.id[i]},{self.uuid[i]}\n")
            file.close()

    def uuid_from_id(self, id):
        return self.uuid[self.id.index(id)]

    def id_from_uuid(self, uuid):
        return self.id[self.uuid.index(id)]


def load_id_table():
    if os.path.exists(id_table_file):
        showInfo("exist")
        global id_table
        id_table = IdTable()
        id_table.import_file(id_table_file)
        showInfo("loaded")
    else:
        showInfo("not exist")
        print("File doesn't exist, creating it")
        file = open(id_table_file, "a")
        file.close()
        load_id_table()
    if not os.path.exists(cards_folder):
        os.mkdir(cards_folder)
    if not os.path.exists(types_folder):
        os.mkdir(types_folder)


def verify_card_id(card_ids: Sequence[CardId]):
    ids = id_table.id
    for id in card_ids:
        if str(id) in ids:
            pass
        else:
            showInfo(f"new : {id}")
            id_table.append_ids((id, get_uuid()))
            card_to_file(id)


def card_to_file(id):
    pass


def get_uuid() -> uuid.UUID:
    return uuid.uuid4()


def import_cards():
    if mw.col is None:
        exit()
    card_ids = mw.col.find_cards(f"deck:{deck_name}")
    verify_card_id(card_ids)
    showInfo("imported new cards")
    id_table.save(id_table_file)
    showInfo("saved")


def testFunction() -> None:
    if mw.col is None:
        exit()
    cardCount = mw.col.card_count()
    # show a message box
    showInfo("Card count: %d" % cardCount)
    getText(prompt="paquet", default="ankigit")


# create a new menu item, "test"
action = QAction("test", mw)
action2 = QAction("Load id_table", mw)
action3 = QAction("import cards", mw)
# set it to call testFunction when it's clicked
qconnect(action.triggered, testFunction)
qconnect(action2.triggered, load_id_table)
qconnect(action3.triggered, import_cards)
# and add it to the tools menu
mw.form.menuTools.addAction(action)
mw.form.menuTools.addAction(action2)
mw.form.menuTools.addAction(action3)
