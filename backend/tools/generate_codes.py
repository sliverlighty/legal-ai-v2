import json
import random
import string
import os

# 配置
FILE_PATH = "../invites.json"  # 数据库位置
COUNT = 10                     # 生成几个码
LIMIT_PER_CODE = 3             # 每个码能用几次

def generate_random_code(length=8):
    """生成类似 'LegalOutlaw-X7Y8' 的随机码"""
    chars = string.ascii_uppercase + string.digits
    suffix = ''.join(random.choice(chars) for _ in range(4))
    return f"LegalOutlaw-{suffix}"

def main():
    # 1. 读取现有数据
    if os.path.exists(FILE_PATH):
        with open(FILE_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        data = {}

    new_codes = []
    print(f"🚀 正在生成 {COUNT} 个新的邀请码...")

    # 2. 生成新码
    for _ in range(COUNT):
        code = generate_random_code()
        while code in data:  # 防止重复
            code = generate_random_code()
            
        data[code] = {
            "limit": LIMIT_PER_CODE,
            "used": 0,
            "note": "批量生成"
        }
        new_codes.append(code)

    # 3. 保存
    with open(FILE_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    # 4. 打印给管理员（你）看
    print("\n✅ 生成成功！请复制以下邀请码发送给用户：")
    print("="*40)
    for c in new_codes:
        print(f"{c}  (可用 {LIMIT_PER_CODE} 次)")
    print("="*40)

if __name__ == "__main__":
    main()