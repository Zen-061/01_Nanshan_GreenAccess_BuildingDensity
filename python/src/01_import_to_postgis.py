# 01_import_to_postgis.py
# 数据自动化入库脚本

import geopandas as gpd
from config import get_db_engine
import os

# 获取数据库连接引擎
engine = get_db_engine()


def import_to_postgis(file_path, table_name):
    """
    读取本地 GeoPackage/Shapefile，并自动化导入 PostGIS
    """
    print(f"正在读取数据: {file_path}")
    if not os.path.exists(file_path):
        print(f"⚠️ 文件不存在，跳过: {file_path}")
        return

    gdf = gpd.read_file(file_path)

    # 强制确保坐标系为 EPSG:4547
    if gdf.crs is None or gdf.crs.to_epsg() != 4547:
        print(f"⚠️ {table_name} 坐标系不是 EPSG:4547，正在重新投影...")
        gdf = gdf.to_crs(epsg=4547)

    print(f"正在导入至 PostGIS 表: {table_name} ...")
    # 使用 geopandas 的 to_postgis 方法直接入库
    gdf.to_postgis(name=table_name, con=engine, if_exists='replace', index=False)
    print(f"✅ {table_name} 导入成功！\n")


if __name__ == "__main__":
    # 假设你的数据放在项目的 data/02_processed/ 目录下
    base_path = "../../data/02_processed/"

    import_to_postgis(os.path.join(base_path, "ns_green_epsg4547.gpkg"), "ns_green")
    import_to_postgis(os.path.join(base_path, "ns_building_epsg4547.gpkg"), "ns_building")
    import_to_postgis(os.path.join(base_path, "ns_road_epsg4547.gpkg"), "ns_road")
