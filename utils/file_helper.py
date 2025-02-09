import os
class FileHelper:
    def __init__(self, path="keys.txt"):
        self.path = path
        self.fileObj = open(self.path, "a+")
        self.fileObj.close()


    def addLines(self, contents):
        self.fileObj = open(self.path, "a+")
        self.fileObj.writelines(contents)
        self.fileObj.close()

    def getLines(self):
        if not os.path.exists(self.path):
            self.fileObj = open(self.path, "a+")
            self.fileObj.close()
        self.fileObj = open(self.path, "r+")
        line = self.fileObj.readline()
        count = 0
        str = ""
        while line:
            str = str + line
            line = self.fileObj.readline()
            count = count + 1
        self.fileObj.close()
        return str, count



