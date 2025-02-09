import openpyxl

class ExcelHelper:

    @staticmethod
    def readExel(filename):
        inwb = openpyxl.load_workbook(filename)  # 读文件
        sheetnames = inwb.get_sheet_names()  # 获取读文件中所有的sheet，通过名字的方式
        ws = inwb.get_sheet_by_name(sheetnames[0])  # 获取第一个sheet内容

        # 获取sheet的最大行数和列数
        rows = ws.max_row
        cols = ws.max_column
        #print(f"行数为: {rows}, 列数为: {cols}")
        result = []
        for r in range(1,rows + 1):
            if r == 1:
                continue
            tmp = []
            for c in range(1,cols + 1):
                tmp.append(ws.cell(r,c).value)
                #print(ws.cell(r,c).value)
            result.append(tmp)
        return result

    @staticmethod
    def writeExcel(datas, filename="keys.xlsx"):
        outwb = openpyxl.Workbook()  # 打开一个将写的文件
        outws = outwb.create_sheet(index=0)  # 在将写的文件创建sheet
        for row in range(len(datas)):
            for col in range(len(datas[row])):
                outws.cell(row + 1, col + 1).value = datas[row][col]  # 写文件
        saveExcel = filename
        outwb.save(saveExcel)  # 一定要记得保存