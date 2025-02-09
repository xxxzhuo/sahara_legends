import time
from datetime import datetime
import decimal
import math
import random

import traceback

import requests
from eth_account.messages import encode_defunct
from web3 import Web3

from eth_keys import keys
from eth_utils import decode_hex
from eth_abi import encode
from eth_abi.packed import encode_packed
from uniswap_universal_router_decoder import RouterCodec, FunctionRecipient

import json
def generate_random_words(max_length=180):
    # 定义元音和辅音
    vowels = 'aeiou'
    consonants = 'bcdfghjklmnpqrstvwxyz'

    # 用于存储生成的单词
    words = []
    current_length = 0

    # 生成单词直到接近但不超过最大长度
    while current_length < max_length - 10:  # 留一些余地防止超出
        # 随机决定这个单词的长度(3-8个字符)
        word_length = random.randint(3, 8)

        # 生成单个单词
        word = ''
        start_with_consonant = random.choice([True, False])

        for i in range(word_length):
            if (i + start_with_consonant) % 2 == 0:
                word += random.choice(consonants)
            else:
                word += random.choice(vowels)

        # 如果加上这个单词和空格后会超出最大长度，就停止
        if current_length + len(word) + 1 > max_length:
            break

        words.append(word)
        current_length += len(word) + 1  # +1 是为了计入空格

    # 返回生成的单词字符串和统计信息
    result = ' '.join(words)
    return result
# walletLogin https://slogain.gg/srv/api/user/walletLogin
# newPost https://slogain.gg/srv/api/post/newPost

RPC_URL_LOGIN = "https://slogain.gg/srv/api/user/walletLogin"
RPC_URL_POST = "https://slogain.gg/srv/api/post/newPost"
RPC_URL_PROFILE= "https://slogain.gg/srv/api/user/getMyProfile"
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
    "https://node.botanixlabs.dev"
]



class Bot:
    def __init__(self, priv_key, user_agent, proxy=STABLE_PROXY):
        self.priv_key = priv_key
        self.address = getPubKeyByPrivKey(self.priv_key)
        self.rpc_url = random.choice(RPC_URL_LIST)
        self.web3 = Web3(Web3.HTTPProvider(self.rpc_url))
        self.contract_checkin = self.web3.eth.contract(address=Web3.to_checksum_address("0xA63c3D326a9cc14d2a681d178a2D7406f6Df5113"), abi=getAbi("abi/abi_checkin.json"))
        self.token = None
        self.proxy = proxy
        self.user_agent = None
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
    def walletLogin(self, user_agent):
        headers = {
            "user-agent": user_agent,
            "content-type": "application/json",
            "referer": "https://botanix.slogain.gg/",

        }

        try:
            timestamp = int(time.time())
            message = f"The signature is not used to initiate any transaction, only to validate the address and generate the access token to the server side.{timestamp}"
            signature = self.sign_message(message)

            if not signature:
                print("获取签名失败")
                return None

            payload = {
                "sign": "0x"+signature,
                "address": self.address,
                "slat": timestamp,
                "chainId": 3636
            }

            # 打印请求信息
           #print("请求 URL:", RPC_URL_LOGIN)
            #print("请求头:", headers)
           # print("请求数据:", payload)

            response = requests.post(
                RPC_URL_LOGIN,
                json=payload,
                headers=headers,
                timeout=15, proxies=getProxy(self.proxy)
            )

            # 打印响应信息
            #print("响应状态码:", response.status_code)
            #print("响应内容:", response.text)

            response.raise_for_status()
            token = response.json()["data"]["token"]
            self.token = token
            return token

        except :
            return 0

    def getMyProfile(self, user_agent):  #获取BP余额
        headers = {
            "user-agent": user_agent,
            "content-type": "application/json",
            "referer": "https://botanix.slogain.gg/",
            "Authorization": self.token
        }

        response = requests.get(
            RPC_URL_PROFILE,
            headers=headers,
            timeout=15, proxies=getProxy(self.proxy)
        )

        # 打印响应信息
        # print("响应状态码:", response.status_code)
        # print("响应内容:", response.text)

        #balance = response.json().get('data', {}).get('balance')
        balance = response.json()['data']['balance']
        return balance


    def newPost(self, user_agent):

        token = self.walletLogin(user_agent=user_agent)
        headers = {
            "user-agent": user_agent,
            "content-type": "application/json",
            "referer": "https://botanix.slogain.gg/",
            "Authorization": token
        }
        slogain = generate_random_words()

        payload = {
            "postContent": slogain
        }

        # 打印请求信息
        # print("请求 URL:", RPC_URL_POST)
        # print("请求头:", headers)
        # print("请求数据:", payload)

        response = requests.post(
            RPC_URL_POST,
            json=payload,
            headers=headers,
            timeout=15, proxies=getProxy(self.proxy)
        )

        # 打印响应信息
        # print("响应状态码:", response.status_code)
        #print("响应内容:", response.text)

        response.raise_for_status()

        return response.json()

    def getETHBalance(self): # 获取账号ETH余额
        balance = self.web3.eth.get_balance(Web3.to_checksum_address(self.address))
        return balance


    def checkin(self):
        chain_gas_price = self.web3.eth.gas_price
        value = random.randint(Web3.to_wei(1, "gwei"), Web3.to_wei(20, "gwei"))
        nonce = self.web3.eth.get_transaction_count(self.address)
        txn = self.contract_checkin.functions.depositBTC(value).build_transaction({
            'chainId': self.web3.eth.chain_id,
            'from': self.address,
            'gas': random.randint(400000, 600000),
            'gasPrice': chain_gas_price,
            'nonce': nonce,
            'value': value
        })
        signed_txn = self.web3.eth.account.sign_transaction(txn, private_key=self.priv_key)
        tx_hash = self.web3.eth.send_raw_transaction(signed_txn.raw_transaction)
        return tx_hash.hex()

    def getTxReceipt(self, tx_hash):
        try:
            receipt = self.web3.eth.get_transaction_receipt(tx_hash)
            return receipt
        except:
            #traceback.print_exc()
            return None




if __name__ == '__main__':
    priv_key = "0000000000000000000000000000000000000000000000000000000000000012"
    bot = Bot(priv_key=priv_key)
    print(bot.address)
    #bot.createProxyWithNonce()
    #bot.shipPackage()
    #bot.createProxyWithNonce(2)
    print(bot.web3.eth.gas_price / 10 ** 9)





