import logging
import random
import time
import traceback

from apscheduler.schedulers.background import BackgroundScheduler
from concurrent.futures import ThreadPoolExecutor

import Constants
from Bot import Bot
from database.AccountService import AccountService
from database.DbHelper import DbHelper
from encrypt.key_coder import KeyCoder
from task.MemHandler import MemHandler
from task.ua_gen import UA

thread_pool = ThreadPoolExecutor(max_workers=8000) # 使用线程池来完成任务

TOKEN_DURATION = 5 * 24 * 60 * 60 # token登录持续的时间

class TASK_TYPE:
    UNKNOWN = 0
    CONTRACT = 1
    CAPSULE = 2
    SWAP = 3

class TaskManager: # 任务调度函数
    def __init__(self):
        self.memHandler = MemHandler()
        self.memHandler.load() # 加载数据到内存中
        self.tx_hash_dict = {} # 上链的Hash备份
        self.login_dict = {}  #登入信息

    def taskComment(self, address):
        try:
            print(f"账号{address} 执行每日评论任务")
            currTime = int(time.time())
            key = KeyCoder().decrypt(self.memHandler.data_pool[address].priv_key)
            bot = Bot(priv_key=key,user_agent=self.memHandler.data_pool[address].user_agent)

            bot.newPost(user_agent=self.memHandler.data_pool[address].user_agent)
            self.memHandler.data_pool[address].lastCommentTime = currTime


            print(f"账号{address} 执行每日评论任务完毕")
        except:
            traceback.print_exc()

    def exeComment(self):  # 准备需要评论的帐号
        userAccounts = self.memHandler.getCommentTaskAccounts()
        for address in userAccounts:
            try:
                thread_pool.submit(self.taskComment, address)
            except Exception as e:
                # 记录错误信息
                logging.error(f"评论任务执行失败，账号: {address}, 错误: {str(e)}")
                continue

    def execSave2Db(self): # 将内存中的数据同步到数据库中
        try:
            self.memHandler.save2Db()
        except:
            traceback.print_exc()

    def execRefreshData(self): # 刷新所有的数据
        unRefreshedAccounts = self.memHandler.getUnrefreshedData()
        for address in unRefreshedAccounts:
            thread_pool.submit(self.taskRefreshData, address)

    def taskRefreshData(self, address):
        try:
            print(f"账号{address}执行刷新数据任务")
            if not self.memHandler.data_pool[address].user_agent:
                self.memHandler.data_pool[address].user_agent = UA.new()
            loginInfo = self.login_dict.get(address, None)
            hasDoLogin = False
            currTime = int(time.time())
            key = KeyCoder().decrypt(self.memHandler.data_pool[address].priv_key)
            bot = Bot(priv_key=key, user_agent=self.memHandler.data_pool[address].user_agent)
            if not loginInfo or loginInfo['expireAt'] < currTime:
                bot.walletLogin(user_agent=self.memHandler.data_pool[address].user_agent)
                hasDoLogin = True
            else:
                bot.token = loginInfo['login_token']

            if hasDoLogin:
                self.login_dict[address] = {"login_token": bot.token, "expireAt": currTime + 24 * 60 * 60}

            ethBalance = bot.getETHBalance()
            BPBalance = bot.getMyProfile(user_agent=self.memHandler.data_pool[address].user_agent)
            print(f"地址{address}的余额为: {BPBalance}")
            self.memHandler.data_pool[address].BPBalance = str(BPBalance)

            self.memHandler.data_pool[address].ethBalance = ethBalance
            self.memHandler.data_pool[address].lastRefreshTime = currTime

        except:
            traceback.print_exc()

    def execCheckin(self): # 执行合约任务
        userAccounts = self.memHandler.getCheckinTaskAccounts()
        for address in userAccounts:
            thread_pool.submit(self.taskCheckin, address)

    def taskCheckin(self, address):
        try:
            print(f"账号{address} 执行签到任务")
            currTime = int(time.time())
            key = KeyCoder().decrypt(self.memHandler.data_pool[address].priv_key)
            bot = Bot(priv_key=key,user_agent=self.memHandler.data_pool[address].user_agent)
            ethBalance = bot.getETHBalance()
            self.memHandler.data_pool[address].ethBalance = ethBalance
            self.memHandler.data_pool[address].lastRefreshTime = currTime
            if ethBalance < Constants.LOW_BALANCE_TRHESHOLD:
                print("余额不够，不上链")
                return

            if currTime - self.memHandler.data_pool[address].lastSendTxTime < Constants.ONCHAIN_COOLDOWN:
                return
            tx_hash = bot.checkin()
            print(f"交易Hash为: {tx_hash}")
            self.tx_hash_dict[address] = tx_hash
            self.memHandler.data_pool[address].lastSendTxTime = currTime
        except:
            traceback.print_exc()



    def execOnChainConfirmTask(self):
        userAccounts = self.memHandler.getConirmTaskAccounts()
        for address in userAccounts:
            thread_pool.submit(self.taskConfirm, address)


    def taskConfirm(self, address): # 确认上链的任务
        try:
            print(f"账号{address} 执行上链确认任务")
            currTime = int(time.time())
            key = KeyCoder().decrypt(self.memHandler.data_pool[address].priv_key)
            bot = Bot(priv_key=key,user_agent=self.memHandler.data_pool[address].user_agent)
            ethBalance = bot.getETHBalance()
            self.memHandler.data_pool[address].ethBalance = str(ethBalance)
            self.memHandler.data_pool[address].lastRefreshTime = currTime

            tx_hash = self.tx_hash_dict.get(address, None)
            if not tx_hash:
                print(f"账户{address}近期没有发送过交易, 无法确认交易是否成功")
                return

            receipt = bot.getTxReceipt(tx_hash=tx_hash)
            if receipt:
                self.memHandler.data_pool[address].lastCheckinTime = currTime # 上次签到的时间
                self.memHandler.data_pool[address].nextCheckinTime = currTime + Constants.CHECKIN_COOLDOWN + random.randint(1, 2 * 60 * 60)  # 下次签到的时间

        except:
            traceback.print_exc()


