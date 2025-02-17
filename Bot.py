import time
from datetime import datetime
import decimal
import math
import random
import string
import traceback
import uuid
import requests
from eth_account.messages import encode_defunct
from web3 import Web3

from eth_keys import keys
from eth_utils import decode_hex
from eth_abi import encode
from eth_abi.packed import encode_packed
from uniswap_universal_router_decoder import RouterCodec, FunctionRecipient

import json

from task.ua_gen import UA


def getUuid():
    # 生成一个随机的字符串,只包含数字和小写字母
    chars = string.digits + string.ascii_lowercase

    # 按照指定长度生成各个部分
    part1 = ''.join(random.choice(chars) for _ in range(7))
    part2 = ''.join(random.choice(chars) for _ in range(4))
    part3 = ''.join(random.choice(chars) for _ in range(4))
    part4 = ''.join(random.choice(chars) for _ in range(4))
    part5 = ''.join(random.choice(chars) for _ in range(12))

    # 用连字符连接各部分
    return f"{part1}-{part2}-{part3}-{part4}-{part5}"
def getAbi(path):
    file = open(path, "rb")
    abi = json.load(file)
    #abi = fileJson['result']
    return abi
def getProxy(proxy=None):
    if proxy is None:
        return None
    proxy_arr = proxy.split(":")
    ip = proxy_arr[0]
    port = proxy_arr[1]
    username = proxy_arr[2]
    password = proxy_arr[3]
    if not proxy:
        return None
    proxies = {'http': f"http://{username}:{password}@{ip}:{port}",
               'https': f"http://{username}:{password}@{ip}:{port}"
    }
    return proxies

STABLE_PROXY = "geo.iproyal.com:12321:mango123:19930712zm_streaming-1_skipispstatic-1"
#STABLE_PROXY = None


def getPubKeyByPrivKey(privKey): # 通过私钥得到钱包地址
    try:
        priv_key_bytes = decode_hex(privKey)
        privKey = keys.PrivateKey(priv_key_bytes)
        address = privKey.public_key.to_checksum_address()
        return address
    except:
        traceback.print_exc()
        return ""


RPC_URL_LIST = [
    "https://testnet.saharalabs.ai"
]
RPC_URL_LOGIN = "https://legends.saharalabs.ai/api/v1/login/wallet"
RPC_URL_WATER = "https://testnet.saharalabs.ai/"
RPC_URL_CHALLENGE = "https://legends.saharalabs.ai/api/v1/user/challenge"
RPC_URL_FLUSH = "https://legends.saharalabs.ai/api/v1/task/flush"
RPC_URL_CLAIM = "https://legends.saharalabs.ai/api/v1/task/claim"
RPC_URL_DATABATCH = "https://legends.saharalabs.ai/api/v1/task/dataBatch"
RPC_URL_FALL = "https://legends.saharalabs.ai/api/v1/task/flushAll"
RPC_URL_SHARDS = "https://legends.saharalabs.ai/api/v1/user/info"
uuid = "758cd284-7c51-4509-8139-84380d9230d0"
class Bot:
    def __init__(self, priv_key, user_agent, proxy=STABLE_PROXY):
        self.priv_key = priv_key
        self.address = getPubKeyByPrivKey(self.priv_key)
        self.rpc_url = random.choice(RPC_URL_LIST)
        self.web3 = Web3(Web3.HTTPProvider(self.rpc_url))
        self.contract_checkin = self.web3.eth.contract(address=Web3.to_checksum_address("0xA63c3D326a9cc14d2a681d178a2D7406f6Df5113"), abi=getAbi("abi/abi_checkin.json"))

        self.token = None
        self.proxy = proxy
        self.user_agent = user_agent
        self.uuid = None
        self.tx_hash = None

    def sign_message(self, message):
        """使用私钥对消息进行签名"""
        try:
            # 构造符合以太坊签名格式的消息
            message_bytes = encode_defunct(text=message)

            # 使用私钥进行签名
            signed_message = self.web3.eth.account.sign_message(
                message_bytes,
                private_key=self.priv_key
            )

            return signed_message.signature.hex()
        except Exception as e:
            print(f"签名失败: {str(e)}")
            return None


    def makeTransaction(self):
        chain_gas_price = self.web3.eth.gas_price
        value = random.randint(Web3.to_wei(1, "wei"), Web3.to_wei(0.0001, "ether"))

        transaction = {
            'nonce': self.web3.eth.get_transaction_count(self.address),
            'to': self.address,  # 发送给自己
            'value': value,  # 发送金额
            'gas': 21000,
            'gasPrice': self.web3.eth.gas_price,
            'chainId': 313313  # Goerli 测试网络的 Chain ID
        }

        signed_txn = self.web3.eth.account.sign_transaction(transaction, private_key=self.priv_key)
        tx_hash = self.web3.eth.send_raw_transaction(signed_txn.raw_transaction)
        return tx_hash.hex()

    def getTxReceipt(self, tx_hash):
        try:
            receipt = self.web3.eth.get_transaction_receipt(tx_hash)
            return receipt
        except:
            #traceback.print_exc()
            return None

    def getChallenge(self):
        headers = {
            "user-agent": self.user_agent,
            "content-type": "application/json",
            "referer": "https://faucet.saharalabs.ai/",
            "authorization": "Bearer null"
        }
        payload = {
            "address": self.address,
        }
        # 打印请求信息
        #print("请求 URL:", RPC_URL_CHALLENGE)
        #print("请求头:", headers)
        #print("请求数据:", payload)

        response = requests.post(
            RPC_URL_CHALLENGE,
            json=payload,
            headers=headers,
            proxies=getProxy(self.proxy)
        )

        # 打印响应信息
        #print("响应状态码:", response.status_code)
        #print("响应内容:", response.text)

        response.raise_for_status()
        challenge = response.json().get('challenge')
        #print(challenge)

        return challenge

    def makeFlush(self, taskID="1004"):
        headers = {
            "user-agent": self.user_agent,
            "content-type": "application/json",
            "referer": "https://legends.saharalabs.ai/",
            "authorization": "Bearer "+self.token
        }
        payload = {
            "taskID": taskID,
        }
        # 打印请求信息
       # print("请求 URL:", RPC_URL_FLUSH)
        #print("请求头:", headers)
        #print("请求数据:", payload)

        response = requests.post(
            RPC_URL_FLUSH,
            json=payload,
            headers=headers,
            proxies=getProxy(self.proxy)
        )

        # 打印响应信息
       # print("响应状态码:", response.status_code)
        #print("响应内容:", response.text)

        response.raise_for_status()

        return 0



    def claimShards(self):
        headers = {
            "user-agent": self.user_agent,
            "content-type": "application/json",
            "referer": "https://legends.saharalabs.ai/",
            "authorization": "Bearer "+self.token,
            "origin": "https://legends.saharalabs.ai",
            "priority": "u=1, i"

        }

        payload = {
            "taskID": "1004"
        }
        # 打印请求信息
        #print("请求 URL:", RPC_URL_CLAIM)
       # print("请求头:", headers)
       # print("请求数据:", payload)

        response = requests.post(
            RPC_URL_CLAIM,
            json=payload,
            headers=headers,
            proxies=getProxy(self.proxy)
        )

        # 打印响应信息
       # print("响应状态码:", response.status_code)
        #print("响应内容:", response.text)

        response.raise_for_status()

        return 0

    def getShardsAmount(self):
        headers = {
            "user-agent": self.user_agent,
            "content-type": "application/json",
            "referer": "https://legends.saharalabs.ai/",
            "authorization": "Bearer " + self.token,
            "origin": "https://legends.saharalabs.ai",
            "priority": "u=1, i"
        }


        # 打印请求信息
        #print("请求 URL:", RPC_URL_BALANCE)
        #print("请求头:", headers)


        response = requests.post(
            RPC_URL_SHARDS,
            headers=headers,
            proxies=getProxy(self.proxy)
        )

        # 打印响应信息
        #print("响应状态码:", response.status_code)
        #print("响应内容:", response.text)

        response.raise_for_status()
        data = response.json()


        return data['shardAmount']

    def getSaharaBalance(self):  # 获取账号余额
        balance = self.web3.eth.get_balance(Web3.to_checksum_address(self.address))

        return balance


    def claimSMShards(self, taskID):
        headers = {
            "user-agent": self.user_agent,
            "content-type": "application/json",
            "referer": "https://legends.saharalabs.ai/",
            "authorization": "Bearer " + self.token,
            "origin": "https://legends.saharalabs.ai",
            "priority": "u=1, i"
        }

        payload = {
            "taskID": taskID
        }
        # 打印请求信息
        #print("请求 URL:", RPC_URL_CLAIM)
        #print("请求头:", headers)
        #print("请求数据:", payload)

        response = requests.post(
            RPC_URL_CLAIM,
            json=payload,
            headers=headers,
            proxies=getProxy(self.proxy)
        )

        # 打印响应信息
        #print("响应状态码:", response.status_code)
        #print("领取碎片响应内容:", response.json())

        response.raise_for_status()

        return 0

    def getAllData(self):
        headers = {
            "user-agent": self.user_agent,
            "content-type": "application/json",
            "referer": "https://legends.saharalabs.ai/",
            "authorization": "Bearer " + self.token
        }
        payload = {
            "taskIDs": ["1001", "1002", "1003", "1004", "1103", "1102", "1101", "1112", "1113", "1104", "1110", "1105", "1111", "1106", "1108", "1109", "2001", "2002", "2003", "2004", "2005"],
        }
        # 打印请求信息
        #print("请求 URL:", RPC_URL_DATABATCH)
        #print("请求头:", headers)
        #print("请求数据:", payload)

        response = requests.post(
            RPC_URL_DATABATCH,
            json=payload,
            headers=headers,
            proxies=getProxy(self.proxy)
        )

        # 打印响应信息
        #print("响应状态码:", response.status_code)
        #print("响应内容:", response.text)

        response.raise_for_status()
        data = response.json()

        claimable = [task_id for task_id, info in data.items() if str(info['status']) == '2']
        if claimable == [] :
            print(f"账号{self.address}当前无可领取碎片的任务")
            return []
        else:
            print("可领取的任务ID为:", claimable)
            return claimable













    def walletLogin(self):
        headers = {
            "user-agent": self.user_agent,
            "content-type": "application/json",
            "referer": "https://faucet.saharalabs.ai/",
            "authorization": "Bearer null"
        }

        try:
            challenge = self.getChallenge()

            uuid = getUuid()
            #uuid = "1c68bdf4-1c33-4bb0-9464-7d9e92142f8"

            message = f'Sign in to Sahara!\nChallenge:{challenge}'
            signature = self.sign_message(message)

            if not signature:
                print("获取签名失败")
                return None

            payload = {
                "address": self.address,
                "sig": "0x" + signature,
                "walletName": "OKX Wallet",
                "walletUUID": uuid
            }



            # 打印请求信息
            #print("请求 URL:", RPC_URL_LOGIN)
            #print("请求头:", headers)
            #print("请求数据:", payload)
            response = requests.post(
                RPC_URL_LOGIN,
                json=payload,
                headers=headers,
                proxies=getProxy(self.proxy)
            )
            # 打印响应信息
            #print("响应状态码:", response.status_code)
            #print("响应内容:", response.text)
            token = response.json()["accessToken"]
            self.token = token
            return token

        except:
            traceback.print_exc()
            return 0

    def flushAll(self):
        headers = {
            "user-agent": self.user_agent,
            "content-type": "application/json",
            "referer": "https://legends.saharalabs.ai/",
            "authorization": "Bearer " + self.token
        }
        # 打印请求信息
        #print("请求 URL:", RPC_URL_FALL)
        #print("请求头:", headers)
        response = requests.post(
            RPC_URL_FALL,
            headers=headers,
            proxies=getProxy(self.proxy)
        )
        # 打印响应信息
        #print("响应状态码:", response.status_code)
        #print("响应内容:", response.text)
        response.raise_for_status()
        return response.json()

    def flushAll2(self):
        task_ids = ["1001","1002","1003","1004","1103","1102","1101","1112","1113","1104","1110","1105","1111","1106","1108","1109"]
        for task_id in  task_ids:
            try:
                self.makeFlush(taskID=task_id)
            except:
                pass

        return

if __name__ == '__main__':
    priv_key = "0x05c383559c95351b0b8f050d31aecaa1181de5a24b7b1fca3e202fd79aab30b6"
    bot = Bot(priv_key=priv_key,user_agent=UA.new())
    token = bot.walletLogin()
    dara = bot.flushAll()

    #trans = bot.makeTransaction()
    print(dara)
    #tx = bot.makeFlush()
    #shards = bot.claimShards()
    #go = bot.flushAll()
    datas = bot.getAllData()
    print(datas)
    #for data in datas:
     #   do = bot.claimSMShards(data)
    #bot.getShardsAmount()








