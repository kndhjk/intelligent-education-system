import pymysql
from pymysql import Error
def connect_to_database():
    """创建数据库连接"""
    try:
        connection = pymysql.connect(
            host='localhost',  # 通常是'localhost'或是远程数据库的IP地址
            user='root',
            password='mmmmmm',
            database='test',
            cursorclass=pymysql.cursors.DictCursor  # 使用字典游标获取数据
        )
        return connection
    except Error as e:
        print(f"连接数据库失败: {e}")
        return None

def stuid_exists_in_examinfo(stuid):
    """检查学生ID是否存在于examinfo表中"""
    connection = connect_to_database()
    if connection is None:
        return False
    try:
        with connection.cursor() as cursor:
            query = "SELECT EXISTS(SELECT 1 FROM examinfo WHERE stuid = %s) AS `exists`"
            cursor.execute(query, (stuid,))
            result = cursor.fetchone()
            return result['exists'] == 1
    except Error as e:
        print(f"数据库查询错误: {e}")
        return False
    finally:
        if connection:
            connection.close()

# 使用示例
if __name__ == "__main__":
    # 替换成实际的学生ID进行测试
    test_stuid = '2210512406'
    exists = stuid_exists_in_examinfo(test_stuid)
    if exists:
        print(f"学生ID {test_stuid} 存在于examinfo表中。")
    else:
        print(f"学生ID {test_stuid} 不存在于examinfo表中。")
