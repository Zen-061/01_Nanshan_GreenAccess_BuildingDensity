-- ===========================================================
-- 项目：南山绿地可达性分析 数据自动化清洗脚本
-- 坐标系：EPSG:4547 (CGCS2000 3度带，单位：米)
-- ===========================================================

-- 【1】修复无效几何（自相交、非法环、破损面，最核心）
UPDATE ns_building SET geom = ST_MakeValid(geom);
UPDATE ns_green SET geom = ST_MakeValid(geom);
UPDATE ns_road SET geom = ST_MakeValid(geom);

-- 【2】建立空间索引，大幅加速后续空间查询、网络分析
CREATE INDEX IF NOT EXISTS idx_ns_building_geom ON ns_building USING GIST(geom);
CREATE INDEX IF NOT EXISTS idx_ns_green_geom ON ns_green USING GIST(geom);
CREATE INDEX IF NOT EXISTS idx_ns_road_geom ON ns_road USING GIST(geom);

-- 【3】路网处理：节点捕捉，0.5m 以内的间隙自动吸附
UPDATE ns_road SET geom = ST_Snap(geom, geom, 0.5);

-- 【4】去重：删除完全重复的要素（解决 OSM 重复采集问题）
DELETE FROM ns_building a USING ns_building b WHERE a.fid < b.fid AND ST_Equals(a.geom, b.geom);
DELETE FROM ns_green a USING ns_green b WHERE a.fid < b.fid AND ST_Equals(a.geom, b.geom);
DELETE FROM ns_road a USING ns_road b WHERE a.fid < b.fid AND ST_Equals(a.geom, b.geom);

-- ===========================================================
-- 【5】清洗后质检统计（用于导出报告表格）
-- ===========================================================
SELECT COUNT(*) AS invalid_build FROM ns_building WHERE NOT ST_IsValid(geom);
SELECT COUNT(*) AS invalid_green FROM ns_green WHERE NOT ST_IsValid(geom);
SELECT COUNT(*) AS invalid_road FROM ns_road WHERE NOT ST_IsValid(geom);