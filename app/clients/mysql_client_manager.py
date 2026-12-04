import asyncio

from sqlalchemy import text, update, Result
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, AsyncSession, async_sessionmaker

from app.conf.app_config import DBConfig, app_config
from app.models.table_info_mysql import TableInfoMySQL


class MysqlClientManager:
    def __init__(self, db_config: DBConfig):
        self.db_config = db_config
        self.engine: AsyncEngine | None = None
        self.session_factory: async_sessionmaker | None = None

    def _get_url(self):
        return f"mysql+asyncmy://{self.db_config.user}:{self.db_config.password}@{self.db_config.host}:{self.db_config.port}/{self.db_config.database}?charset=utf8mb4"

    def init(self):
        # 创建异步引擎
        self.engine = create_async_engine(
            # 指定数据地址
            self._get_url(),
            # 设置连接池最大空闲连接数
            pool_size=10,
            # 提前检测死连接，自动替换为新连接，避免业务报错。
            pool_pre_ping=True,
            # 打印sql语句
            echo=False,
        )

        # 基于引擎对象产生session工厂对象,默认事务自动开启
        self.session_factory = async_sessionmaker(bind=self.engine, autobegin=True, expire_on_commit=True,
                                                  autoflush=True)

    async def close(self):
        await self.engine.dispose()


dw_mysql_client_manager = MysqlClientManager(app_config.db_dw)
meta_mysql_client_manager = MysqlClientManager(app_config.db_meta)

if __name__ == '__main__':
    dw_mysql_client_manager.init()


    async def test_dw():
        async with AsyncSession(dw_mysql_client_manager.engine) as session:
            # 执行自定义sql
            result = await session.execute(text("SELECT 1"))
            # 单列单行结果 .scalar() 方法返回单个结果
            print(result.scalar())


    # asyncio.run(test_dw())

    # async def test_dw_session_factory():
    #     async with dw_mysql_client_manager.session_factory() as dw_session:
    #         # 执行自定义sql
    #         result = await dw_session.execute(text("SELECT 1"))
    #         # 单列单行结果 .scalar() 方法返回单个结果
    #         print(result.scalar())


    # asyncio.run(test_dw_session_factory())

    meta_mysql_client_manager.init()


    # 测试通过session_factory直接操作数据库（orm映射）
    async def test_meta_session_factory():
        async with meta_mysql_client_manager.session_factory() as meta_session:
            # 添加一条数据
            # table_info = TableInfoMySQL(
            #     id="fact_order1",
            #     name="fact_order",
            #     role="fact",
            #     description="事实表"
            # )
            # meta_session.add(table_info)

            # 修改数据
            stmt = (
                update(TableInfoMySQL).where(TableInfoMySQL.id == "fact_order1").values(
                    description="该表存放的是事实表111")
            )
            await meta_session.execute(stmt)

            # 查询数据
            orm_model: TableInfoMySQL = await meta_session.get(TableInfoMySQL, "fact_order1")
            print(orm_model.description)
            # 默认开始事务，需要提交
            await meta_session.commit()


    # asyncio.run(test_meta_session_factory())

    # 返回多行
    async def test_dw_session_factory():
        async with dw_mysql_client_manager.session_factory() as dw_session:
            # 执行自定义sql
            result:Result = await dw_session.execute(text("SELECT * from fact_order"))
            # 返回单列多行
            # print(result.scalars().fetchall())
            # 返回多列多行（元组型的列表）
            # print(result.fetchall())
            # 返回单行数据
            # print(result.fetchone())
            # 返回字典型的列表
            print(result.mappings().fetchall())

    asyncio.run(test_dw_session_factory())