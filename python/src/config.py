# config.py
# 数据库连接配置模块（统一管理，保证工程化规范）

from sqlalchemy import create_engine

# 配置你的 PostGIS 数据库信息（请根据实际情况修改密码）
DB_CONFIG = {
    "host": "localhost",
    "port": "5432",
    "database": "gis_research",
    "user": "postgres",
    "password": "你的数据库密码"
}


def get_db_engine():
    """
    创建并返回 SQLAlchemy 引擎对象。
    用于 GeoPandas 的 to_postgis 以及 pd.read_sql 等功能。
    """
    conn_str = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    engine = create_engine(conn_str)
    return engine
