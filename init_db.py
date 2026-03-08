"""
初始化数据库 - 创建所有表
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from app.config import settings
from app.models.document import Base
from sqlalchemy import create_engine
from loguru import logger

def init_database():
    """初始化数据库，创建所有表"""
    try:
        logger.info(f"正在连接数据库: {settings.database_url}")
        
        # 创建数据库引擎
        engine = create_engine(settings.database_url, echo=False)
        
        # 创建所有表
        logger.info("正在创建数据库表...")
        Base.metadata.create_all(engine)
        
        logger.info("✓ 数据库表创建成功！")
        logger.info("已创建的表：")
        for table_name in Base.metadata.tables.keys():
            logger.info(f"  - {table_name}")
        
        return True
    
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("数据库初始化工具")
    logger.info("=" * 60)
    
    success = init_database()
    
    if success:
        logger.info("\n✓ 数据库初始化完成！")
        sys.exit(0)
    else:
        logger.error("\n✗ 数据库初始化失败！")
        sys.exit(1)


