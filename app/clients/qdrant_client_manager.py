import asyncio
import random
import uuid
from typing import Optional
from qdrant_client import AsyncQdrantClient, models
from qdrant_client.http.models import FieldCondition, MatchValue, Filter

from app.clients.embedding_client_manager import embedding_client_manager
from app.conf.app_config import QdrantConfig, app_config

class QdrantClientManager:
    """Qdrant向量数据库异步客户端管理器：封装客户端的初始化、关闭逻辑"""

    def __init__(self, qdrant_config: QdrantConfig):
        """
        初始化Qdrant客户端管理器
        :param qdrant_config: Qdrant配置对象，包含host/port等连接信息
        """
        # 保存Qdrant连接配置
        self.qdrant_config = qdrant_config
        # 定义异步Qdrant客户端对象，初始为None（init方法中初始化）
        self.client: Optional[AsyncQdrantClient] = None

    def _get_url(self):
        """
        拼接Qdrant服务的连接URL
        :return: 符合Qdrant客户端要求的http连接地址
        """
        return f"http://{self.qdrant_config.host}:{self.qdrant_config.port}"

    def init(self):
        """初始化异步Qdrant客户端（创建客户端实例）"""
        self.client = AsyncQdrantClient(self._get_url())

    async def close(self):
        """异步关闭Qdrant客户端，释放连接资源"""
        await self.client.close()


# 实例化Qdrant客户端管理器（传入全局配置中的Qdrant配置）
qdrant_client_manager = QdrantClientManager(app_config.qdrant)

if __name__ == '__main__':
    # 初始化Qdrant异步客户端
    qdrant_client_manager.init()

    embedding_client_manager.init()
    embedding_client = embedding_client_manager.client

    async def test():
        """测试Qdrant异步客户端核心功能：创建集合、插入向量、相似度检索"""
        # 获取初始化后的Qdrant异步客户端实例
        client = qdrant_client_manager.client
        # 1. 检查集合是否存在，不存在则创建
        # if not await client.collection_exists("my_collection"):
        #     await client.create_collection(
        #         collection_name="my_collection",  # 集合名称（类似数据库表名）
        #         # 向量字段配置：10维向量，使用余弦相似度计算
        #         vectors_config=models.VectorParams(size=app_config.qdrant.embedding_size, distance=models.Distance.COSINE),
        #     )
        # print("创建集合")
        # await qdrant_client_manager.close()
        # 2. 批量插入100个10维随机向量到集合中
        # await client.upsert(
        #     collection_name="my_collection",
        #     # 列表推导式生成100个PointStruct对象（包含ID和随机向量）
        #     points=[
        #         models.PointStruct(
        #             id=uuid.uuid4(),  # 向量唯一标识ID
        #             payload={"category":"水果","keyword":"苹果"},
        #             vector=await embedding_client.aembed_query("苹果")
        #         ),
        #         models.PointStruct(
        #             id=uuid.uuid4(),  # 向量唯一标识ID
        #             payload={"category": "水果", "keyword": "香蕉"},
        #             vector=await embedding_client.aembed_query("香蕉")
        #         ),
        #         models.PointStruct(
        #             id=uuid.uuid4(),  # 向量唯一标识ID
        #             payload={"category": "计算机", "keyword": "工程师"},
        #             vector=await embedding_client.aembed_query("工程师")
        #         )
        #     ],
        # )

        # 3. 向量相似度检索+元数据过滤
        res = await client.query_points(
            collection_name="my_collection",  # 检索的集合名称
            query=await embedding_client.aembed_query("葡萄"),
            score_threshold=0.2, # 相似度得分阈值：只返回得分≥0.5的结果,
            query_filter=Filter(
                must=[
                    FieldCondition(
                        key="category",
                        match=MatchValue(value="水果")
                    )
                ]
            )
        )
        # 打印检索结果中的向量点信息（包含ID、向量、得分等）
        point_result = [point.payload for point in res.points]
        print(point_result)
        await qdrant_client_manager.close()

    # 运行异步测试函数（asyncio.run是执行异步函数的标准方式）
    asyncio.run(test())


