# 03_spatial_clustering.py
# K-Means 空间聚类分析
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
import os


def run_kmeans():
    print("正在读取 CSV 统计数据...")
    # 读取刚才从 QGIS 导出的 CSV 文件
    csv_path = "../../outputs/tables/stat_green_build.csv"

    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"读取失败，请检查路径或文件是否存在: {e}")
        return

    # 确保数据中没有空值 (使用你 CSV 里真实的列名)
    df = df.dropna(subset=['density_clean', 'access_area'])

    # 2. K-Means 聚类 (这里使用你截断后的 density_clean 列)
    print("正在进行 K-Means 聚类...")
    features = df[['density_clean', 'access_area']]
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    df['cluster_type'] = kmeans.fit_predict(features)

    # 3. 生成图表
    print("正在生成聚类散点图...")
    plt.figure(figsize=(10, 6))
    # 绘图时也用 density_clean
    scatter = plt.scatter(df['access_area'], df['density_clean'],
                          c=df['cluster_type'], cmap='viridis', alpha=0.7, edgecolors='w', s=50)

    plt.title("Green Space Supply and Building Density Clustering (K-Means)")
    plt.xlabel("Accessible Area (sqm)")
    plt.ylabel("Building Density (%)")
    plt.colorbar(scatter, label="Cluster Category")
    plt.grid(True, linestyle='--', alpha=0.5)

    # 4. 保存图片
    output_file = "../../outputs/tables/fig03_kmeans_clustering.png"
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f" 聚类完成！图表已保存至: {output_file}")


if __name__ == "__main__":
    run_kmeans()