# 02_clean_postgis.py
# 空间数据自动化拓扑清洗脚本 (调用 PostGIS 函数)

from config import get_db_engine
from sqlalchemy import text

engine = get_db_engine()

def run_sql(sql_query, description=""):
    """执行 SQL 语句的通用函数"""
    print(f"正在执行: {description} ...")
    try:
        with engine.connect() as conn:
            conn.execute(text(sql_query))
            conn.commit()
        print("✅ 执行成功！")
    except Exception as e:
        print(f"❌ 执行失败: {e}")

if __name__ == "__main__":
    print("=== 开始自动化数据清洗 ===")

    # 1. 修复无效几何 (OSM 常见问题：自相交、破损面)
    run_sql("UPDATE ns_building SET geom = ST_MakeValid(geom);", "修复建筑无效几何")
    run_sql("UPDATE ns_green SET geom = ST_MakeValid(geom);", "修复绿地无效几何")
    run_sql("UPDATE ns_road SET geom = ST_MakeValid(geom);", "修复道路无效几何")

    # 2. 路网节点捕捉 (0.5m 容差)
    run_sql("UPDATE ns_road SET geom = ST_Snap(geom, geom, 0.5);", "路网悬挂节点自动吸附")

    # 3. 去重：删除完全重复的要素 (解决 OSM 重复采集问题)
    # 使用多行字符串 """ 避免代码过长报错
    sql_dedup_building = """
        DELETE FROM ns_building a USING ns_building b 
        WHERE a.fid < b.fid AND ST_Equals(a.geom, b.geom);
    """
    run_sql(sql_dedup_building, "清理重复的建筑要素")

    sql_dedup_green = """
        DELETE FROM ns_green a USING ns_green b 
        WHERE a.fid < b.fid AND ST_Equals(a.geom, b.geom);
    """
    run_sql(sql_dedup_green, "清理重复的绿地要素")

    sql_dedup_road = """
        DELETE FROM ns_road a USING ns_road b 
        WHERE a.fid < b.fid AND ST_Equals(a.geom, b.geom);
    """
    run_sql(sql_dedup_road, "清理重复的道路要素")

    # 4. 建立 GIST 空间索引 (大幅提升后续空间查询和 QGIS 加载速度)
    run_sql("CREATE INDEX IF NOT EXISTS idx_ns_building_geom ON ns_building USING GIST(geom);", "建立建筑空间索引")
    run_sql("CREATE INDEX IF NOT EXISTS idx_ns_green_geom ON ns_green USING GIST(geom);", "建立绿地空间索引")
    run_sql("CREATE INDEX IF NOT EXISTS idx_ns_road_geom ON ns_road USING GIST(geom);", "建立道路空间索引")

    # 5. 质检统计输出 (供报告使用)
    print("\n=== 清洗后质检统计 ===")
    with engine.connect() as conn:
        res = conn.execute(text("SELECT COUNT(*) FROM ns_building WHERE NOT ST_IsValid(geom);")).fetchone()
        print(f"清洗后剩余无效建筑几何数量: {res[0]}")
        res = conn.execute(text("SELECT COUNT(*) FROM ns_green WHERE NOT ST_IsValid(geom);")).fetchone()
        print(f"清洗后剩余无效绿地几何数量: {res[0]}")

    print(" 数据清洗全部完成！")
