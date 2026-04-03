import stat
import os
import sys
import operator
#NOTE- must be run from elevated terminal otherwise errors out

class crawler:
    def __init__(self,startPoint):
        self.currentLoc=startPoint
    
    def scanNode(self):
        try:
            value=os.stat(self.currentLoc)
            value=value.st_size
            return self.currentLoc,value
        except:
            return None
    
    def getAllChildren(self):
        try:
            return os.listdir(self.currentLoc)
        except:
            return ()
        
    def moveCrawler(self,newLoc):
        self.currentLoc=newLoc
    
    def checkIsFolder(self,toCheck):
        #checks if given filepath points to folder or file (true == folder)
        try:
            return stat.S_ISDIR(os.stat(toCheck).st_mode)
        except:
            return False
        
    def checkInFolder(self):
        #tests if pointing to folder or file (true == folder)
        try:
            return stat.S_ISDIR(os.stat(self.currentLoc).st_mode)
        except:
            return False
        
    def returnCurrentLoc(self):
        return self.currentLoc
    
    def checkIfPathToOneDrive(self,toCheck):
        pathAsList=toCheck.split("\\")
        if "OneDrive" in pathAsList:
            return True
        else:
            return False

class scribe:
    def __init__(self):
        self.log=open(os.getcwd()+"\\sizeLog.txt",mode="w")
        self.targetLen = 240

    def writeSize(self,file):
        lineLen = len(f"{file[0]}|{file[1]/1000000} mb\n")
        if not lineLen >= self.targetLen:
            self.log.write(f"{file[0]}{" "*(self.targetLen-lineLen)}|{file[1] / 1000000} mb\n")
        else:
            self.log.write(f"{file[0]}|{file[1]/1000000} mb\n")

class main:
    def __init__(self):
        self.startLoc=input("Enter 1 to scan C drive, or enter directory to start from: ")
        if self.startLoc == "1":
            self.startLoc = "C:\\"
        self.crawler = crawler(self.startLoc)
        self.scribe=scribe()
        self.stack=[]
        self.stack.append(self.startLoc)
        self.sizes={}
    
    def encodeSize(self,file):
        #takes tuple of filename, filesize and stores them in dict
        self.sizes[file[0]]=file[1]

    def scanSystem(self):
        #step one- pop first item in stack and set as current location
        self.crawler.moveCrawler(self.stack.pop(-1))
        print(f"Currently at {self.crawler.returnCurrentLoc()}")
        #step two- check if currently pointing to folder and if so add all children into stack
        if self.crawler.checkInFolder():
            toAdd=self.crawler.getAllChildren()
            #add all leafs to stack before folders, so folders will be traversed before leaves are registered
            addSecond=[]
            for x in toAdd:
                if not self.crawler.checkIsFolder(f"{self.crawler.returnCurrentLoc()}\\{x}"):
                    self.stack.append(f"{self.crawler.returnCurrentLoc()}\\{x}")
                else:
                    addSecond.append(x)
            for x in addSecond:
                #ignores folders pointing to onedrive as not stored on this pc so do not need to be logged
                if not self.crawler.checkIfPathToOneDrive(f"{self.crawler.returnCurrentLoc()}\\{x}"):
                    self.stack.append(f"{self.crawler.returnCurrentLoc()}\\{x}")
            #step three- move to next node until at a leaf
            self.scanSystem()
            #log size of current folder here
            dataToWrite=self.crawler.scanNode()
            if dataToWrite is not None:        
                self.scribe.writeSize(dataToWrite)
                self.encodeSize(dataToWrite)

        else:
            #log size of file
            dataToWrite=self.crawler.scanNode()
            if dataToWrite is not None: 
                self.scribe.writeSize(dataToWrite)
                self.encodeSize(dataToWrite)

        if len(self.stack)!=0:
            #if all paths not explored, keep going
            self.scanSystem()

    def finalFinishes(self):
        #outputs 100 largest files
        self.sizes=sorted(self.sizes.items(), key=operator.itemgetter(1),reverse=True)
        output={}
        y=0
        for x in self.sizes:
            output[x[0]]=x[1]
            y+=1
            if y>=100:
                break 
        for x in output.items():
            print(x)
        
if __name__ == "__main__":
    print("if errors occur/weird behaviour run in an elevated terminal")
    sys.setrecursionlimit(10**6)
    execute=main()
    execute.scanSystem()
    execute.finalFinishes()
    input("Enter to end")