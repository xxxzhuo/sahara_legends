from base64 import b64encode,b64decode


class Base64Encrypt:
    def __init__(self):
        pass

    def encrypt(self, content):
        if len(content) != 128:
            print("加密出现错误！")
            return False
        message = content
        if isinstance(content, str):
            message = content.encode('unicode_escape')
        encod = b64encode(message)
        #print(encod)
        return encod

    def decrypt(self, content):
        decod = b64decode(content).decode('unicode_escape')
        return decod



if __name__ == '__main__':
    ss = 'hello world'
    b64 = Base64Encrypt()
    content = b64.encrypt('')
    print(len(content))
    print(content)
    print(b64.decrypt(content))