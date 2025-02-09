import time
import random
import Constants
from database.AccountService import AccountService
from database.DbHelper import DbHelper

class MemHandler:
    def __init__(self):
        self.data_pool = {}
        self.limit = Constants.EACH_ROUND_TAKE_LIMIT # 每条数据的限制条数

    def load(self): # 从数据库加载所有数据存储到当前的data_pool中
        account_service = AccountService(DbHelper.getInstance().getSession())
        pageSize = 100
        pageCount = 1
        totalDataCount = account_service.getAccountCount()
        print("共有" + str(totalDataCount) + "条数据要加载到内存中, 请稍等...")

        while len(self.data_pool.keys()) < totalDataCount:
            res = account_service.getInfo(pageSize=pageSize, pageCount=pageCount)
            for data in res:
                self.data_pool[data.address] = data
            pageCount += 1

        print("加载完毕，当前内存中共有" + str(len(self.data_pool.keys())) + "条数据")

    def save2Db(self): # 将内存中的数据存储到数据库中
        print("开始将内存数据写入数据库, 当前内存中共有" + str(len(self.data_pool.keys())) + "条数据...")
        account_service = AccountService(DbHelper.getInstance().getSession())
        account_service.saveMemory2Db(self.data_pool)
        print("内存数据同步到数据库完成！")

    def getUnrefreshedData(self): # 获取未刷新数据的用户
        validKeys = []
        currTime = int(time.time())


        for key, value in self.data_pool.items():
            if currTime - value.lastRefreshTime > Constants.REFRESH_COOLDOWN:
                validKeys.append(key)
            if len(validKeys) >= self.limit:
                return validKeys
        return validKeys




    def getCheckinTaskAccounts(self): # 获取需要执行合约的账户
        validKeys = []
        currTime = int(time.time())

        for key, value in self.data_pool.items():
            if currTime - value.nextCheckinTime > 0 and currTime - value.lastSendTxTime > Constants.ONCHAIN_COOLDOWN and int(value.ethBalance) > Constants.LOW_BALANCE_TRHESHOLD:
                validKeys.append(key)
            if len(validKeys) >= self.limit:
                return validKeys
        return validKeys

    def getCommentTaskAccounts(self): # 获取需要执行评论的账户
        validKeys = []
        currTime = int(time.time())

        for key, value in self.data_pool.items():
            if currTime - value.lastCommentTime > Constants.ONE_DAY+random.randint(1, 2 * 60 * 60):
                validKeys.append(key)
            if len(validKeys) >= self.limit:
                return validKeys
        return validKeys


    def getConirmTaskAccounts(self): # 上链需要确认的账户
        validKeys = []
        currTime = int(time.time())
        for key, value in self.data_pool.items():
            if currTime > value.nextCheckinTime and currTime - value.lastSendTxTime < Constants.ONCHAIN_COOLDOWN:
                validKeys.append(key)
            if len(validKeys) >= 10 * self.limit:
                return validKeys
        return validKeys


if __name__ == '__main__':
    memHandler = MemHandler()
    memHandler.load()
    memHandler.save2Db()





