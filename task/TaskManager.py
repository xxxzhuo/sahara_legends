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
        self.login_tasks = {}  # 是否正在login



    def taskClaimShards(self, address):
        try:
            print(f"账号{address} 执行碎片领取任务")
            if self.login_tasks.get(address, None):
                return
            self.login_tasks[address] = True
            currTime = int(time.time())
            key = KeyCoder().decrypt(self.memHandler.data_pool[address].priv_key)
            bot = Bot(priv_key=key,  user_agent=self.memHandler.data_pool[address].user_agent)
            bot.walletLogin()
            bot.flushAll()
            tasks = bot.getAllData()
            if tasks != []:
                for task in tasks:
                    bot.claimSMShards(task)

                    self.memHandler.data_pool[address].lastClaimTime = currTime
                    self.memHandler.data_pool[address].nextClaimTime = currTime + Constants.ONE_DAY + random.randint(1,2 * 60 * 60)
            self.login_tasks[address] = False

            print(f"账号{address} 执行碎片领取任务完毕")

        except:
            self.login_tasks[address] = False
            traceback.print_exc()

    def exeClaimShards(self):  # 准备需要领取碎片的账号
        userAccounts = self.memHandler.getClaimTaskAccounts()
        for address in userAccounts:
            try:
                thread_pool.submit(self.taskClaimShards, address)
            except Exception as e:
                # 记录错误信息
                logging.error(f"领取任务执行失败，账号: {address}, 错误: {str(e)}")
                continue
    def execMakeTransaction(self): # 准备执行转账任务的账号
        userAccounts = self.memHandler.getClaimTaskAccounts()
        for address in userAccounts:
            thread_pool.submit(self.taskMakeTransaction, address)
    def taskMakeTransaction(self, address):
        try:
            print(f"账号{address} 执行转账任务")
            currTime = int(time.time())
            key = KeyCoder().decrypt(self.memHandler.data_pool[address].priv_key)
            bot = Bot(priv_key=key, user_agent=self.memHandler.data_pool[address].user_agent)
            SaBalance = bot.getSaharaBalance()
            self.memHandler.data_pool[address].SaBalance = SaBalance
            self.memHandler.data_pool[address].lastRefreshTime = currTime
            if SaBalance < Constants.LOW_BALANCE_TRHESHOLD:
                print("余额不够，不上链")
                return

            if currTime - self.memHandler.data_pool[address].lastSendTxTime < Constants.ONCHAIN_COOLDOWN:
                return
            tx_hash = bot.makeTransaction()
            print(f"交易Hash为: {tx_hash}")
            self.tx_hash_dict[address] = tx_hash
            self.memHandler.data_pool[address].lastSendTxTime = currTime
        except:
            traceback.print_exc()





    def execSave2Db(self): # 将内存中的数据同步到数据库中
        try:
            self.memHandler.save2Db()
        except:
            traceback.print_exc()

    def execRefreshData(self): # 刷新所有的数据
        unRefreshedAccounts = self.memHandler.getUnrefreshedData()
        for address in unRefreshedAccounts:
            thread_pool.submit(self.taskRefreshData, address)
    def execOnChainConfirmTask(self):
        userAccounts = self.memHandler.getConirmTaskAccounts()
        for address in userAccounts:
            thread_pool.submit(self.taskConfirm, address)

    def taskConfirm(self, address):  # 确认上链的任务
        try:
            print(f"账号{address} 执行上链确认任务")
            currTime = int(time.time())
            key = KeyCoder().decrypt(self.memHandler.data_pool[address].priv_key)
            bot = Bot(priv_key=key,  user_agent=self.memHandler.data_pool[address].user_agent)
            SaBalance = bot.getSaharaBalance()
            self.memHandler.data_pool[address].SaBalance = str(SaBalance)
            self.memHandler.data_pool[address].lastRefreshTime = currTime

            tx_hash = self.tx_hash_dict.get(address, None)
            print(f"账号{address} 执行上链确认任务完毕")

            if not tx_hash:
                print(f"账户{address}近期没有发送过交易, 无法确认交易是否成功")
                return

            receipt = bot.getTxReceipt(tx_hash=tx_hash)
            if receipt:
                self.taskRefreshData(address)
                self.memHandler.data_pool[address].lastClaimTime = currTime  # 上次签到的时间
                self.memHandler.data_pool[
                    address].nextClaimTime = currTime + Constants.ONE_DAY + random.randint(1,2 * 60 * 60)  # 下次签到的时间

        except:
            traceback.print_exc()

    def taskRefreshData(self, address):
        try:
            print(f"账号{address}执行刷新数据任务")
            if self.login_tasks.get(address, None):
                return
            if not self.memHandler.data_pool[address].user_agent:
                self.memHandler.data_pool[address].user_agent = UA.new()
            loginInfo = self.login_dict.get(address, None)
            hasDoLogin = False
            currTime = int(time.time())
            key = KeyCoder().decrypt(self.memHandler.data_pool[address].priv_key)
            bot = Bot(priv_key=key,  user_agent=self.memHandler.data_pool[address].user_agent)
            if not loginInfo or loginInfo['expireAt'] < currTime:
                bot.walletLogin()
                hasDoLogin = True
            else:
                bot.token = loginInfo['login_token']

            if hasDoLogin:
                self.login_dict[address] = {"login_token": bot.token, "expireAt": currTime + 6 * 60 * 60}

            shards = bot.getShardsAmount()
            SaBalance = bot.getSaharaBalance()
            print(f"地址{address}的碎片数量为: {shards}")
            print(f"地址{address}的账户余额为: {SaBalance}")

            self.memHandler.data_pool[address].shards = str(shards)
            self.memHandler.data_pool[address].SaBalance = str(SaBalance)


            self.memHandler.data_pool[address].lastRefreshTime = currTime

        except:
            traceback.print_exc()













