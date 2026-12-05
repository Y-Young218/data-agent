import argparse
import asyncio
from pathlib import Path
from sys import argv

from app.clients.embedding_client_manager import embedding_client_manager
from app.clients.es_client_manager import es_client_manager
from app.clients.mysql_client_manager import dw_mysql_client_manager, meta_mysql_client_manager
from app.clients.qdrant_client_manager import qdrant_client_manager
from app.core.log import logger
from app.repositories.es.value_es_repository import ValueESRepository
from app.repositories.mysql.dw_mysql_repository import DWMySQLRepository
from app.repositories.mysql.meta_mysql_repository import MetaMySQLRepository
from app.repositories.qdrant.column_qdrant_repository import ColumnQdrantRepository
from app.repositories.qdrant.metric_qdrant_repository import MetricQdrantRepository
from app.services.meta_knowledge_service import MetaKnowledgeService


async def build():
    # 1.获取动态通过脚本参数传入：配置文件路径
    # 通过argv方式获取脚本参数，列表中通过索引获取每个参数值
    # logger.info("脚本执行,获取参数:{}", argv)
    # logger.info("脚本执行,获取参数:{}", argv[0])
    # logger.info("脚本执行,获取参数:{}", argv[1])

    # 通过argparse获取参数
    parser = argparse.ArgumentParser(
        description='Build meta knowledge graph',
        usage='python -m app.scripts.build_meta_knowledge -c yaml文件路径',
        epilog="__________说明信息结束___________"
    )
    # 设置短选项参数-c 或 长选项参数--conf
    parser.add_argument("-c", "--conf")
    args = parser.parse_args()
    meta_config_path = Path(args.conf)
    # logger.info("脚本执行,获取参数:{},内容:{}", meta_config_path, meta_config_path.read_text(encoding="utf-8"))

    # 2.调用业务层
    # 2.1 执行各个客户端的初始化操作
    dw_mysql_client_manager.init()
    meta_mysql_client_manager.init()
    embedding_client_manager.init()
    qdrant_client_manager.init()
    es_client_manager.init()
    # 2.2 创建各个持久层对象
    async with (dw_mysql_client_manager.session_factory() as dw_session,
                meta_mysql_client_manager.session_factory() as meta_session):
        # 2.3 创建业务层对象，通过构造注入各个持久层对象
        meta_knowledge_service = MetaKnowledgeService(
            meta_mysql_repository=MetaMySQLRepository(meta_session),
            dw_mysql_repository=DWMySQLRepository(dw_session),
            embedding_client=embedding_client_manager.client,
            column_qdrant_repository=ColumnQdrantRepository(qdrant_client_manager.client),
            value_es_repository=ValueESRepository(es_client_manager.client),
            metric_qdrant_repository=MetricQdrantRepository(qdrant_client_manager.client),
        )
        # 2.4 调用核心业务方法
        await meta_knowledge_service.build(meta_config_path)

        # 3 提交事务，关闭各个客户端
        await meta_session.commit()

        await dw_mysql_client_manager.close()
        await meta_mysql_client_manager.close()
        await qdrant_client_manager.close()
        await es_client_manager.close()


if __name__ == '__main__':
    async def main():
        await build()


    asyncio.run(main())
