import rsa
import traceback

pub = b'-----BEGIN RSA PUBLIC KEY-----\nMIGJAoGBAKV1kCSKwJMc5FUt/++F5yb677tm9fiNaE6dExLf+TayfDZJVwz2xFVl\ndpNH2eAQoIohMMmFq1J+GA4mtKjzH1Ec9e4+CfUIYlq0lOEE824DipaUl6JgwkLH\nQ940bHr0a2UlG7Oa3ETic7dpptHRdsM5eWXy0tydy+wHNIst+eSxAgMBAAE=\n-----END RSA PUBLIC KEY-----\n'
priv = b'-----BEGIN RSA PRIVATE KEY-----\nMIICXwIBAAKBgQCldZAkisCTHORVLf/vhecm+u+7ZvX4jWhOnRMS3/k2snw2SVcM\n9sRVZXaTR9ngEKCKITDJhatSfhgOJrSo8x9RHPXuPgn1CGJatJThBPNuA4qWlJei\nYMJCx0PeNGx69GtlJRuzmtxE4nO3aabR0XbDOXll8tLcncvsBzSLLfnksQIDAQAB\nAoGASR86k5uqXZmAI1DP8efobuapOdXX0H+V4GA0hLvs5Epe8JLa4MTRobfUfmRb\nmlVezYy7heQIAc3uDZr3IBsk1CowQFQaiyYs4OCFJYe2Q3/UqGFX1Ncs23gcK7Gp\nYbxyQjTyc7L5d8o6SR/PnpjkISBrFxf2Qw+S/qq+KL1l7V0CRQCw9JBK32u6/OG+\nVuvnH8+SLAH4klIEWlq7UxnqrEeVGtrvRsZyNotlr9KBj+PELRMuu/qVQiAzPSA1\nPaq9h9/Z4f8PMwI9AO9eYdeLwsATL7UR3OB/uAohaE/IKjEHXeIpT+Y+pM5vlOJe\nyHsdJA0WmDJUqGyfEuIDIhkVRgnyZiDMiwJEJRf/L1LKWHYuNCIwbVCjyHZlK2Aw\nxSzTnDT9V84paz4n6sShUMvSSMykifhJvJPeU4ugKa2k5ljH6aE1q2lSKXBQcTUC\nPF8b6VRzu9YFyZbwmgq5tK6Rx5irt9fzTWJnd8/MZD+CJm4rqwz/7yskJyUYbjN6\noU4cYJgG0+Vv4xR1MQJEcg3os8fLRGGHa+yhfod4+NSqIggeGEi3bwQ01dxHDvG3\nbBKt5gD4IxEEzY4J2+GMHWnQ4Pyg5MOxZS5LKVczT8HCviU=\n-----END RSA PRIVATE KEY-----\n'

class RsaEncrypt:
	def __init__(self):
		pass

	def gen_keys(self):
		try:
			# 一、生成公钥及私钥, 并保存
			public_key, private_key = rsa.newkeys(1024)  # 生成公钥和私钥
			# 将生成的公钥和私钥进行转换，以便存储
			pub = public_key.save_pkcs1()
			pri = private_key.save_pkcs1('PEM')  # save_pkcsl()是内置方法，其默认参数是‘PEM’
			with open('pubkey.pem', mode='wb') as f, open('privkey.pem', mode='wb') as f1:
				f.write(pub)  # 打开两个文件，分别存储公钥及私钥
				f1.write(pri)
		except:
			print("生成公私钥错误")
			traceback.print_exc()


	def encrypt(self, content):
		public_key = rsa.PublicKey.load_pkcs1(pub)  # 转换为原始状态
		info = rsa.encrypt(content.encode('unicode_escape'), public_key)  # 使用公钥加密内容，内容必须是二进制
		return info


	def decrypt(self, content):
		private_key = rsa.PrivateKey.load_pkcs1(priv)
		msg = rsa.decrypt(content, private_key)  # 使用私钥解密，获得解密后的内容
		return msg.decode('unicode_escape')


if __name__ == '__main__':
	pass