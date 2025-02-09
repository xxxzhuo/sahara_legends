import random
import re
import codecs


from encrypt.rsa_encrypt import *
from encrypt.base64_encrypt import *

KEY_RAND_ARR = [85, 81, 12, 71, 34, 67, 33, 56, 55, 28, 87, 16, 95, 62, 54, 74, 70, 80, 9, 94, 82, 7, 88, 63, 68, 32, 92, 24, 20, 84, 25, 43, 26, 15, 77, 83, 21, 37, 89, 38, 5, 29, 36, 49, 57, 98, 59, 39, 3, 1, 19, 31, 40, 30, 75, 35, 2, 45, 99, 10, 0, 66, 22, 69, 96, 72, 47, 50, 17, 79, 6, 64, 93, 23, 27, 41, 76, 13, 14, 46, 90, 58, 61, 51, 73, 52, 91, 78, 53, 18, 86, 42, 97, 8, 4, 65, 11, 60, 44, 48]

SHOW_RES_RAND_ARR = [107, 219, 247, 202, 276, 109, 220, 294, 169, 145, 212, 174, 184, 242, 214, 23, 234, 158, 95, 233, 108, 194, 34, 232, 170, 277, 250, 236, 10, 8, 81, 21, 51, 172, 253, 71, 62, 32, 112, 238, 217, 29, 130, 290, 181, 271, 240, 7, 182, 165, 195, 19, 235, 274, 120, 295, 254, 63, 227, 245, 47, 139, 18, 22, 289, 66, 297, 39, 146, 45, 100, 270, 31, 216, 167, 3, 275, 68, 30, 205, 127, 103, 137, 239, 52, 261, 260, 207, 241, 251, 190, 90, 49, 177, 9, 57, 28, 299, 122, 142, 175, 131, 298, 38, 86, 15, 13, 178, 188, 203, 75, 273, 96, 79, 196, 180, 224, 211, 24, 6, 197, 151, 153, 185, 46, 161, 129, 136, 285, 187, 99, 143, 70, 162, 166, 41, 40, 225, 179, 171, 88, 228, 111, 26, 267, 78, 264, 101, 157, 89, 288, 20, 85, 72, 218, 296, 44, 266, 243, 102, 156, 252, 279, 69, 204, 65, 140, 269, 208, 133, 183, 176, 2, 189, 199, 226, 155, 248, 148, 11, 284, 0, 14, 229, 283, 135, 281, 164, 83, 115, 4, 259, 116, 76, 50, 198, 262, 54, 80, 117, 141, 257, 91, 265, 293, 152, 119, 287, 27, 67, 154, 286, 126, 255, 230, 125, 144, 59, 105, 128, 231, 106, 104, 173, 132, 84, 36, 43, 222, 200, 147, 246, 37, 113, 258, 186, 61, 280, 5, 25, 98, 77, 56, 244, 209, 87, 73, 192, 124, 93, 64, 291, 263, 138, 278, 163, 58, 206, 213, 268, 82, 168, 292, 12, 1, 110, 223, 114, 74, 237, 282, 160, 97, 215, 42, 201, 191, 17, 16, 94, 60, 159, 55, 118, 249, 149, 134, 123, 53, 193, 150, 256, 221, 33, 210, 92, 35, 121, 48, 272]

CHAR_ARR = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z',  'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'L', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']

# def preventZhuanYi(sourceBytes): # TODO 防止bytes转义
#     original = codecs.escape_decode(sourceBytes, "hex-escape")
#     return original[0]



class KeyCoder:
    def __init__(self):
        self.rsa_encrypt = RsaEncrypt()
        self.b64_encrypt = Base64Encrypt()

    def func_encrypt(self, content):
        try:
            if len(content) != 64:
                print("长度不符合规范，不能加密")
                return False
            # STEP1 进行元数据加盐
            step1Res = ""
            for num in KEY_RAND_ARR:
                if num < len(content):
                    step1Res += content[num]
                else:
                    step1Res += content[(num + 10) % len(content)]
            #print("encode step1:")
            #print(step1Res)

            # STEP2 进行RSA加密
            step2Res = self.rsa_encrypt.encrypt(step1Res)
            #print("encode step2:")
            #print(step2Res)

            # STEP3 进行B64加密
            step3Res = self.b64_encrypt.encrypt(step2Res)
            #print("encode step3:")
            #print(step3Res)
            #print("step3ResLen")
            #print(len(step3Res))

            # STEP4 展示结果加盐
            step4Res = ""
            step4Prefix = ""
            contentArr = []
            for num in SHOW_RES_RAND_ARR:
                prefix = ""
                tmp_content = ""
                if num < len(step3Res):
                    tmp_content = str(step3Res[num])
                else:
                    tmp_content = str(step3Res[(num + 7) % len(step3Res)])
                if int(tmp_content) >= 100:
                    prefix = CHAR_ARR[random.randint(1, 8) * 11 % len(CHAR_ARR)]
                elif int(tmp_content) < 100 and int(tmp_content) >= 10:
                    prefix = CHAR_ARR[random.randint(1, 8) * 10 % len(CHAR_ARR)]
                else:
                    prefix = CHAR_ARR[random.randint(1, 8) * 9 % len(CHAR_ARR)]
                step4Res += tmp_content
                step4Prefix += prefix
                contentArr.append(tmp_content)
            res = step4Prefix + step4Res
            #print("encode step4:")
            #print(res)
            #print("contentArr = ")
            #print(contentArr)
            return res
        except:
            #print("加密出错！")
            return False


    def func_decrypt(self, content):
        try:
            # STEP1 去结果的盐, 得到第三步的结果
            str_content = ''.join(re.findall(r'[A-Za-z]', content))
            num_content = re.sub('\D','',content)
            #print(num_content)
            index_arr = []
            for char in str_content:
                index_arr.append(CHAR_ARR.index(char))
            prefix_len_arr = []
            for index in index_arr:
                prefix_len_arr.append(self.getPrefixVal(index))
            #print(prefix_len_arr)
            readIndex = 0
            contentArr = []
            for prefix_len in prefix_len_arr:
                contentArr.append(num_content[readIndex:readIndex + prefix_len])
                readIndex = readIndex + prefix_len
            #print("decrypt ContentArr")
            #print(contentArr)
            step3Content_Arr = [0 for x in range(0, 172)]
            readIndex = 0
            for num in SHOW_RES_RAND_ARR:
                if num < 172:
                    step3Content_Arr[num] = contentArr[readIndex]
                readIndex = readIndex + 1
            #print(step3Content_Arr)
            step3Res = ""
            for char in step3Content_Arr:
                step3Res += chr(int(char))
            step3Res = step3Res.encode('unicode_escape')

            #print(step3Res)
            # STEP2 解密STEP3的结果得到STEP2的结果
            step2Res = codecs.escape_decode(self.b64_encrypt.decrypt(step3Res).encode('unicode_escape'),  "hex-escape")[0]
            #print(step2Res)

            # STEP3 解密STEP2的结果得到STEP1的结果
            step1Res = self.rsa_encrypt.decrypt(step2Res)
            #print(step1Res)

            # STEP4 将STEP3得到的结果进行去盐，得到最终的结果
            resArr = ["" for x in range(0, 64)]
            readIndex = 0
            for num in KEY_RAND_ARR:
                if num < 64:
                    resArr[num] = step1Res[readIndex]
                    #step1Res += content[num]
                readIndex = readIndex + 1

            res = ""
            for char in resArr:
                res += char
            return res
        except:
            #traceback.print_exc()
            #print("解密出错！")
            return False

    def encrypt(self, content):
        encryptCount = 0
        while encryptCount < 10:
            res = self.func_encrypt(content=content)
            if self.func_decrypt(content=res) == content:
                return res
            encryptCount = encryptCount + 1
        print("加密出错！")
        return False

    def decrypt(self, content):
        decryptCount = 0
        while decryptCount < 10:
            res = self.func_decrypt(content=content)
            if len(res) == 64:
                return res
            decryptCount = decryptCount + 1
        print("解密出错！")
        return False

    def getPrefixVal(self, num): # 获取前缀标识的长度
        baselen = len(CHAR_ARR)
        if num % 11 == 0 or (num + baselen) % 11 == 0:
            return 3
        if num % 10 == 0 or (num + baselen) % 10 == 0:
            return 2
        if num % 9 == 0 or (num + baselen) % 9 == 0:
            return 1
        return 0

if __name__ == '__main__':
    while True:
        import os, codecs
        digits = 32
        hex = codecs.encode(os.urandom(digits), 'hex').decode()
        print(hex)
        keyCoder = KeyCoder()
        sourceKey = codecs.encode(os.urandom(digits), 'hex').decode()
        encode_res = keyCoder.encrypt(sourceKey)
        decode_res = keyCoder.decrypt(encode_res)
        print("加密结果如下: \n" + encode_res)
        print("两者相等吗？" + str(sourceKey == decode_res))

    #
    # # sourceStr = "107  219    89  66  297  39"
    # # arrs = sourceStr.split("  ")
    # # print(len(arrs))
    # # res = []
    # # for num in arrs:
    # #     res.append(int(num.strip()))
    # # print(res)
