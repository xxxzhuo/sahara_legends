from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import Column, String, Integer, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base


Base = declarative_base()

class DbHelper:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(DbHelper, cls).__new__(cls, *args, **kwargs)
        return cls._instance

    @classmethod
    def getInstance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        self.engine = create_engine("sqlite:///btc.db",
            echo=False,
            max_overflow=0,  # 超过连接池大小外最多创建的连接
            pool_size=100,  # 连接池大小
            pool_timeout=30,  # 池中没有线程最多等待的时间，否则报错
            pool_recycle=-1)  # 多久之后对线程池中的线程进行一次连接的回收（重置)
        Base.metadata.create_all(self.engine) # 创建数据库里的所有表

    def getSession(self):
        Session = sessionmaker(bind=self.engine)
        session = Session()
        return session

class UserAccount(Base): # 账号的实体类
    __tablename__ = 'useraccount'
    address = Column(String(64), primary_key=True) # 钱包地址为key
    priv_key = Column(String(length=3192)) # 用户的密码

    lastClaimTime = Column(Integer, default=0) # 上次领取的时间
    nextClaimTime = Column(Integer, default=0) # 下次领取的时间
    lastSendTxTime = Column(Integer, default=0) # 上次发送交易的时间



    lastRefreshTime = Column(Integer, default=0) # 上次刷新余额的时间
    shards = Column(String, default=0)  # 碎片数量
    SaBalance = Column(String, default=0)  # 碎片数量


    user_agent = Column(String, default=0)

    memo = Column(String(312)) # 备注


