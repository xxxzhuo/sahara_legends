# This is a sample Python script.
import json
# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.
import time
import traceback
import warnings
from eth_keys import keys
from eth_utils import decode_hex
warnings.filterwarnings("ignore")


from apscheduler.schedulers.background import BackgroundScheduler
from flask import Flask, request, jsonify, send_from_directory, render_template

import Constants
from database.AccountService import AccountService
from database.DbHelper import DbHelper, UserAccount
from encrypt.key_coder import KeyCoder
from task.TaskManager import TaskManager
from flask_cors import CORS

app = Flask(__name__, static_folder='templates', template_folder="templates", static_url_path="/")
#app = Flask(__name__)

CORS(app)


def getPubKeyByPrivKey(privKey): # 通过私钥得到钱包地址
    try:
        priv_key_bytes = decode_hex(privKey)
        privKey = keys.PrivateKey(priv_key_bytes)
        address = privKey.public_key.to_checksum_address()
        return address
    except:
        traceback.print_exc()
        return ""


@app.route("/")
def index():
    return render_template("index.html")

#@app.route("/info", methods=["GET"])
@app.route("/api/info", methods=["GET"])
def info():
    params = request.args
    pageSize = int(params["pageSize"])
    pageCount = int(params["pageCount"])
    startOffset = (pageCount - 1) * pageSize
    endOffset = pageCount * pageSize
    datas = list(taskManager.memHandler.data_pool.values())
    res = []
    for i in range(len(datas)):
        if i < startOffset:
            continue
        if i >= endOffset:
            continue
        tmp = datas[i]
        # print(tmp)
        data2Add = {"address": tmp.address, "ethBalance": tmp.ethBalance, "BPBalance": tmp.BPBalance, "lastCheckinTime": tmp.lastCheckinTime,
                    "lastSendTxTime": tmp.lastSendTxTime,
                    "nextCheckinTime": tmp.nextCheckinTime, "lastCommentTime": tmp.lastCommentTime,"nextCommentTime": tmp.nextCommentTime,"lastRefreshTime": tmp.lastRefreshTime,
                    "memo": tmp.memo
                    }
        res.append(data2Add)
    return {"data": res, "count": len(datas)}


@app.route("/api/addAccounts", methods=["POST"])
#@app.route("/addAccounts", methods=["POST"])
def addAccounts():
    # 确保请求中有JSON数据
    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    # 解析JSON数据
    datas = request.get_json()
    for data in datas:
        try:
            privateKey = data['privateKey'].strip()
            memo = data['memo']
            #print(privateKey)
            key = KeyCoder().decrypt(privateKey)
            if not key:
                continue
            address = getPubKeyByPrivKey(key)
            if taskManager.memHandler.data_pool.get(address, None):
                taskManager.memHandler.data_pool[address].memo = memo
            else:
                account = UserAccount()
                account.address = address
                account.priv_key = privateKey
                account.memo = memo
                taskManager.memHandler.data_pool[address] = account
        except:
            traceback.print_exc()
    print(f"存数据库!")
    taskManager.memHandler.save2Db()
    taskManager.memHandler.data_pool = {}
    taskManager.memHandler.load()

    DbHelper.getInstance().getSession().close()

    # 返回响应
    return jsonify({"msg": "Data received"}), 200



if __name__ == '__main__': # 高级138经验
    taskManager = TaskManager()
    scheduler = BackgroundScheduler()
    scheduler.add_job(taskManager.execSave2Db, 'interval', seconds=90)  # 90秒存储一次数据
    scheduler.add_job(taskManager.execRefreshData, 'interval', seconds=30) # 刷新数据

    scheduler.add_job(taskManager.execCheckin, 'interval', seconds=30)  # 执行合约创建任务
    scheduler.add_job(taskManager.execOnChainConfirmTask, 'interval', seconds=30)  # 执行合约创建任务
    scheduler.add_job(taskManager.exeComment, 'interval', seconds=60)  # 准备需要评论的账号



    DbHelper.getInstance()
    scheduler.start() # 定义周期任务
    app.run(debug=True, threaded=True, use_reloader=False, host="0.0.0.0", port=80)