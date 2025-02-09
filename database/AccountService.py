import time
import traceback

from database.DbHelper import UserAccount
from sqlalchemy import func, exists
from sqlalchemy import or_

class AccountService:
    def __init__(self, session):
        self.session = session

    def queryAcc(self, address):
        res = self.session.query(UserAccount).filter(UserAccount.address == address).first()
        return res

    def saveMemory2Db(self, memoryAccounts): # 将内存中的所有数据存储到数据库中
        accountsInDb = self.session.query(UserAccount).all()
        accounInDbDict = {}
        for account in accountsInDb:
            address = account.address
            accounInDbDict[address] = account

        for (accountEmail, accountInMemory) in memoryAccounts.items():
            #print(accountInMemory)
            address = accountInMemory.address
            try:
                accountInDb = accounInDbDict.get(address, None)
                if accountInDb:
                    memoryAccount = memoryAccounts[address]

                    accountInDb.address = memoryAccount.address
                    accountInDb.priv_key = memoryAccount.priv_key
                    accountInDb.ethBalance = memoryAccount.ethBalance
                    accountInDb.BPBalance = memoryAccount.BPBalance

                    accountInDb.lastCheckinTime = memoryAccount.lastCheckinTime
                    accountInDb.nextCheckinTime = memoryAccount.nextCheckinTime
                    accountInDb.lastSendTxTime = memoryAccount.lastSendTxTime
                    accountInDb.lastRefreshTime = memoryAccount.lastRefreshTime
                    accountInDb.lastCommentTime = memoryAccount.lastCommentTime
                    accountInDb.nextCommentTime = memoryAccount.nextCommentTime

                    accountInDb.memo = memoryAccount.memo

                else:
                    self.session.add(accountInMemory)
            except:
                traceback.print_exc()

        self.session.commit()


    def getInfo(self, pageSize, pageCount):
        offset_value = (pageCount - 1) * pageSize
        res = self.session.query(UserAccount).limit(pageSize).offset(offset_value).all()
        return res

    def getAccountCount(self):
        user_count = self.session.query(func.count(UserAccount.address)).scalar()
        return user_count


    def closeSession(self):
        self.session.close()