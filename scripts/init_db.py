# -*- coding: utf-8 -*-
"""
初始化数据库脚本
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from pyquant.data.database import init_database, get_engine
from pyquant.data.models import Base
from sqlalchemy import text


def create_database():
    """创建数据库（如果不存在）"""
    from pyquant.config import get_config

    config = get_config()
    db_name = config.database.name

    # 连接到默认数据库
    from sqlalchemy import create_engine
    engine = create_engine(
        f"postgresql://{config.database.user}:{config.database.password}@"
        f"{config.database.host}:{config.database.port}/postgres"
    )

    with engine.connect() as conn:
        # 检查数据库是否存在
        result = conn.execute(
            text(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'")
        )
        exists = result.fetchone()

        if not exists:
            # 创建数据库
            conn.execute(text("COMMIT"))
            conn.execute(text(f"CREATE DATABASE {db_name}"))
            print(f"数据库 {db_name} 创建成功")
        else:
            print(f"数据库 {db_name} 已存在")

    engine.dispose()


def main():
    """主函数"""
    print("开始初始化数据库...")

    try:
        # 创建数据库
        create_database()

        # 创建表
        init_database()

        print("\n数据库初始化完成!")
        print("\n表结构:")
        engine = get_engine()
        with engine.connect() as conn:
            result = conn.execute(text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public'"
            ))
            for row in result:
                print(f"  - {row[0]}")

    except Exception as e:
        print(f"\n错误: {e}")
        print("\n请确保:")
        print("1. PostgreSQL 已安装并运行")
        print("2. 配置文件 config/config.yaml 中的数据库连接信息正确")
        print("3. 数据库用户有创建数据库的权限")
        sys.exit(1)


if __name__ == "__main__":
    main()